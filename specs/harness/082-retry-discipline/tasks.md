# 082 Retry Discipline — Tasks

- [x] T1 (AC-1, AC-2): Retry policy and 60% retry-budget stop in the v2 loop;
  `--retry` / `SWARM_RETRY`. `src/swarm/flow.py`,
  `tests/test_flow_v2.py`.
- [x] T2 (AC-3): Blank-line continuations and `<task>-notes.md` in the brief.
  `src/swarm/spec_loader.py`, `tests/test_spec_loader.py`.
- [x] T3 (AC-4): Affected e2e selection. `src/swarm/flow.py`,
  `tests/test_flow_v2.py`.
- [x] T4 (AC-5): Suite, ruff, audit; release and pin.

**Green 2026-12-08:** retry policy, notes-file briefs and affected e2e are in;
tests in `tests/test_flow_v2.py` (25) and `tests/test_spec_loader.py` (8).
