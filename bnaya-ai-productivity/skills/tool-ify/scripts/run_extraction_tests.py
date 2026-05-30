#!/usr/bin/env python3
"""Run a generated test file and report pass/fail as machine-readable JSON.

tool-ify uses this to decide whether an extracted script is equivalent to the
prose it replaces. The test file must define `test_*` functions and, when run
directly, exercise them (printing per-test results and exiting non-zero on
failure). The convention tool-ify generates is a `__main__` block that loops
over the `test_*` functions and prints `ALL_PASS` at the end.

This runner executes the file as a subprocess (so a crashing or failing test
can never take down the runner) and always reports the result as JSON on
stdout — including when the file is missing or unreadable, so the caller can
branch programmatically and never has to parse a Python traceback.

Usage:
    run_extraction_tests.py <path-to-test-file.py>

Output (stdout): JSON {"passed": bool, "returncode": int, "output": str}
"""
import json
import os
import subprocess
import sys


def run_tests(test_path: str) -> dict:
    if not os.path.isfile(test_path):
        return {
            "passed": False,
            "returncode": 2,
            "output": f"test file not found: {test_path}",
        }
    proc = subprocess.run(
        [sys.executable, test_path],
        capture_output=True, text=True,
    )
    return {
        "passed": proc.returncode == 0,
        "returncode": proc.returncode,
        "output": (proc.stdout + proc.stderr).strip(),
    }


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(json.dumps({
            "passed": False,
            "returncode": 2,
            "output": "usage: run_extraction_tests.py <test-file.py>",
        }))
        return 2
    result = run_tests(argv[0])
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
