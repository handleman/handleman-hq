# 075 Fail-Closed Operations — Plan

1. `swarm/spend.py`: append `{run, model, cost, ts}` to a daily ledger keyed by
   the contract’s `runs_dir`; `check` sums the rolling 24h before a call.
   Wire into `_check_budget`/`_kickoff`; `run.json.spend`.
2. `swarm/sandbox.py`: detect bwrap/sandbox-exec/Docker; wrap ShellTool argv;
   if required and unavailable, return a typed refusal. Preflight/`hq doctor`
   prints the backend.
3. `risk.py`/merge path: if the task’s risk class is 3 or the delta touches a
   protected path, force `require_approval` and never push; record approval.
4. Replace destructive cleanup paths with archive + `git revert`/worktree
   discard; regression test with a staged operator file.
5. Kill discipline: use a process group, kill children on timeout, reap and
   assert no leftovers in a test.

## Risks

- Sandbox portability (Linux/macOS); Docker optional.
- Daily ledger concurrency; single-writer file plus lock.
- Approval friction; only risk class 3/protected paths.
