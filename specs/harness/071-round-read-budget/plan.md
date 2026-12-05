# 071 Round Read Budget — Plan

1. `swarm/tool_log.py`: add `READ_BUDGET_ENV`, a default 300k, `_ROUND["read_chars"]`,
   `read_budget()`, `read_chars()`, and `read_blocked()` (writer roles only).
2. `swarm/tools_guarded.py`: check `read_blocked()` at the top of
   `TrimmedFileReadTool._run` (also covers `FullFileReadTool`) and `SearchTool._run`;
   return a short BLOCKED message and record the blocked call.
3. `swarm/flow.py`: add `read_chars`/`read_budget` to each `state.rounds` entry.
4. Tests: `tests/test_tool_log.py` for the budget/reset/role split; a read-tool
   test that stops after the limit; `tests/test_flow_v2.py` round telemetry.
5. Release 0.9.4, pin the app and verify.
