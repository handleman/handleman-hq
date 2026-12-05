# 069 Full Task Briefs — Plan

1. Extend `SpecTask` with `headline` (defaults to the brief when constructed
   directly in tests). `parse_tasks_md` sets `brief` to the full indented block
   and `headline` to its first line.
2. `done.task_hash` uses `headline or brief`, preserving every existing hash.
3. Add tests for continuation capture, stopping at a non-indented line, the
   headline-only hash, and `budget.task_profile` seeing a multi-line frontend
   brief. Run the full factory suite, ruff and `factory-audit`.
4. Release 0.9.2, pin the app and verify `make swarm-test`/`spec-check` plus the
   done ledger (no task reopens).
