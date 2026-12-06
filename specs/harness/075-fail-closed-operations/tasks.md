# 075 Fail-Closed Operations — Tasks

- [x] T1 (AC-1): Add `src/swarm/spend.py`, the rolling-24h ledger and
  `run.json.spend`; tests in `tests/test_spend.py`.
- [x] T2 (AC-2): Add `src/swarm/sandbox.py` and the required-mode refusal;
  tests in `tests/test_sandbox.py`/`tests/test_preflight.py`.
- [x] T3 (AC-3): Force approval for risk class 3/protected paths and block the
  push; tests in `tests/test_guards.py`/`tests/test_flow.py`.
- [x] T4 (AC-4): Replace destructive cleanup with archive + `git revert`; tests
  in `tests/test_hardening_053.py`.
- [x] T5 (AC-5): Process-group kill/reap test in `tests/test_bounded.py`.
- [x] T6 (AC-6): Run `pytest -q`, `ruff check .` and `make factory-audit`, then release/pin.

**Green 2026-12-06:** `swarm/spend.py` persists a rolling-24h ledger in the runs dir; `_check_budget` checks it before the next model call and stops with `daily_budget`; default `$25/day` (fail-closed), `0` disables; local free runs bypass it; `run.json.spend` records the snapshot. Tests cover prune/persistence/limit/disable. Factory 1098 passed, 9 skipped; ruff/audit clean. T2–T6 remain.

**Green 2026-12-06:** class 3/protected deltas set `approval_required` before the commit and hold at `awaiting_approval`; `SWARM_RISK_APPROVAL=0` opts out; tests cover class 3 vs class 1. Factory 1107 passed, 9 skipped; ruff/audit clean. T2/T4/T5/T6 remain.

**Green 2026-12-06:** failed merge push archives `rollback/merge.patch` and uses `reset --keep` (never `reset --hard`); the operator file survives and the regression test proves it. Factory 1108 passed, 9 skipped; ruff/audit clean. T2/T5/T6 remain.

**Green 2026-12-06:** guarded shell commands run in their own process group; a timeout kills the whole tree and reaps it; a real orphan test proves a grandchild does not survive. Factory 1109 passed, 9 skipped; ruff/audit clean. T2/T6 remain.

**Green 2026-12-06:** sandbox-required mode uses the validated whole-flow Docker backend (`sandbox.sh`, `SWARM_SANDBOX=1`); a host run refuses and preflight reports/fails closed when required; default is opt-in until a target image is validated. Release v0.9.14.
