# 073 Holdout Verification — Tasks

- [ ] T1 (AC-1): Add `swarm/holdout.py` with command/HTTP/browser runners and
  validation; tests in `tests/test_holdout.py`.
- [ ] T2 (AC-2): Wire holdouts into the v2 gate path and `holdout_failed`; tests
  in `tests/test_flow_v2.py`/`tests/test_holdout.py`.
- [ ] T3 (AC-3): Add the fresh-context critic crew and verdict merge; tests in
  `tests/test_crew.py`/`tests/test_acceptance.py`.
- [ ] T4 (AC-4): Add `--selftest` and missing/executed holdout cases;
  `pytest tests/test_holdout.py -q`.
- [ ] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`, release/pin and pilot on a product spec.
