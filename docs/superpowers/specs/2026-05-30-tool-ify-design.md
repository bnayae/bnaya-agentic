# Design: `bnaya-ai-productivity` plugin & `tool-ify` skill

**Date:** 2026-05-30
**Status:** Approved (pending written-spec review)

## Purpose

A skill that optimizes the development of skills and agents by converting
**textual instructions into tools**. Instead of asking the LLM to perform a step
in prose, identify the steps that are fully deterministic and extract them into
real code (scripts) that the skill/agent calls. This is faster to execute and
saves tokens, while keeping behavior provably equivalent.

## Scope & Decisions

- **Plugin:** `bnaya-ai-productivity` (one skill for now).
- **Skill:** `tool-ify`.
- **Primary mode:** *optimize an existing* skill/agent (refactor / retrofit).
  Design-time co-authoring of new skills is a lighter secondary capability.
- **Tool form produced:** standalone **scripts** (Python/Bash/Node) **plus
  rewritten instruction text** that calls them. No MCP generation.
- **Extraction line:** **only fully-deterministic** steps. Same input always
  yields identical output with zero semantic judgment. Anything needing judgment
  stays as prose.
- **Safety net:** for every extracted script, **generate tests and auto-run
  them** to prove equivalence before committing the change.
- **Deliverable:** **edit the target in place** (write scripts into its
  `scripts/` dir, rewrite its SKILL.md) and print a **summary report** including
  a measured token-savings estimate. Every touched file is listed so the user
  can review/revert.

## Architecture

Approach A: a single linear orchestration skill with a small number of bundled
helper scripts. The skill prose drives the pipeline; the bundled scripts are the
parts of the skill's own work that are themselves deterministic (the skill
dogfoods its principle).

```
bnaya-ai-productivity/
├── .claude-plugin/
│   └── plugin.json
└── skills/
    └── tool-ify/
        ├── SKILL.md
        ├── references/
        │   └── determinism-rubric.md     # classification heuristics, loaded on demand
        └── scripts/
            ├── count_tokens.py           # deterministic: before/after token measurement
            └── run_extraction_tests.py   # deterministic: runs generated tests, reports pass/fail
```

### Why these two scripts ship with the skill

`count_tokens.py` and `run_extraction_tests.py` are genuinely deterministic, so
the skill uses real tools for them rather than asking the model to "estimate
tokens" or eyeball test results. This both improves reliability and demonstrates
the skill's own thesis.

## Core Pipeline

When triggered on a target skill/agent file, the host agent follows this
pipeline:

1. **Load target** — read the target SKILL.md (or agent `.md`) and any scripts
   it already bundles.
2. **Segment & classify** — break the instructions into discrete steps and tag
   each:
   - **Deterministic** — same input → same output, no judgment. Extraction
     candidate.
   - **Judgment** — needs reasoning, creativity, or context-dependent decisions.
     Stays as prose.
   - **Hybrid** — a judgment step wrapping a deterministic core. Split: extract
     the core, keep the judgment prose that calls the script.
   Classification uses `references/determinism-rubric.md`.
3. **Extract** — for each deterministic block, write a standalone script
   (Python/Bash/Node — simplest fit) into the target's `scripts/` dir.
4. **Generate + run tests** — derive test cases from the examples in the
   original instructions, add obvious edge cases, then **run them**.
   - Green → proceed.
   - Red → fix and re-run; if it cannot be made to pass, **abandon that
     extraction** and leave the original prose untouched. Never replace prose
     with an unproven script.
5. **Rewrite instructions** — replace extracted prose with a concise instruction
   to call the script (inputs, outputs, when to use it).
6. **Report** — what was extracted, what was kept as judgment (and why), test
   results, and **measured** token savings (via `count_tokens.py`, before vs.
   after). List every file touched.

## Determinism Rubric (summary)

Core test: *"If I gave this step the same inputs a thousand times, would a
correct implementation produce identical output every time, with zero
judgment?"*

**Extract (deterministic):**
- Format/encoding conversions (JSON↔YAML, CSV parsing, date reformatting)
- Validation against a fixed schema or rule
- Regex / string transforms, fixed-structure templating
- File/dir operations, path manipulation
- Arithmetic, counting, sorting, dedup
- Fixed-shape API/CLI calls (same endpoint, mechanical param mapping)
- A fixed, ordered sequence of commands

**Keep as prose (judgment):**
- "decide", "choose", "if it seems", "appropriate", "best"
- Summarizing, drafting, naming, designing, quality review
- Context-dependent branching that needs reasoning

**Split (hybrid):** judgment selects/decides → deterministic core executes.
Extract only the core; prose calls it.

**Red flags that block extraction:** output depends on model knowledge, requires
understanding intent, or is "deterministic" only by encoding fuzzy heuristics as
brittle rules.

## Error Handling

- Target unreadable / not a skill → stop and tell the user.
- A candidate's tests can't go green → abandon that one extraction, keep its
  prose, note it in the report. Never partially break a skill.
- No deterministic instructions found → report says so honestly; no forced
  extractions.
- Edits are in-place; the report lists every file touched for review/revert.

## Validation (skill-creator eval loop)

Test cases: sample "messy" skills with obvious deterministic chunks —
- one with a JSON-reformat step,
- one with a fixed command sequence,
- one that is entirely judgment (skill must correctly extract nothing).

Assertions per case: scripts created where expected; tests generated **and
passing**; prose rewritten to call the scripts; the all-judgment case left
untouched; a measured token delta reported. With-skill vs. baseline (no skill)
runs, reviewed in the eval viewer.

## Out of Scope

- MCP tool/server generation.
- Recommendation-only mode (no file changes).
- Aggressive extraction of judgment steps by encoding heuristics as code.
