# Architecture: Coding Task Factory for click

## Overview

A coding benchmark is only useful if a wrong answer scores zero and the right answer scores one, every time. Writing such tasks by hand is slow and easy to get wrong. Turns one real Python repository into five validated coding tasks for testing AI agents.

## Diagram

```mermaid
flowchart LR
  n0["pallets/click<br/><small>Pinned at tag 8.5.1</small>"]
  n1["Feature specs<br/><small>Instruction, test, patch</small>"]
  n2["factory.py<br/><small>Build and validate</small>"]
  n3["Local gates<br/><small>Flake, mutation, symbols</small>"]
  n4["Harbor in Docker<br/><small>nop and oracle runs</small>"]
  n5["Five task packages<br/><small>tasks/click-*</small>"]
  n0 --> n1
  n1 --> n2
  n2 --> n3
  n2 --> n4
  n3 --> n5
  n4 --> n5
```

## Components

| Component | Location | Responsibility |
|---|---|---|
| Pipeline | `pipeline/factory.py` | Build, validate and report commands |
| Specs | `pipeline/specs/` | One folder per feature |
| Generated tasks | `tasks/` | Five Harbor packages |
| Reports | `reports/` | Validation results |
| Technical notes | `TECHNICAL_EXPLANATION.md` | How it works in detail |
| Demo script | `scripts/quick_demo.ps1` | Two-minute demo |

## Data flow

1. Clone the base repository at the pinned tag
2. Read each feature spec
3. Generate the task package from templates
4. Run the nop, oracle, flake, mutation and symbol gates
5. Write one row per task to the validation report

## Key design decisions

- Everything is pinned to one commit, so results can be repeated
- Mutation testing measures test strength rather than assuming it
- Test lists come from Linux Docker runs, because that is where agents are graded

## Limitations and current status

**Status:** Completed - all five tasks accepted by the project's own gates

- Two tasks let a small number of mutants survive (see the report)
- Harbor results shown are saved results; they were not re-run for the video
- The mutation limit is 60%, and the duration task is accepted with 78%, so two broken versions pass its tests
