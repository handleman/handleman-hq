# 076 Deterministic Localization and Repo Map — Plan

1. `localize.py`: parse pytest short test summary/stack traces, generic
   `File "x", line N`, and `tsc`/svelte-check diagnostics; score files by
   frequency + recency; cap the list.
2. `repomap.py`: parse Python `ast` imports/defs and TS via regex/tree-sitter
   if available; build a symbol graph; rank by brief paths/tests/imports.
3. `prompts`: add a compact `LOCALIZATION`/`REPO MAP` block before the task
   brief; cap chars and label it as evidence, not instructions.
4. `hq localize`/`run.json.localization`; tests with fixture traces.
5. Measure one 046/073 task: read_chars, tokens, cost, green.

## Risks

- Tree-sitter unavailable; fall back to regex/ast.
- A wrong localization can anchor the model; keep the brief’s paths and the
  full gate evidence as the override.
- Repo map can grow; cap and rank.
