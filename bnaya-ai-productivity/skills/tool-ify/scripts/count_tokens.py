#!/usr/bin/env python3
"""Deterministic, dependency-free token estimator.

This does NOT call a real tokenizer (none is guaranteed available). It uses a
fixed blended heuristic so the same text ALWAYS produces the same number. Its
job is a consistent before/after comparison when tool-ify extracts prose into
scripts — report it as an estimate, not an exact provider token count.

Heuristic: average of a character-based estimate (chars / 4) and a word-based
estimate (words / 0.75), rounded to the nearest integer. Both are standard
rough approximations of GPT/Claude-family tokenization.

Usage:
    count_tokens.py "<text>"            # print token estimate for the text
    count_tokens.py --file <path>       # print token estimate for a file
    count_tokens.py --before A --after B  # print before/after/delta as JSON
"""
import argparse
import json
import sys


def estimate_tokens(text: str) -> int:
    stripped = text.strip()
    if not stripped:
        return 0
    char_estimate = len(stripped) / 4.0
    word_estimate = len(stripped.split()) / 0.75
    return round((char_estimate + word_estimate) / 2.0)


def _read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Estimate tokens deterministically.")
    parser.add_argument("text", nargs="?", help="Text to estimate.")
    parser.add_argument("--file", help="Read text from a file instead.")
    parser.add_argument("--before", help="Path to the 'before' file for a delta.")
    parser.add_argument("--after", help="Path to the 'after' file for a delta.")
    args = parser.parse_args(argv)

    if args.before or args.after:
        if not (args.before and args.after):
            parser.error("--before and --after must be used together")
        before = estimate_tokens(_read(args.before))
        after = estimate_tokens(_read(args.after))
        print(json.dumps({
            "before": before,
            "after": after,
            "delta": after - before,
            "saved": before - after,
        }))
        return 0

    if args.file:
        if args.text is not None:
            parser.error("pass either positional text or --file, not both")
        print(estimate_tokens(_read(args.file)))
        return 0

    if args.text is None:
        parser.error("provide text, --file, or --before/--after")
    print(estimate_tokens(args.text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
