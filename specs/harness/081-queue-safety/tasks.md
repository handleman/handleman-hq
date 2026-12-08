# 081 Queue Safety — Tasks

- [x] T1 (AC-1): Explicit `--spec/--task` wins over `--resume`'s queue
  pointer. `src/swarm/flow.py`.
- [x] T2 (AC-2, AC-3): Skip `manual-only` tasks in `_open_task_ids`; test in
  `tests/test_queue_safety.py`. `src/swarm/flow.py`.
- [x] T3 (AC-3): Suite, ruff, audit; release and pin.

**Green 2026-12-08:** explicit args are honored; `manual-only` tasks record the
reason and are skipped. Tests: `tests/test_queue_safety.py`.
