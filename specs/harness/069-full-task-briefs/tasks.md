# 069 Full Task Briefs — Tasks

- [x] T1 (AC-1): Extend `SpecTask` with `headline` and capture the full
  indented task block in `parse_tasks_md`; tests in `tests/test_spec_loader.py`
  for continuation lines, one-line tasks and a non-indented stop.
- [x] T2 (AC-2): Hash the headline in `done.task_hash` and prove a multi-line
  task keeps the pre-change hash in `tests/test_done.py`; no done entry reopens.
- [x] T3 (AC-3): Verify the full brief reaches `brief_paths`,
  `task_allowlist`, `guards.delta_record` and `budget.task_profile`; add the
  046-style multi-line classification case in `tests/test_task_budgets.py`.
- [x] T4 (AC-4): Run pytest/ruff/`factory-audit`, bump to 0.9.2, pin the app and
  confirm `make swarm-test`/`spec-check` and the ledger stay green.
