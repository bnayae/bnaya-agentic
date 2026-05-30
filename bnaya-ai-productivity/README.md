# bnaya-ai-productivity

Productivity tools for building Claude Code skills and agents.

## Skills

### tool-ify

Optimizes an existing skill or agent by finding instructions that are fully
deterministic (same input → same output, no judgment) and extracting them into
small, tested scripts — then rewriting the prose to call those scripts. This
runs faster and uses fewer tokens than asking the model to do the work in prose
every time.

It only extracts a step when it can generate tests and prove the script behaves
the same as the original instruction. Anything requiring judgment stays as prose.

See `skills/tool-ify/SKILL.md`.
