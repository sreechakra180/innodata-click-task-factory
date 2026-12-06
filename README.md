# Innodata Track 1: Coding Task Factory for `pallets/click`

An automated pipeline that turns one real repository (`pallets/click`, pinned to tag `8.5.1`) into validated [Harbor](https://pypi.org/project/harbor/) 0.25.x feature-development task packages.

- Base repository: https://github.com/pallets/click
- Base tag: `8.5.1`
- Base commit (40 chars, recorded in every `task.toml` as `base_commit`): `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`

## Layout

```
click-base/            clone of pallets/click (checked out at 8.5.1)
pipeline/
  config.json          base repo, tag, commit, license
  factory.py           build / validate / report commands
  specs/<id>/          one folder per feature: instruction.md, feature_test.py,
                       solution.patch, meta.json
  templates/           Dockerfile, requirements.txt, test.sh, grade.py, grade_plugin.py
tasks/click-<id>/      generated Harbor task packages (5 folders)
reports/validation.md  one row per task: nop, oracle, flake, mutation, symbols, result
```

## Requirements

- Windows PowerShell, Python 3.12
- Git
- Docker Desktop, running (needed only for the live `harbor run` checks; without it the pipeline still runs every other gate and marks the Harbor live check as not run)
- Harbor 0.25.x: `pip install "harbor==0.25.*"`

## Run it

```powershell
# one-time setup
git clone --branch 8.5.1 https://github.com/pallets/click click-base
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .\click-base pytest "harbor==0.25.*"

# build every task package, validate every task, write the report
.\.venv\Scripts\python.exe pipeline\factory.py all
```

Single steps:

```powershell
.\.venv\Scripts\python.exe pipeline\factory.py build filesize
.\.venv\Scripts\python.exe pipeline\factory.py validate filesize
.\.venv\Scripts\python.exe pipeline\factory.py report
```

## What a task contains

Matches the Harbor layout from `harbor task init`:

```
task.toml              name, base_commit, license, verifier and environment settings
instruction.md         the only file the agent sees
environment/Dockerfile clones 8.5.1 at depth 1 and checks HEAD == base_commit
environment/requirements.txt pinned test dependencies
solution/solve.sh      applies the reference patch (oracle)
solution/solution.patch
tests/test.sh          verifier: runs the repo's tests, writes /logs/verifier/reward.txt
tests/feature_test.py  hidden feature tests (not visible to the agent)
tests/fail_to_pass.json, tests/pass_to_pass.json   written by `validate`
tests/grade.py, tests/grade_plugin.py             reward rule and outcome recorder
```

## Reward rule

- any regression test (`pass_to_pass`) not passing: `0.0`
- otherwise the share of feature tests (`fail_to_pass`) that pass; `1.0` when all pass

## Limits

See `TECHNICAL_EXPLANATION.md` for the full list. In short: the pipeline does not call an LLM, the specs were written in-session, and the live Harbor checks need Docker.
