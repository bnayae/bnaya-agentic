# Determinism Rubric

Use this to classify each instruction in a target skill/agent. The goal is to
extract ONLY steps that are fully deterministic, so the replacement script is
provably equivalent and never introduces judgment drift.

## The core test

> If I gave this step the same inputs a thousand times, would a correct
> implementation produce identical output every time, with zero judgment?

If yes → **deterministic** (extraction candidate).
If no → **judgment** (keep as prose).
If it is a judgment decision wrapped around a deterministic core → **hybrid**
(split: extract the core, keep the deciding prose that calls it).

## Extract (deterministic)

- Format / encoding conversions (JSON↔YAML, CSV parsing, base64, date reformatting)
- Validation against a fixed schema or explicit rule set
- Regex / string transforms; templating with a fixed structure
- File and directory operations; path manipulation
- Arithmetic, counting, sorting, deduplication
- Fixed-shape API or CLI calls (same endpoint, mechanical parameter mapping)
- A fixed, ordered sequence of commands ("run X, then Y, then Z")

## Keep as prose (judgment)

- Wording that signals a decision: "decide", "choose", "if it seems",
  "appropriate", "best", "as needed"
- Summarizing, drafting, naming, designing, reviewing for quality
- Context-dependent branching where choosing the branch needs reasoning
- Anything whose output depends on model knowledge or understanding intent

## Split (hybrid)

Pattern: judgment selects or decides → deterministic core executes.
Example: "Pick the config files that look stale, then pretty-print each as JSON."
- Keep as prose: "pick the config files that look stale" (judgment).
- Extract: "pretty-print a file as JSON" (deterministic core), called by the prose.

## Red flags — do NOT extract even if tempting

- The step is "deterministic" only because you encoded fuzzy heuristics as
  brittle rules (e.g. "detect the important section"). That is judgment in
  disguise and will rot.
- Output depends on external state that changes between runs (live data, time,
  randomness) unless that state is an explicit input. If unavoidable, it is not
  a clean extraction.
- You cannot write a test that pins the behavior. No test → no extraction.

## Worked examples

**Example 1**
Instruction: "Read the metadata block and convert its `date` field from
MM/DD/YYYY to ISO 8601."
Verdict: deterministic. Extract a `reformat_date` script; test with a few dates.

**Example 2**
Instruction: "Summarize the changes in this diff for the changelog."
Verdict: judgment. Keep as prose.

**Example 3**
Instruction: "Find the user-facing strings, then wrap each in the i18n helper
`t('...')`."
Verdict: hybrid. "Find the user-facing strings" is judgment (prose); "wrap a
given string in `t('...')`" is deterministic (extract + test).
