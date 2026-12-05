# 075 Fail-Closed Operations — Tasks

- [ ] T1 (AC-1): Add `src/swarm/spend.py`, the rolling-24h ledger and
  `run.json.spend`; tests in `tests/test_spend.py`.
- [ ] T2 (AC-2): Add `src/swarm/sandbox.py` and the required-mode refusal;
  tests in `tests/test_sandbox.py`/`tests/test_preflight.py`.
- [ ] T3 (AC-3): Force approval for risk class 3/protected paths and block the
  push; tests in `tests/test_guards.py`/`tests/test_flow.py`.
- [ ] T4 (AC-4): Replace destructive cleanup with archive + `git revert`; tests
  in `tests/test_hardening_053.py`.
- [ ] T5 (AC-5): Process-group kill/reap test in `tests/test_bounded.py`.
- [ ] T6 (AC-6): Run `pytest -q`, `ruff check .` and `make factory-audit`, then release/pin.
