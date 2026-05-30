#!/usr/bin/env python3
"""Run a generated test file and report pass/fail as machine-readable JSON.

tool-ify uses this to decide whether an extracted script is equivalent to the
prose it replaces. The test file is expected to define `test_*` functions and,
when run directly, exercise them (raising on failure). This runner executes the
file as a subprocess and reports the result.

Usage:
    run_extraction_tests.py <path-to-test-file.py>

Output (stdout): JSON {"passed": bool, "returncode": int, "output": str}
"""
import json
import subprocess
import sys

# A small harness injected into test files that lack a __main__ block.
# It discovers test_* functions and calls them, exiting non-zero on failure.
_HARNESS = """
if __name__ == "__main__" or True:
    import sys as _sys
    _failures = 0
    for _name in sorted(list(globals().keys())):
        if _name.startswith("test_") and callable(globals()[_name]):
            try:
                globals()[_name]()
                print(f"PASS {_name}")
            except Exception as _exc:
                print(f"FAIL {_name}: {_exc}")
                _failures += 1
    if _failures:
        _sys.exit(1)
    print("ALL_PASS")
"""


def run_tests(test_path: str) -> dict:
    with open(test_path) as f:
        source = f.read()
    # Only inject harness if the file has no if __name__ == "__main__" block
    if '__name__ == "__main__"' not in source and "__name__ == '__main__'" not in source:
        augmented = source + _HARNESS
    else:
        augmented = source

    import tempfile, os
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tmp:
        tmp.write(augmented)
        tmp_path = tmp.name
    try:
        proc = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True, text=True,
        )
    finally:
        os.unlink(tmp_path)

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
