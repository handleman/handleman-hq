# 071 Round Read Budget — Tasks

- [x] T1 (AC-1): Add the per-round read-char budget to `src/swarm/tool_log.py`
  and enforce it in `src/swarm/tools_guarded.py` for writer roles; tests in
  `tests/test_tool_log.py`.
- [x] T2 (AC-2): Record `read_chars`/`read_budget` in `run.json.rounds` from
  `src/swarm/flow.py`; assert it in `tests/test_flow_v2.py`.
- [x] T3 (AC-3): Prove auditor/verifier reads are unaffected and a writer gets a
  short block message; tests in `tests/test_tool_log.py`/`tests/test_search.py`.
- [x] T4 (AC-4): Run pytest/ruff/`factory-audit`, bump to 0.9.4, pin the app and
  confirm `make swarm-test`/`spec-check`.
