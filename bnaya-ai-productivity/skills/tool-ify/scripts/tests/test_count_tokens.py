import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from count_tokens import estimate_tokens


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
    # "hello world" -> 11 chars, 2 words. blended below rounds to 3.
    assert estimate_tokens("hello world") == 3


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("ALL_PASS")
