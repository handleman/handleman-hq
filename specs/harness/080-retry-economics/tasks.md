# 080 Retry Economics — Tasks

- [x] T1 (AC-2): Move the e2e weakening check into the round, before the
  auditor; reject deterministically and stop after two weakened rounds.
  `src/swarm/flow.py`.
- [x] T2 (AC-1, AC-3): Per-round cap (`SWARM_MAX_COST_PER_ROUND`) and
  `run.json.retry_cost`/`retry_rounds`/`retry_stop`. `src/swarm/flow.py`,
  `tests/test_retry_economics.py`.
- [x] T3 (AC-4): Readiness `task_names_run_artifact`.
  `src/swarm/readiness.py`, `tests/test_readiness.py`.
- [x] T4 (AC-5): Suite, ruff, audit; release and pin.

**Green 2026-12-07:** the weakening guard now rejects before the auditor (no
model call), two weakened rounds stop the run, a per-round ceiling keeps the
delta for a resume, retry cost is recorded, and a brief that names a run
artifact is rejected at readiness. Tests: `tests/test_retry_economics.py` (3),
`tests/test_readiness.py` (11).
