import json
import os
import subprocess
import sys
import tempfile

RUNNER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "run_extraction_tests.py",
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
    result = _run("def test_ok():\n    assert 1 + 1 == 2\n")
    assert result["passed"] is True
    assert result["returncode"] == 0


def test_failing_test_file_reports_passed_false():
    result = _run("def test_bad():\n    assert 1 + 1 == 3\n")
    assert result["passed"] is False
    assert result["returncode"] != 0


def test_output_is_captured():
    result = _run("def test_ok():\n    assert True\n")
    assert "output" in result


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("ALL_PASS")
