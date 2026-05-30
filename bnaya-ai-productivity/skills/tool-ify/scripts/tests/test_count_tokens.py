import json
import os
import subprocess
import sys
import tempfile

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPTS_DIR)

from count_tokens import estimate_tokens

SCRIPT = os.path.join(SCRIPTS_DIR, "count_tokens.py")


def test_empty_string_is_zero():
    assert estimate_tokens("") == 0


def test_whitespace_only_is_zero():
    assert estimate_tokens("   \n\t  ") == 0


def test_deterministic_same_input_same_output():
    text = "Convert the JSON file to YAML and validate the schema."
    assert estimate_tokens(text) == estimate_tokens(text)


def test_longer_text_has_more_tokens():
    short = "one two three"
    long = "one two three four five six seven eight nine ten eleven twelve"
    assert estimate_tokens(long) > estimate_tokens(short)


def test_known_value_is_stable():
    # Locks the heuristic so accidental changes are caught.
    # "hello world" -> 11 chars, 2 words; the blended average rounds to 3.
    assert estimate_tokens("hello world") == 3


def test_before_after_delta_mode():
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as b:
        b.write("convert this by hand, reformatting every key carefully")
        before_path = b.name
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as a:
        a.write("run convert.py")
        after_path = a.name
    try:
        proc = subprocess.run(
            [sys.executable, SCRIPT, "--before", before_path, "--after", after_path],
            capture_output=True, text=True,
        )
        result = json.loads(proc.stdout)
        assert result["saved"] == result["before"] - result["after"]
        assert result["saved"] > 0
    finally:
        os.unlink(before_path)
        os.unlink(after_path)


def test_file_and_text_together_is_rejected():
    # The two input modes are mutually exclusive; combining them must error
    # rather than silently ignoring the positional text.
    proc = subprocess.run(
        [sys.executable, SCRIPT, "hello", "--file", "/tmp/whatever.txt"],
        capture_output=True, text=True,
    )
    assert proc.returncode != 0


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("ALL_PASS")
