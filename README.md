# Innodata Track 1: Coding Task Factory for `pallets/click`

<!-- demo:start -->
[![Watch the demo of Coding Task Factory for click](https://sreechakra180.github.io/project-videos/innodata-click-task-factory/thumb.jpg)](https://sreechakra180.github.io/project-videos/innodata-click-task-factory/)

**[Watch the video](https://sreechakra180.github.io/project-videos/innodata-click-task-factory/)** (3:28, AI voice) · [Google Drive](https://drive.google.com/file/d/1nPny2wEsQTS4VE_98t91dlBjFi5VTLj0/view) · **[MP4 file](https://sreechakra180.github.io/project-videos/innodata-click-task-factory/video.mp4)** · [Architecture](./ARCHITECTURE.md) · [Narration script](./DEMO_SCRIPT.md)

**Status:** Completed - all five tasks accepted by the project's own gates

**Known limits**

- Two tasks let a small number of mutants survive (see the report)
- Harbor results shown are saved results; they were not re-run for the video
<!-- demo:end -->


An automated pipeline that turns one real repository (`pallets/click`, pinned to tag `8.5.1`) into five validated [Harbor](https://pypi.org/project/harbor/) 0.25.x feature-development task packages. All five pass live Harbor checks in Docker: nop = 0.0, oracle = 1.0.

- Base repository: https://github.com/pallets/click
- Base tag: `8.5.1`
- Base commit (recorded in every `task.toml` as `base_commit`): `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`

## Layout

```
pipeline/
  config.json          base repo, tag, commit, license
  factory.py           build / validate / report commands
  linux_lists.py       builds the test lists from Harbor runs in Docker
  harbor_linux_all.sh  runs nop + oracle in Docker for all tasks, then rebuilds the lists
  harbor_verify_final.sh  final nop + oracle check for all tasks
  make_deck.py         builds solution_deck.pdf
  specs/<id>/          one folder per feature: instruction.md, feature_test.py, solution.patch, meta.json
  templates/           Dockerfile, requirements.txt, test.sh, grade.py, grade_plugin.py
scripts/quick_demo.ps1 demo script (about 2 minutes; options below)
tasks/click-<id>/      the five generated Harbor task packages
reports/validation.md  one row per task: rewards, flake, mutation, symbols, result
reports/harbor_live.json  live Harbor rewards from the Docker runs
solution_deck.pdf      solution deck
```

## Requirements

- Windows PowerShell, Python 3.12, Git, GitHub CLI (optional)
- Docker Desktop, running (only for the live Harbor checks)
- Harbor 0.25.x, installed in the venv

## Setup (one time)

```powershell
git clone --branch 8.5.1 https://github.com/pallets/click click-base
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .\click-base pytest "harbor==0.25.*"
```

## Quick demo (about 2 minutes)

```powershell
powershell -ExecutionPolicy Bypass -File scripts\quick_demo.ps1
```

Options:
- `-Live`: also runs Harbor nop and oracle in Docker for `click-filesize` (about 5 minutes). Docker must be running.
- `-Full`: re-runs every local gate for all five tasks (about 15 minutes). This overwrites `validation.json`.

## Full live verification (about 25 minutes, Docker running)

```powershell
bash pipeline/harbor_linux_all.sh
```

This runs nop and oracle for each task, then rebuilds the test lists from the Linux runs.

## Commands

```powershell
.\.venv\Scripts\python.exe pipeline\factory.py build all
.\.venv\Scripts\python.exe pipeline\factory.py validate filesize
.\.venv\Scripts\python.exe pipeline\factory.py report
.\.venv\Scripts\harbor.exe lint tasks\click-filesize
.\.venv\Scripts\harbor.exe run -p tasks\click-filesize -a nop -k 1 -o harbor-out\nop --no-delete -y
.\.venv\Scripts\harbor.exe run -p tasks\click-filesize -a oracle -k 1 -o harbor-out\oracle --no-delete -y
```

## Reward rule

- any regression test (`pass_to_pass`) not passing: `0.0`
- otherwise, the share of feature tests (`fail_to_pass`) passing; `1.0` when all pass

## Task contents

```
task.toml                    name, base_commit, license, verifier and environment settings
instruction.md               the only file the agent sees
environment/Dockerfile       clones 8.5.1 at depth 1 and checks HEAD == base_commit; installs git and less
environment/requirements.txt pinned test dependencies
solution/solve.sh            applies the reference patch (oracle)
solution/solution.patch
tests/test.sh                verifier: runs the repo's tests, writes /logs/verifier/reward.txt
tests/feature_test.py        hidden feature tests
tests/fail_to_pass.json, tests/pass_to_pass.json   built from Linux Harbor runs
tests/LISTS_FROM_DOCKER      marker: the test lists came from Docker runs
tests/grade.py, tests/grade_plugin.py             reward rule and outcome recorder
```

See `TECHNICAL_EXPLANATION.md` for the design, the gates, and the limits.
