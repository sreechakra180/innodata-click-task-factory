# Technical explanation: click task factory (Track 1)

## 1. What the pipeline does

`pipeline/factory.py` turns one feature spec into one Harbor 0.25.x task package, then runs gates that decide whether the package is accepted. The pipeline never trusts a generated task. Each gate is a check that can reject it.

| Step | Command | Output |
|---|---|---|
| Build | `factory.py build <id>` | `tasks/click-<id>/` with the five Harbor parts |
| Validate | `factory.py validate <id>` | `tasks/click-<id>/validation.json`, `tests/fail_to_pass.json`, `tests/pass_to_pass.json` |
| Report | `factory.py report` | `reports/validation.md` |

## 2. Base repository and commit

- Repository: `pallets/click`, a Python CLI toolkit with pytest tests. Listed as a valid starter repository.
- Base: tag `8.5.1` (latest numbered release at the time of work), commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.
- Check at base: `pytest` runs 2356 passed, 102 skipped, 1 xfailed, with the repo's own `addopts = "-m 'not stress'"`.
- Each task's `task.toml` records `base_commit`. `factory.py` rejects a run if the tag does not resolve to that hash.
- The container starts from `git clone --depth 1 --branch 8.5.1`, so no later upstream history is visible to the agent. A build step asserts that `HEAD` equals the recorded commit.

## 3. Feature selection and variation

Five features, each in a different module, each a new behaviour (none is a bug fix):

| id | Feature | Module |
|---|---|---|
| filesize | `click.format_filesize(num_bytes, binary=False)` | `utils.py` |
| duration | `click.DURATION` parameter type, `1h30m` to seconds | `types.py` |
| mutex-options | `Option(mutually_exclusive=[...])` constraint | `core.py` |
| usage-hint | `UsageError(..., hint=...)` extra output line | `exceptions.py` |
| result-lines | `Result.stdout_lines` test helper | `testing.py` |

Novelty check: each new name was grepped against `origin/main` (upstream HEAD, newer than 8.5.1). None of `format_filesize`, `DURATION`, `mutually_exclusive`, `stdout_lines`, or a `UsageError` hint exists there. Caveat: `FileError` already takes a `hint` argument. That is a different class, so it does not clash, but it is close.

Variation is by module and by rule, not by wording. `result-lines` is the weakest of the five, since it is a small helper. Reviewers may judge it less substantive.

## 4. Task package

Matches the layout produced by `harbor task init` (verified in the installed Harbor 0.25.0 template):

- `instruction.md`: the only agent-visible file. Names every new symbol the tests use. The symbol gate enforces this.
- `environment/Dockerfile` and `environment/requirements.txt`: the base image, the pinned clone, and pinned test dependencies.
- `solution/solve.sh`: applies the reference patch. The patch is inlined in the script, so the oracle does not depend on how Harbor mounts `solution/`.
- `tests/test.sh`: copies the hidden feature test into the repo, runs the repo's own pytest suite with a small plugin that records one outcome per test, then grades. It always rewrites `/logs/verifier/reward.txt`.
- `tests/grade.py`: the reward rule. Any regression failure gives `0.0`. Otherwise the reward is the share of feature tests that pass, so `1.0` when all pass.
- `task.toml`: name, version, authors, `[metadata]` with `base_commit`, `repo_tag`, `license` (BSD-3-Clause, from click's LICENSE.txt), and `change_kind`.

## 5. Validation gates

For each task, `validate` runs these gates. A failure on a required gate rejects the task.

1. **fail_to_pass**: every feature test must fail on the base tree and pass after the patch. Passing `fail_to_pass.json` is written from this run.
2. **pass_to_pass**: every existing test that passes at base must still pass after the patch.
3. **reward_simulation**: the grading rule applied to the base run (must be `0.0`, the nop expectation) and to the patched run (must be `1.0`, the oracle expectation).
4. **flake**: three runs on each tree must produce identical outcomes.
5. **symbols**: every name the patch adds that the tests use must appear in `instruction.md`.
6. **mutation**: up to 40 mechanical mutants are applied to lines the patch added (operators such as `==`/`!=`, `and`/`or`, `True`/`False`, `1000`/`1024`, `return` to `return None`). The feature tests must catch at least 60% of them. The score is recorded even when it is below 60%.
7. **harbor_lint**: `harbor lint` on the task folder. The `shared-verifier` warning is accepted on purpose, explained below.
8. **harbor_live**: `harbor run -a nop` and `-a oracle` in Docker. Recorded as "not run" when Docker is not running.

The test runs decide what passes. No LLM labels any test.

## 6. Why the verifier shares the agent's container

Harbor's lint warns that the verifier shares the agent sandbox. The warning is accepted, because the verifier must grade the agent's own `/app` workspace. A separate verifier container starts fresh and would not contain the agent's edits. Harbor's `collect` option could carry artifacts across, but it was not verified without Docker, so the shared mode stays.

## 7. Models and tools (declare all)

- Harbor 0.25.0 (`pip install "harbor==0.25.*"`), used for `harbor init` templates, `harbor lint`, and `harbor run` (live, needs Docker).
- Python 3.12, pytest 8.4.1 (pinned in the container), click 8.5.1 source.
- Git 2.54, GitHub CLI for repository access.
- **Generation**: the five feature specs (instruction, tests, and patch) were written in this session by the assistant (Claude). No LLM API is called by `factory.py`. The LLM step in the original plan (feature ideas from the module map, a coding agent for patches, separate test writing, and an LLM repair loop) is **not implemented** in the pipeline. The generated text is stored in `pipeline/specs/` and is the only input the pipeline takes.

## 8. Known limits and honest notes

- **Docker is not installed here.** The live Harbor `nop` and `oracle` runs have not been executed. The simulated rewards come from running the same pytest-plus-grade logic on local git worktrees. Live runs are the next step before submission.
- **No independent-solver check.** The guide's step 4.2 (a fresh agent solving from `instruction.md` alone) was not run. It needs an LLM API key.
- **No LLM repair loop and no LLM-written wrong implementations** for mutation testing. Mutants are mechanical.
- **Five tasks, one repository.** The guide asks for at least five validated tasks that are clearly different in behaviour. The `result-lines` task is small.
- **Deadline unknown.** The guide gives only the 20 December finalist date.
