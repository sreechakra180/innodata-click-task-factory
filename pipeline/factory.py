#!/usr/bin/env python3
"""Task factory for the Innodata Track 1 pipeline (pallets/click).

Commands
--------
  build     Package one feature spec (specs/<id>/) into a Harbor task folder.
  validate  Run every gate on a built task and write its validation.json:
              1. feature tests fail at base, pass after the patch (fail_to_pass)
              2. existing tests pass at base and after the patch (pass_to_pass)
              3. simulated nop reward = 0.0 and oracle reward = 1.0
              4. flake check: 3 runs at base and 3 runs after the patch agree
              5. symbol check: new names used by tests appear in instruction.md
              6. mutation check: deliberately broken patches must be caught
              7. harbor lint, and harbor nop/oracle runs when Docker is running
  report    Write reports/validation.md from every validation.json.
  all       build + validate + report for every spec.

The LLM never decides what passes. The test runs decide. Any gate failure marks
the task as rejected, and the reason is written into the report.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tokenize
from pathlib import Path

PIPE = Path(__file__).resolve().parent
ROOT = PIPE.parent
REPO = ROOT / "click-base"
SPECS = PIPE / "specs"
TEMPLATES = PIPE / "templates"
WORK = PIPE / "work"
TASKS = ROOT / "tasks"
REPORTS = ROOT / "reports"
CONFIG = json.loads((PIPE / "config.json").read_text(encoding="utf-8"))

VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
PY = str(VENV_PY) if VENV_PY.exists() else sys.executable
KEEP_ON_BUILD = [
    "tests/fail_to_pass.json",
    "tests/pass_to_pass.json",
    "tests/LISTS_FROM_DOCKER",
    "validation.json",
]
MUTANT_CAP = 40
ACCEPTED_LINT_RULES = {"shared-verifier"}
WORD_RE = re.compile(r"[A-Za-z_]\w*")
_HARBOR_CANDIDATES = [
    ROOT / ".venv" / "Scripts" / "harbor.exe",
    Path(sys.prefix) / "Scripts" / "harbor.exe",
    Path.home() / "AppData/Local/Programs/Python/Python312/Scripts/harbor.exe",
]
HARBOR = next((str(p) for p in _HARBOR_CANDIDATES if p.exists()), "harbor")


def sh(cmd: list[str], cwd: Path | None = None, env: dict | None = None,
       timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, cwd=cwd, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )


def git(args: list[str], cwd: Path = REPO) -> str:
    proc = sh(["git", *args], cwd=cwd)
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def check_base() -> None:
    """Confirm the tag still resolves to the recorded base commit."""
    resolved = git(["rev-parse", f"{CONFIG['base_tag']}^{{commit}}"]).strip()
    if resolved != CONFIG["base_commit"]:
        raise SystemExit(
            f"base tag {CONFIG['base_tag']} resolves to {resolved}, "
            f"expected {CONFIG['base_commit']}"
        )


def feature_file_name(spec_id: str) -> str:
    return "test_feature_" + spec_id.replace("-", "_") + ".py"


def load_spec(spec_id: str) -> dict:
    spec_dir = SPECS / spec_id
    meta = json.loads((spec_dir / "meta.json").read_text(encoding="utf-8"))
    meta["dir"] = spec_dir
    return meta


def all_spec_ids() -> list[str]:
    return sorted(p.name for p in SPECS.iterdir() if (p / "meta.json").exists())


# ---------------------------------------------------------------- build ----

TASK_TOML = """schema_version = "1.4"
artifacts = []

[task]
name = "innodata/click-{id}"
version = "1.0.0"
description = "{title}"
keywords = ["click", "python", "cli", "feature-development"]

[[task.authors]]
name = "Innodata Hackathon Team"

[metadata]
track = "1"
repo = "{repo_url}"
repo_tag = "{base_tag}"
base_commit = "{base_commit}"
license = "{license}"
task_type = "feature"
change_kind = "{change_kind}"
module = "{module}"

[verifier]
timeout_sec = 600.0
environment_mode = "shared"
collect = []

[verifier.env]

[agent]
timeout_sec = 900.0

