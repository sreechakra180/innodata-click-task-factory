# Technical explanation: click task factory (Track 1)

## 1. What the pipeline does

`pipeline/factory.py` turns one feature spec into one Harbor 0.25.x task package, runs local gates on it, and records the result. The test runs decide; no LLM labels any test.

| Step | Command | Output |
|---|---|---|
| Build | `factory.py build <id>` | `tasks/click-<id>/` with the Harbor layout |
| Validate | `factory.py validate <id>` | `validation.json` (local gates) |
| Report | `factory.py report` | `reports/validation.md` |
| Live check | `harbor run -a nop` / `-a oracle` | reward files in `harbor-out/` (Docker) |

## 2. Base repository and commit

- Repository: `pallets/click`, tag `8.5.1`, commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.
- Existing suite at base: 2356 passed, 102 skipped, 1 xfailed (the repo's own `pytest`, with `addopts = "-m 'not stress'"`).
- The container clones with `--depth 1 --branch 8.5.1` and checks that `HEAD` equals `base_commit`, so later upstream history is not visible.

## 3. Feature selection

| id | Feature | Module |
|---|---|---|
| filesize | `click.format_filesize(num_bytes, binary=False)` | `utils.py` |
| duration | `click.DURATION` parameter type, e.g. `1h30m` to seconds | `types.py` |
| mutex-options | `Option(mutually_exclusive=[...])` constraint | `core.py` |
| usage-hint | `UsageError(..., hint=...)` extra output line | `exceptions.py` |
| result-lines | `Result.stdout_lines` and `stderr_lines` | `testing.py` |

Novelty: each new name was checked against `origin/main`. None exists there. `FileError` already takes a `hint` argument; that is a different class.

## 4. Task package

Matches `harbor task init` (Harbor 0.25.0 template):

- `instruction.md`: the only agent-visible file. Names the new symbols the tests use.
- `environment/Dockerfile`: `python:3.12-slim`, `git` and `less` installed, shallow clone of the tag, commit check, pinned requirements (`pytest==8.4.1` and friends).
- `solution/solve.sh`: applies the reference patch, inlined in the script.
- `tests/test.sh`: copies the hidden feature test into the repo, runs pytest with a per-test outcome plugin, grades, and always rewrites `reward.txt`.
- `tests/fail_to_pass.json` and `tests/pass_to_pass.json`: 16/19/9/6/9 feature tests and 2434 regression tests per task. Built from real Linux Harbor runs (see section 6).

## 5. Validation gates

Local gates (`factory.py validate`):

1. **fail_to_pass**: each feature test fails on the base tree and passes after the patch.
2. **pass_to_pass**: existing tests passing at base still pass after the patch.
3. **reward simulation**: nop = 0.0 and oracle = 1.0 under the grading rule.
4. **flake**: three runs on each tree; unstable tests are excluded from pass_to_pass.
5. **symbols**: new names the tests use must appear in `instruction.md`.
6. **mutation**: up to 40 mechanical mutants on lines the patch added. Accepted at 60% killed and at least 3 mutants. Scores are in the report.
7. **harbor lint**: the `shared-verifier` warning is accepted on purpose (section 7).

Live gate: `harbor run -a nop` and `-a oracle` in Docker.

Results (`reports/validation.md`): all five ACCEPTED. Mutation killed: filesize 13/14, duration 7/9, mutex-options 7/8, usage-hint 6/6, result-lines 6/6.

Live results (`reports/harbor_live.json`): nop 0.0 and oracle 1.0 for all five.

## 6. Test lists from Docker (why and how)

The first live oracle run gave 0.0 for two reasons:
- The container had no `less` program, so 24 pager tests failed. Fixed by installing `less` in the Dockerfile.
- The regression list had been built on Windows, and 31 tests that pass on Windows fail or skip on Linux (for example a Windows path-normalisation test).

Fix: `pipeline/linux_lists.py` rebuilds both lists from the Linux runs. A regression test is kept only if it passes at base (nop run) and after the patch (oracle run), both in the container. A feature test is fail-to-pass only if it fails in the nop run and passes in the oracle run. A `tests/LISTS_FROM_DOCKER` marker stops `validate` from overwriting these lists, and `build` keeps them.

Limitation: each test list is based on one Linux run per tree, not repeated runs. The flake check ran only on Windows.

## 7. Why the verifier shares the agent's container

Harbor's lint warns that the verifier shares the sandbox. The warning is accepted: the verifier must grade the agent's own `/app` workspace, and a separate verifier container would start without the agent's edits.

## 8. Models and tools (declare all)

- Harbor 0.25.0 (`pip install "harbor==0.25.*"`): `harbor task init` template, `harbor lint`, `harbor run` in Docker.
- Docker Desktop 4.101.0 (engine 29.10.1), base image `python:3.12-slim`.
- Python 3.12, pytest 8.4.1 (pinned in the container), pallets/click 8.5.1 source.
- Git and GitHub CLI.
- Generation: the five feature specs were written in-session by the assistant (Claude). `factory.py` calls no LLM. The planned LLM steps (feature ideation, a coding agent for patches, separate test writing, a repair loop, an independent solver) are not implemented.

## 9. Known limits

- **No LLM generation in the pipeline.** Specs were hand-written in-session and stored in `pipeline/specs/`.
- **No independent-solver check** (a fresh agent solving from `instruction.md` only).
- **Mutants are mechanical.** No LLM-written wrong implementations.
- **Small features.** `result-lines` and `usage-hint` are small; reviewers may judge them lighter.
- **Feature tests are public.** They are in the repo. The agent only receives `instruction.md`.
- **Deadline unknown.** The guide gives only the 20 December finalist date.
