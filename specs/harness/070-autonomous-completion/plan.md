# 070 Autonomous Completion — Plan

1. `budget.resume_ready(gates_green, changed)` no longer requires a review pass.
   On `_BudgetExhausted` with a green delta, keep the delta and set
   `resume_ready`. `run_tasks` runs a second `SwarmFlow(verify_only=True)` in
   the same invocation; green commits/records, red stops and leaves the delta.
2. `_run_gates`/`_gate_evidence`: if a command records `124`, rerun it once via
   the harness fallback, re-read evidence, and record `gate_timeouts` in
   run.json. A second `124` is a real timeout.
3. `_run_crew_v2`: catch a crew phase timeout from `_kickoff`; if the task wall
   remains and another round exists, feed back the timeout and continue
   (the next round uses the escalation model). Otherwise re-raise.
4. `report.rescue_rate` gains hard/soft counts; readiness adds a
   `task_oversized` warning for >3 files or >2 ACs.
5. Tests: a capped green task auto-finishes; a 124 gate is retried; a
   first-round phase timeout escalates; report/readiness lines. Release 0.9.3.
