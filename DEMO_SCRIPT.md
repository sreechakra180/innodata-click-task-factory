# Demo script: Coding Task Factory for click

Video: [watch the video](https://sreechakra180.github.io/project-videos/innodata-click-task-factory/) (3:28, 1080p)

| Time | On screen | Narration |
|---|---|---|
| 0:00 | I broke the right answer on purpose | Nine small mistakes went into correct code, one at a time. The tests should catch all of them. They missed two. |
| 0:08 | How do you test a coding agent? | To test an A I that writes code, you need fair tasks. A wrong solution must fail, and a right one must pass. Every time. |
| 0:18 | How do you test a coding agent? | Writing such tasks by hand is slow. This project builds them from Click, a real Python library, and tests the tasks themselves. |
| 0:27 | What it can do | These are the main features. Builds task packages from one pinned commit. Checks that doing nothing scores 0 and the reference scores 1. Repeats runs to find flaky tests. |
| 0:39 | What it can do | Also: mutation check to see if tests catch broken code. One report row per task. |
| 0:46 | Architecture | Each task starts with one new feature for the library. |
| 0:50 | Architecture | The factory builds a package, and sends it through several gates. |
| 0:54 | Architecture | Only accepted tasks are delivered. |
| 0:58 | One run, step by step | Here is one run, step by step. Clone the base repository at the pinned tag. Read each feature spec. Generate the task package from templates. |
| 1:09 | One run, step by step | Then: run the nop, oracle, flake, mutation and symbol gates. Write one row per task to the validation report. |
| 1:18 | How the code is organised | The code has 6 main parts: pipeline, specs, generated tasks, reports, technical notes and demo script. |
| 1:26 | How the code is organised | The best place to start reading is the first one. Its job: build, validate and report commands. |
| 1:33 | One task | This is all the agent gets to read. Exact rules, but not the solution. |
| 1:39 | One task | Special cases are written down too. So nobody can say that the test is unfair. |
| 1:45 | Is everything named? | One gate checks this: if a hidden test uses a new name, the instruction must mention it. All five pass. |
| 1:53 | Breaking it on purpose | The best idea is this one. The factory takes the right solution, and breaks it in many small ways. |
| 2:00 | Breaking it on purpose | For example, and becomes or. A good test must notice every one. |
| 2:06 | The result | Doing nothing scores zero, and the right solution scores one. In all five tasks. |
| 2:13 | The result | But in the duration task, two of nine broken versions were not noticed. Its tests should be stronger. |
| 2:20 | Clean up, always | Every broken version is replaced by the original again, even after a crash. |
| 2:26 | Design choices | Why is it built this way? Everything is pinned to one commit, so results can be repeated. |
| 2:32 | Design choices | Another choice: mutation testing measures test strength rather than assuming it. |
| 2:37 | Design choices | And one more: test lists come from Linux Docker runs, because that is where agents are graded. |
| 2:44 | Size and tools | It is built with Python 3.12, pytest, Docker, Harbor 0.25 and git. |
| 2:51 | Size and tools | In total, it has about 2,076 lines of code in 56 files, and 70 automated tests. |
| 2:59 | What a reviewer should know | The limit is sixty percent. For a benchmark, I would ask for at least ninety. |
| 3:05 | What a reviewer should know | The results from Docker are saved ones. I did not run them again for this video. |
| 3:11 | Run it yourself | To run it yourself, there are three commands. You find them in the README. |
| 3:17 | Run it yourself | Its status today: completed, all five tasks accepted by the project's own gates. |
| 3:23 | Closing card | Tests decide who is good. So test the tests. |

<!-- detailed-video:end -->
