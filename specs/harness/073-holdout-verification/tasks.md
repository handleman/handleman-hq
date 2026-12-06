# 073 Holdout Verification — Tasks

- [x] T1 (AC-1): Add `swarm/holdout.py` with command/HTTP/browser runners and
  validation; tests in `tests/test_holdout.py`.
- [x] T2 (AC-2): Wire holdouts into the v2 gate path and `holdout_failed`; tests
  in `tests/test_flow_v2.py`/`tests/test_holdout.py`.
- [x] T3 (AC-3): Add the fresh-context critic crew and verdict merge; tests in
  `tests/test_crew.py`/`tests/test_acceptance.py`.
- [x] T4 (AC-4): Add `--selftest` and missing/executed holdout cases;
  `pytest tests/test_holdout.py -q`.
- [x] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`, release/pin and pilot on a product spec.

**Green 2026-12-06:** `swarm/holdout.py` supports command/HTTP/browser-command with timeouts and deterministic assertions; holdouts run after e2e and before the auditor, block with `holdout_failed`, and record `run.json.holdout`; the auditor receives the holdout evidence with no author transcript; `--selftest` proves a passing holdout can fail. Factory 1093 passed, 9 skipped; ruff/audit clean. Release v0.9.11.