[environment]
build_timeout_sec = 900.0
os = "linux"
mcp_servers = []

[environment.env]

[solution.env]
"""


def build(spec_id: str) -> Path:
    check_base()
    meta = load_spec(spec_id)
    spec_dir: Path = meta["dir"]
    out = TASKS / f"click-{spec_id}"
    keep = {}
    for rel in KEEP_ON_BUILD:
        if (out / rel).exists():
            keep[rel] = (out / rel).read_bytes()
    if out.exists():
        shutil.rmtree(out)
    (out / "environment").mkdir(parents=True)
    (out / "solution").mkdir()
    (out / "tests").mkdir()

    shutil.copyfile(spec_dir / "instruction.md", out / "instruction.md")

    patch_text = (spec_dir / "solution.patch").read_text(encoding="utf-8")
    shutil.copyfile(spec_dir / "solution.patch", out / "solution" / "solution.patch")
    # Inline the patch so the oracle does not depend on how Harbor mounts solution/.
    (out / "solution" / "solve.sh").write_text(
        "#!/bin/bash\nset -e\ncd /app\ngit apply <<'PATCH'\n"
        + patch_text
        + ("" if patch_text.endswith("\n") else "\n")
        + "PATCH\n",
        encoding="utf-8",
    )

    shutil.copyfile(spec_dir / "feature_test.py", out / "tests" / "feature_test.py")
    shutil.copyfile(TEMPLATES / "grade_plugin.py", out / "tests" / "grade_plugin.py")
    shutil.copyfile(TEMPLATES / "grade.py", out / "tests" / "grade.py")
    test_sh = (TEMPLATES / "test.sh").read_text(encoding="utf-8").replace(
        "__TASK_ID__", spec_id
    ).replace("__FEATURE_MODULE__", feature_file_name(spec_id))
    (out / "tests" / "test.sh").write_text(test_sh, encoding="utf-8", newline="\n")

    shutil.copyfile(TEMPLATES / "requirements.txt", out / "environment" / "requirements.txt")
    dockerfile = (TEMPLATES / "Dockerfile").read_text(encoding="utf-8")
    dockerfile = (
        dockerfile.replace("__BASE_TAG__", CONFIG["base_tag"])
        .replace("__BASE_COMMIT__", CONFIG["base_commit"])
        .replace("__REPO_URL__", CONFIG["repo_url"])
    )
    (out / "environment" / "Dockerfile").write_text(dockerfile, encoding="utf-8")

    (out / "task.toml").write_text(
        TASK_TOML.format(
            id=spec_id,
            title=meta["title"],
            repo_url=CONFIG["repo_url"],
            base_tag=CONFIG["base_tag"],
            base_commit=CONFIG["base_commit"],
            license=CONFIG["license"],
            change_kind=meta.get("change_kind", "new-feature"),
            module=meta["module"],
        ),
        encoding="utf-8",
    )
    for rel, data in keep.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(data)
    print(f"built {out.relative_to(ROOT)}")
    return out


# ------------------------------------------------------------- helpers -----

def make_tree(name: str) -> Path:
    """Create a detached worktree of click at the base commit."""
    WORK.mkdir(parents=True, exist_ok=True)
    tree = WORK / name
    if tree.exists():
        sh(["git", "worktree", "remove", "--force", str(tree)], cwd=REPO)
        shutil.rmtree(tree, ignore_errors=True)
    git(["worktree", "add", "--detach", str(tree), CONFIG["base_commit"]])
    if not (tree / "tests" / "conftest.py").exists() or not (tree / "src" / "click").exists():
        raise RuntimeError(f"worktree {tree} is not a complete checkout")
    return tree


def drop_tree(tree: Path) -> None:
    sh(["git", "worktree", "remove", "--force", str(tree)], cwd=REPO)
    shutil.rmtree(tree, ignore_errors=True)


def env_for(tree: Path, grade_out: Path | None) -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(tree / "src"), str(TEMPLATES)]
    )
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if grade_out is not None:
        env["GRADE_OUT"] = str(grade_out)
    return env


def run_suite(tree: Path, spec_id: str, feature_only: bool = False) -> dict:
    """Copy the hidden feature tests in and run pytest with the grade plugin."""
    shutil.copyfile(
        SPECS / spec_id / "feature_test.py",
        tree / "tests" / feature_file_name(spec_id),
    )
    out = WORK / f"results-{tree.name}-{time.time_ns()}.json"
    target = [f"tests/{feature_file_name(spec_id)}"] if feature_only else []
    cmd = [PY, "-m", "pytest", "-p", "grade_plugin", "-q", "-p", "no:cacheprovider",
           "--continue-on-collection-errors", *target]
    proc = sh(cmd, cwd=tree, env=env_for(tree, out), timeout=1200)
    if not out.exists():
        raise RuntimeError(f"pytest produced no results:\n{proc.stdout[-2000:]}\n{proc.stderr[-2000:]}")
    results = json.loads(out.read_text(encoding="utf-8"))
    out.unlink()
    return results


def apply_patch(tree: Path, spec_id: str) -> None:
    patch = SPECS / spec_id / "solution.patch"
    proc = sh(["git", "apply", str(patch)], cwd=tree)
    if proc.returncode != 0:
        raise RuntimeError(f"patch does not apply: {proc.stderr.strip()}")


def check_click_source(tree: Path) -> None:
    proc = sh([PY, "-c", "import click,sys;print(click.__file__)"], cwd=tree,
              env=env_for(tree, None))
    shown = proc.stdout.strip()
    if not shown.startswith(str(tree / "src")):
        raise RuntimeError(f"tests would import click from {shown}, not {tree}")


def grade(results: dict, f2p: list[str], p2p: list[str]) -> float:
    sys.path.insert(0, str(TEMPLATES))
    from grade import compute_reward  # type: ignore

    return compute_reward(results, f2p, p2p)


# ------------------------------------------------------------ gates -------

def symbol_gate(spec_id: str) -> dict:
    """Every new name the patch adds that the tests use must be in instruction.md."""
    spec_dir = SPECS / spec_id
    patch = (spec_dir / "solution.patch").read_text(encoding="utf-8")
    tests = (spec_dir / "feature_test.py").read_text(encoding="utf-8")
    instruction = (spec_dir / "instruction.md").read_text(encoding="utf-8")

    # Words the patch adds that do not already exist anywhere in the base source.
    base_words: set[str] = set()
    for rel in git(["ls-tree", "-r", "--name-only", CONFIG["base_commit"], "src/"]).split():
        base_words |= set(WORD_RE.findall(git(["show", f"{CONFIG['base_commit']}:{rel}"])))
    added_words: set[str] = set()
    for line in patch.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            added_words |= set(WORD_RE.findall(line[1:]))
    new_names = added_words - base_words
    # Names the tests refer to, including click.<name> and imports from click.
    test_words = code_names(tests)
    used = sorted(n for n in new_names & test_words if len(n) > 2)
    missing = sorted(n for n in used if not re.search(rf"\b{re.escape(n)}\b", instruction))
    return {"passed": not missing, "checked": used, "missing": missing}


def code_names(source: str) -> set[str]:
    """Identifiers used as code. Text inside string literals does not count."""
    names: set[str] = set()
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type == tokenize.NAME:
            names.add(tok.string)
    return names


def docstring_lines(source: str) -> set[int]:
    """Line numbers covered by string literals used as docstrings or messages."""
    import ast

    covered: set[int] = set()
    for node in ast.walk(ast.parse(source)):
        # A bare string expression statement is a docstring or a comment-like block.
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            if isinstance(node.value.value, str):
                covered.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
    return covered


def mutants_for(tree: Path, spec_id: str) -> list[tuple[Path, int, str, str]]:
    """Build deterministic mutants on lines the patch added."""
    diff = git(["diff", "-U0", "--no-color", CONFIG["base_commit"]], cwd=tree)
    targets: list[tuple[str, int]] = []
    current = None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("@@") and current and current.startswith("src/"):
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            start, count = int(m.group(1)), int(m.group(2) or 1)
            for n in range(start, start + count):
                targets.append((current, n))

    operators = [
        ("==", "!="), ("!=", "=="), ("<=", "<"), (" < ", " <= "), (" > ", " >= "),
        ("True", "False"), (" and ", " or "), (" or ", " and "), ("not ", ""),
        ("1000", "1024"), ("1024", "1000"), ("return ", "return None  # "),
        ("+ 1", "- 1"), ("sum(", "max("),
        ("is not", "is"), ("if ", "if not "), ("= hint", "= None"),
        ("= None", "= 0"), (".splitlines()", ".split('\\n')"),
        ("self.stdout", "self.stderr"), ("self.stderr", "self.stdout"),
    ]
    mutants: list[tuple[Path, int, str, str]] = []
    string_lines: dict[str, set[int]] = {}
    for rel, lineno in targets:
        path = tree / rel
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        if lineno - 1 >= len(lines):
            continue
        if rel not in string_lines:
            string_lines[rel] = docstring_lines(path.read_text(encoding="utf-8"))
        # Mutating prose (docstrings, comments, messages) is always an equivalent mutant.
        if lineno in string_lines[rel]:
            continue
        text = lines[lineno - 1]
        if text.strip().startswith("#"):
            continue
        for old, new in operators:
            if old in text:
                mutants.append((path, lineno, old, new))
        if len(mutants) >= MUTANT_CAP:
            break
    return mutants


def mutation_gate(spec_id: str, fail_to_pass: list[str]) -> dict:
    tree = make_tree(f"mut-{spec_id}")
    try:
        apply_patch(tree, spec_id)
        check_click_source(tree)
        shutil.copyfile(
            SPECS / spec_id / "feature_test.py",
            tree / "tests" / feature_file_name(spec_id),
        )
        mutants = mutants_for(tree, spec_id)
        killed, survivors, invalid = 0, [], 0
        for path, lineno, old, new in mutants:
            original = path.read_text(encoding="utf-8")
            lines = original.splitlines(keepends=True)
            lines[lineno - 1] = lines[lineno - 1].replace(old, new, 1)
            mutated = "".join(lines)
            try:
                compile(mutated, str(path), "exec")
            except SyntaxError:
                invalid += 1
                continue
            path.write_text(mutated, encoding="utf-8")
            try:
                results = run_suite(tree, spec_id, feature_only=True)
            except RuntimeError:
                # The mutant broke collection or import: the tests caught it.
                killed += 1
                continue
            finally:
                path.write_text(original, encoding="utf-8")
            if any(results.get(n) != "passed" for n in fail_to_pass):
                killed += 1
            else:
                survivors.append(f"{path.relative_to(tree).as_posix()}:{lineno} '{old}'->'{new}'")
        total = len(mutants) - invalid
        return {
            "total": total,
            "invalid_skipped": invalid,
            "killed": killed,
            "score": round(killed / total, 3) if total else None,
            "survivors": survivors,
            # At least three mutants, so the score means something, and 60% killed.
            "passed": total >= 3 and killed / total >= 0.6,
        }
    finally:
        drop_tree(tree)


def harbor_docker_ready() -> bool:
    if shutil.which("docker") is None:
        return False
    proc = sh(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=60)
    return proc.returncode == 0 and bool(proc.stdout.strip())


def harbor_gate(task_dir: Path, agent: str) -> dict:
    out = task_dir / "harbor-runs" / agent
    proc = sh([HARBOR, "run", "-p", str(task_dir), "-a", agent, "-k", "1",
               "-o", str(out), "--no-delete", "-y"], timeout=3600)
    reward = None
    for path in out.rglob("reward.txt"):
        reward = float(path.read_text(encoding="utf-8").strip())
    return {"exit_code": proc.returncode, "reward": reward}


def validate(spec_id: str, runs: int = 3) -> dict:
    check_base()
    task_dir = TASKS / f"click-{spec_id}"
    if not task_dir.exists():
        build(spec_id)
    meta = load_spec(spec_id)
    report: dict = {"id": spec_id, "title": meta["title"], "gates": {}, "rejected": []}
    started = time.time()

    base = make_tree(f"base-{spec_id}")
    patched = make_tree(f"patched-{spec_id}")
    try:
        apply_patch(patched, spec_id)
        check_click_source(base)
        check_click_source(patched)

        base_runs = [run_suite(base, spec_id) for _ in range(runs)]
        patched_runs = [run_suite(patched, spec_id) for _ in range(runs)]
        base_res, patched_res = base_runs[0], patched_runs[0]

        feature_ids = sorted(
            {n for res in (base_res, patched_res) for n in res if feature_file_name(spec_id) in n}
        )
        existing = [n for n in base_res if feature_file_name(spec_id) not in n]

        # Gate 1: feature tests fail at base and pass after the patch.
        at_base_passing = [n for n in feature_ids if base_res.get(n) == "passed"]
        f2p = [n for n in feature_ids if patched_res.get(n) == "passed" and base_res.get(n) != "passed"]
        report["gates"]["fail_to_pass"] = {
            "feature_tests": len(feature_ids),
            "fail_at_base": len(feature_ids) - len(at_base_passing),
            "pass_after_patch": len(f2p),
            "passed": bool(feature_ids) and not at_base_passing and len(f2p) == len(feature_ids),
        }

        # Gate 4 runs first: any test whose outcome changes between runs is unstable.
        unstable = set()
        for res_runs in (base_runs, patched_runs):
            for res in res_runs[1:]:
                unstable.update(n for n in res_runs[0] if res.get(n) != res_runs[0][n])
        stable_feature = [n for n in feature_ids if n not in unstable]

        # Gate 2: regression tests pass at base, and still pass after the patch.
        # Unstable existing tests are dropped from pass_to_pass (standard practice)
        # and listed in the report, so they cannot make the reward depend on luck.
        p2p = sorted(n for n in existing if base_res[n] == "passed" and n not in unstable)
        broken = [n for n in p2p if patched_res.get(n) != "passed"]
        report["gates"]["pass_to_pass"] = {
            "regression_tests": len(p2p),
            "excluded_unstable": sorted(unstable & set(existing))[:50],
            "excluded_unstable_count": len(unstable & set(existing)),
            "broken_by_patch": broken[:20],
            "passed": bool(p2p) and not broken,
        }

        # Gate 3: simulated nop (base) and oracle (patched) rewards.
        nop_reward = grade(base_res, f2p, p2p)
        oracle_reward = grade(patched_res, f2p, p2p)
        report["gates"]["reward_simulation"] = {
            "nop": nop_reward,
            "oracle": oracle_reward,
            "passed": nop_reward == 0.0 and oracle_reward == 1.0,
        }

        # Gate 4: flake check. Feature tests must be stable; unstable regression tests
        # are excluded from pass_to_pass above.
        flaky_feature = sorted(n for n in feature_ids if n in unstable)
        report["gates"]["flake"] = {
            "runs_each": runs,
            "unstable_feature_tests": flaky_feature,
            "unstable_existing_tests": len(unstable & set(existing)),
            "passed": not flaky_feature,
        }

        # Write the test lists into the task package (decided by the runs, not by an LLM).
        if not (task_dir / "tests" / "LISTS_FROM_DOCKER").exists():
            (task_dir / "tests" / "fail_to_pass.json").write_text(
                json.dumps(f2p, indent=2) + "\n", encoding="utf-8")
            (task_dir / "tests" / "pass_to_pass.json").write_text(
                json.dumps(p2p, indent=2) + "\n", encoding="utf-8")
    finally:
        drop_tree(base)
        drop_tree(patched)

    # Gate 5: symbol check.
    report["gates"]["symbols"] = symbol_gate(spec_id)

    # Gate 6: mutation testing.
    report["gates"]["mutation"] = mutation_gate(spec_id, f2p)

    # Gate 7: static Harbor checks, then live Harbor runs if Docker is available.
    lint = sh([HARBOR, "lint", str(task_dir)], timeout=300)
    lint_text = lint.stdout + lint.stderr
    lint_rules = set(re.findall(r"\[([a-z][a-z-]+)\]", lint_text))
    # shared-verifier is accepted on purpose: the verifier must grade the agent's own
    # /app workspace, which a separate verifier container would not contain.
    blocking = sorted(rule for rule in lint_rules if rule not in ACCEPTED_LINT_RULES)
    report["gates"]["harbor_lint"] = {
        "exit_code": lint.returncode,
        "accepted_warnings": sorted(lint_rules & ACCEPTED_LINT_RULES),
        "blocking_rules": blocking,
        "passed": not blocking and "Error" not in lint_text,
        "output_tail": lint_text[-600:],
    }
    if harbor_docker_ready():
        nop = harbor_gate(task_dir, "nop")
        oracle = harbor_gate(task_dir, "oracle")
        report["gates"]["harbor_live"] = {
            "docker": True,
            "nop": nop, "oracle": oracle,
            "passed": nop["reward"] == 0.0 and oracle["reward"] == 1.0,
        }
    else:
        report["gates"]["harbor_live"] = {"docker": False, "passed": None,
                                          "note": "Docker is not running, so harbor nop/oracle were not run."}

    gates = report["gates"]
    required = ["fail_to_pass", "pass_to_pass", "reward_simulation", "flake", "symbols", "mutation", "harbor_lint"]
    report["rejected"] = [g for g in required if not gates[g]["passed"]]
    if gates["harbor_live"]["passed"] is False:
        report["rejected"].append("harbor_live")
    report["accepted"] = not report["rejected"]
    report["seconds"] = round(time.time() - started, 1)
    (task_dir / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{spec_id}: {'ACCEPTED' if report['accepted'] else 'REJECTED ' + ', '.join(report['rejected'])}")
    return report


def write_report() -> Path:
    REPORTS.mkdir(parents=True, exist_ok=True)
    rows = []
    for spec_id in all_spec_ids():
        path = TASKS / f"click-{spec_id}" / "validation.json"
        if not path.exists():
            rows.append(f"| {spec_id} | not validated | | | | | | | |")
            continue
        r = json.loads(path.read_text(encoding="utf-8"))
        g = r["gates"]
        live_file = REPORTS / "harbor_live.json"
        live_all = json.loads(live_file.read_text(encoding="utf-8")) if live_file.exists() else {}
        if spec_id in live_all:
            nop_live = live_all[spec_id]["nop"]
            oracle_live = live_all[spec_id]["oracle"]
        else:
            nop_live = oracle_live = "not run"
        rows.append(
            f"| {spec_id} | {g['reward_simulation']['nop']} | {g['reward_simulation']['oracle']} | "
            f"{nop_live} | {oracle_live} | "
            f"{'pass' if g['flake']['passed'] else 'FAIL'} | "
            f"{g['mutation']['killed']}/{g['mutation']['total']} ({g['mutation']['score']}) | "
            f"{'pass' if g['symbols']['passed'] else 'FAIL'} | "
            f"{'ACCEPTED' if r['accepted'] else 'REJECTED'} |"
        )
    text = (
        "# Validation report: click feature tasks\n\n"
        f"Base: {CONFIG['repo_url']} at tag {CONFIG['base_tag']} "
        f"(`{CONFIG['base_commit']}`).\n\n"
        "| task | sim nop | sim oracle | harbor nop | harbor oracle | flake | mutation killed | symbols | result |\n"
        "|---|---|---|---|---|---|---|---|---|\n"
        + "\n".join(rows) + "\n"
    )
    out = REPORTS / "validation.md"
    out.write_text(text, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("build", "validate"):
        p = sub.add_parser(name)
        p.add_argument("spec", nargs="?", default="all", help="spec id or 'all'")
    sub.add_parser("report")
    sub.add_parser("all")
    args = parser.parse_args(argv)

    ids = all_spec_ids() if getattr(args, "spec", "all") == "all" else [args.spec]
    if args.cmd == "build":
        for spec_id in ids:
            build(spec_id)
    elif args.cmd == "validate":
        for spec_id in ids:
            validate(spec_id)
        write_report()
    elif args.cmd == "report":
        write_report()
    elif args.cmd == "all":
        for spec_id in ids:
            build(spec_id)
            validate(spec_id)
        write_report()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
