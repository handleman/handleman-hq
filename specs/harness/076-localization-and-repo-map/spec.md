# 076 Deterministic Localization and Repo Map — Spec

Status: proposed (2026-12-06); optional follow-up to 071.

Approved 2026-12-06. Grill: localization on by default; repo-map injection behind `SWARM_REPOMAP=1` until the cost/latency comparison proves it.

## What / Why

071 bounds the symptom of context bloat; it does not tell the implementer
where to look. Agentless (localize → repair → validate, ~$0.34/issue) and
Aider’s repo map show the cheaper path: localize from failing tests/stack
traces/coverage, then hand the model a small, ranked set of symbols.

## Scope

- `swarm/localize.py`: from a failing gate/stack trace/coverage report, produce
  a bounded list of files/symbols with evidence (test name, line, stack frame).
- A lightweight repo map for Python/TS: imports + symbol definitions, ranked by
  relevance to the brief/tests; no network.
- Feed the map/localization into the implementer/coder prompt before reads;
  keep 071’s read budget as the backstop.
- `hq localize --changed` (or a task hook) prints the evidence for inspection.

## Acceptance Criteria

- [x] AC-1: On a known failing test, localization names the file/function that
  contains the failure (fixture test).
- [x] AC-2: The repo map generation is deterministic, handles Python and TS,
  and is bounded to a configurable size.
- [x] AC-3: The implementer prompt includes the localization/map; a cold-start
  task without a failing test still falls back to the brief’s named files.
- [x] AC-4: Tests cover stack traces, pytest failures, TS diagnostics, and an
  empty/changed set.
- [x] AC-5: Full suite/ruff/audit and a cost/latency comparison on one task.
