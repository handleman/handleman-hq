# 070 Autonomous Completion — Tasks

- [x] T1 (AC-1): Auto verify-only after a green cap. Change the resume predicate
  in `src/swarm/budget.py`, keep the delta on `_BudgetExhausted`, and run the
  verify-only flow from `src/swarm/flow.py:run_tasks`. Tests in
  `tests/test_budget_isolation.py` and `tests/test_flow.py`.
- [x] T2 (AC-2): Retry a gate `124` once in `src/swarm/flow.py` and record
  `run.json.gate_timeouts`. Tests in `tests/test_gates.py`/`tests/test_flow.py`.
- [x] T3 (AC-3): Escalate an implementer phase timeout once in
  `src/swarm/flow.py:_run_crew_v2`. Test in `tests/test_flow_v2.py`.
- [x] T4 (AC-4): Add hard/soft rescue lines to `src/swarm/report.py`; tests in
  `tests/test_report.py`.
- [x] T6 (AC-4): Add the oversized-task warning to `src/swarm/readiness.py`;
  tests in `tests/test_readiness.py`.
- [x] T5 (AC-5): Run pytest/ruff/`factory-audit`, bump to 0.9.3, pin the app and
  confirm `make swarm-test`/`spec-check` plus a cap-after-green pilot.
