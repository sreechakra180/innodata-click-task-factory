"""Rebuild fail_to_pass.json and pass_to_pass.json from real Harbor runs in Docker.

Usage: linux_lists.py <task-dir> <nop-results.json> <oracle-results.json>

pass_to_pass: existing tests that pass at base (nop run) AND after the patch (oracle run),
both inside the Linux container. fail_to_pass: feature tests that fail at base and pass
after the patch. Lists are written into the task's tests/ folder.
"""
import json
import pathlib
import sys

task = pathlib.Path(sys.argv[1])
nop = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
oracle = json.loads(pathlib.Path(sys.argv[3]).read_text(encoding="utf-8"))
module = "test_feature_" + task.name.removeprefix("click-").replace("-", "_") + ".py"

pass_to_pass = sorted(
    n for n in oracle
    if module not in n and oracle[n] == "passed" and nop.get(n) == "passed"
)
fail_to_pass = sorted(
    n for n in oracle
    if module in n and oracle[n] == "passed" and nop.get(n) != "passed"
)
(task / "tests" / "pass_to_pass.json").write_text(json.dumps(pass_to_pass, indent=2) + "\n", encoding="utf-8")
(task / "tests" / "fail_to_pass.json").write_text(json.dumps(fail_to_pass, indent=2) + "\n", encoding="utf-8")
(task / "tests" / "LISTS_FROM_DOCKER").write_text(
    "Lists built from Harbor nop and oracle runs in the Linux container.\n", encoding="utf-8")
print(f"{task.name}: fail_to_pass={len(fail_to_pass)} pass_to_pass={len(pass_to_pass)}")
