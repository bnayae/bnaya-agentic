import json
import os
import subprocess
import sys
import tempfile

RUNNER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "run_extraction_tests.py",
)

# Self-running test files: a test function plus a __main__ loop that exercises
# it and exits non-zero on failure. This is the convention tool-ify generates,
# so the runner can trust the subprocess exit code without injecting anything.
_PASSING = (
    "def test_ok():\n"
    "    assert 1 + 1 == 2\n"
    "\n"
    "if __name__ == '__main__':\n"
    "    test_ok()\n"
    "    print('ALL_PASS')\n"
)
_FAILING = (
    "def test_bad():\n"
    "    assert 1 + 1 == 3\n"
    "\n"
    "if __name__ == '__main__':\n"
    "    test_bad()\n"
    "    print('ALL_PASS')\n"
)


def _run(test_source: str) -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as handle:
        handle.write(test_source)
        path = handle.name
    try:
        proc = subprocess.run(
            [sys.executable, RUNNER, path],
            capture_output=True, text=True,
        )
        return json.loads(proc.stdout)
    finally:
        os.unlink(path)


def test_passing_test_file_reports_passed_true():
    result = _run(_PASSING)
    assert result["passed"] is True
    assert result["returncode"] == 0


def test_failing_test_file_reports_passed_false():
    result = _run(_FAILING)
    assert result["passed"] is False
    assert result["returncode"] != 0


def test_output_is_captured_as_string():
    result = _run(_PASSING)
    assert isinstance(result["output"], str)
    assert "ALL_PASS" in result["output"]


def test_missing_file_still_reports_json():
    # The runner must never crash the caller: a nonexistent path returns a
    # well-formed JSON failure on stdout, not a Python traceback.
    proc = subprocess.run(
        [sys.executable, RUNNER, "/tmp/tool_ify_definitely_missing_12345.py"],
        capture_output=True, text=True,
    )
    result = json.loads(proc.stdout)
    assert result["passed"] is False
    assert result["returncode"] != 0


def test_wrong_arg_count_still_reports_json():
    proc = subprocess.run(
        [sys.executable, RUNNER],
        capture_output=True, text=True,
    )
    result = json.loads(proc.stdout)
    assert result["passed"] is False


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("ALL_PASS")
