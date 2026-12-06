"""Turn recorded test outcomes into a Harbor reward.

Rule (from the hackathon spec):
  * any regression test (pass_to_pass) that does not pass -> 0.0
  * otherwise, the share of feature tests (fail_to_pass) that pass -> 1.0 when all pass

Inside the container this runs as: python /tests/grade.py
"""

import json
import sys


def compute_reward(results: dict, fail_to_pass: list, pass_to_pass: list) -> float:
    if any(results.get(node) != "passed" for node in pass_to_pass):
        return 0.0
    if not fail_to_pass:
        return 0.0
    passed = sum(results.get(node) == "passed" for node in fail_to_pass)
    return passed / len(fail_to_pass)


def main(argv: list[str]) -> int:
    base = argv[1] if len(argv) > 1 else "/tests"
    results_path = argv[2] if len(argv) > 2 else "/logs/verifier/results.json"
    reward_path = argv[3] if len(argv) > 3 else "/logs/verifier/reward.txt"

    with open(results_path, encoding="utf-8") as fh:
        results = json.load(fh)
    with open(f"{base}/fail_to_pass.json", encoding="utf-8") as fh:
        fail_to_pass = json.load(fh)
    with open(f"{base}/pass_to_pass.json", encoding="utf-8") as fh:
        pass_to_pass = json.load(fh)

    reward = compute_reward(results, fail_to_pass, pass_to_pass)
    with open(reward_path, "w", encoding="utf-8") as fh:
        fh.write(f"{reward:.4f}\n")
    print(f"reward={reward:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
