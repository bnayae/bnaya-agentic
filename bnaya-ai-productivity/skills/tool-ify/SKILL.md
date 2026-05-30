---
name: tool-ify
description: Use when optimizing or refactoring an existing Claude skill or agent to run faster and use fewer tokens — when a SKILL.md or agent file describes deterministic work in prose (format conversions, validation, parsing, file ops, math, regex, fixed command sequences) that should be real scripts instead. Triggers on requests like "make this skill cheaper/faster", "tool-ify this", "turn these instructions into scripts", "extract the deterministic steps", or "reduce this agent's token usage". Extracts only provably-deterministic steps into tested scripts and rewrites the prose to call them; leaves judgment work as prose.
---

# tool-ify

## Overview

Skills and agents often describe in prose work that a computer should just do:
convert this format, validate against that schema, run these commands in order.
Asking the model to do deterministic work every time is slow and burns tokens.
**tool-ify** finds the fully-deterministic instructions in a target skill/agent,
extracts each into a small tested script, and rewrites the prose to call the
script — while leaving anything that needs judgment as prose.

**Core principle:** Never replace prose with a script unless tests prove the
script does the same thing. Token savings are worthless if behavior drifts. Be
aggressive about *finding* candidates; be conservative about *committing* them.

## When to use

- Optimizing an existing skill or agent for speed / token cost.
- A SKILL.md or agent file has steps that are mechanical and repetitive.
- The user says "tool-ify", "extract the deterministic parts", "make this
  cheaper", or similar.

When NOT to use: authoring brand-new skills from scratch (that is design work —
use a skill-creation skill), or when the target is essentially all judgment
(this skill will correctly extract nothing and say so).

## Inputs

Ask for / confirm the path to the target skill or agent (a `SKILL.md`, an agent
`.md`, or its directory). Resolve `THIS_SKILL` to the directory containing this
SKILL.md so you can call the bundled scripts:
- token counter: `THIS_SKILL/scripts/count_tokens.py`
- test runner:   `THIS_SKILL/scripts/run_extraction_tests.py`
- rubric:        `THIS_SKILL/references/determinism-rubric.md`

## Pipeline

Work through these steps in order. Track them with a todo list.

### 1. Load the target

Read the target file(s) and note any `scripts/` it already bundles (so you do
not duplicate existing tools). If the target is unreadable or is not a skill /
agent, stop and tell the user.

### 2. Segment and classify

Break the instructions into discrete steps. Read
`THIS_SKILL/references/determinism-rubric.md` and tag each step:
- **deterministic** — extraction candidate
- **judgment** — stays as prose
- **hybrid** — split; extract only the deterministic core, keep the deciding
  prose that calls it

If nothing is deterministic, skip to step 6 and report that honestly. Do not
force extractions.

### 3. Extract each candidate into a script

For each deterministic block, write a standalone script into the TARGET's
`scripts/` directory (create it if needed). Pick the simplest fitting language
(Python / Bash / Node). Keep each script single-purpose, with a clear CLI:
inputs as args or stdin, result on stdout, non-zero exit on error. Prefer the
standard library; avoid adding dependencies.

### 4. Generate tests and run them — the fail-safe

For each extracted script, write a test file that exercises it. Derive cases
from the **examples already in the original instructions** first (those define
the intended behavior), then add obvious edge cases (empty input, boundary
values). Make the test file runnable on its own: define `test_*` functions and,
at the bottom, a small loop that calls each, prints a line per test, and exits
non-zero on the first failure (a `__main__` block that raises on failure does
this — the bundled runner trusts the file's exit code).

Run it with the bundled runner:

```bash
python3 THIS_SKILL/scripts/run_extraction_tests.py <path-to-the-test-file>
```

It prints JSON `{"passed": bool, "returncode": int, "output": "..."}`.

- **passed: true** → keep the extraction; proceed.
- **passed: false** → fix the script and re-run. If you cannot make it green,
  **abandon this one extraction**: delete the script and its test, leave the
  original prose untouched, and note it in the report. Never ship an unproven
  script or partially break the target.

### 5. Rewrite the instructions

For each kept extraction, replace the prose with a concise instruction to call
the script: what it does, how to invoke it (exact command), its inputs and
outputs, and when to use it. Keep the surrounding prose's voice. Leave judgment
and hybrid-judgment prose in place (hybrid prose now calls the new script).

If the target skill/agent ships its own test suite, run it after rewriting to
confirm you did not break the target's existing behavior. The per-extraction
tests prove each new script in isolation; the target's own tests guard the whole.

### 6. Report

Print a summary:
- **Extracted** — each script created, the prose it replaced, and its test
  result.
- **Kept as prose** — steps left as judgment, with a one-line reason each.
- **Abandoned** — any candidate whose tests could not pass, and why.
- **Token savings** — run the counter on the target's instruction text before
  and after:

  ```bash
  python3 THIS_SKILL/scripts/count_tokens.py --before <before.md> --after <after.md>
  ```

  Report the `saved` number as an estimate (the counter is a consistent
  heuristic, not exact provider tokenization).
- **Files touched** — list every file created or modified so the user can
  review or revert.

## Notes

- Edits are made in place in the target. Because every change is committed in
  the user's repo (or reviewable as a diff), the user can always revert.
- This skill dogfoods its own thesis: token counting and test running are
  themselves deterministic, so they are scripts here — not prose for the model
  to re-derive each run.
