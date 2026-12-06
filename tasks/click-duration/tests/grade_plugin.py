"""Pytest plugin that records one outcome per test node id.

Used both inside the task container (via tests/test.sh) and by the local
validator. Set GRADE_OUT to the JSON file to write at the end of the session.
"""

import json
import os

_results: dict[str, str] = {}


def pytest_runtest_logreport(report):
    if report.when == "call":
        _results[report.nodeid] = report.outcome
    elif report.failed:
        _results[report.nodeid] = "error"
    elif report.when == "setup" and report.skipped:
        _results[report.nodeid] = "skipped"


def pytest_sessionfinish(session):
    out = os.environ.get("GRADE_OUT")
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(_results, fh, indent=1, sort_keys=True)
