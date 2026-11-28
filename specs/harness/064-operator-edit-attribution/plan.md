# 064 Operator Edit Attribution — Plan

## Approach

Keep the rule, fix the attribution. The guard should revert **what the run wrote**,
not whatever it finds dirty. Everything else follows from that one change.

1. **Snapshot at start.** Before the crew runs, record `git status --porcelain`
   (path + XY codes) into the run state, alongside the existing `base_sha`. This is
   the set of things the run did not cause.
2. **Scope the candidate set.** `_revert_out_of_scope()` currently receives
   `_git_changed()` at save time. Pass it the recorded step delta
   (`_step_paths`, already threaded into `task_writable_paths`) minus the start
   snapshot. Out-of-scope crew writes still revert; operator paths cannot appear.
3. **Protect the index.** Revert with a worktree-only restore for tracked paths
   (`git checkout -- <paths>` / `git restore --worktree`) and never run a reset that
   touches the index, so a staged operator deletion survives.
4. **Persist the record on abnormal stop.** Write `out_of_scope_reverted`, the
   archive path and a one-line operator warning as it happens (journal +
   `human_log.txt`), not only in the final `run.json` the dead 18:04 run never wrote.
5. **Tests.** Extend the existing coverage in `tests/test_hardening_053.py` and
   `tests/test_scope.py` rather than adding a new file.

## Risks / Open questions

- **Genuinely stray files.** Today a leftover out-of-scope file from an earlier
  crashed run gets swept by the next run. With attribution, it becomes
  `preexisting_dirty` and is left alone. Accepted: silently reverting a human's file
  is worse than leaving one stale file for `make swarm-log` to surface.
- **Worktree mode.** `swarm-parallel` runs tasks in worktrees, so the snapshot must
  be taken inside the task's worktree, not the shared root.
- **`SWARM_REVERT_OUT_OF_SCOPE` is undocumented** (no hit in `docs/*.md`). AC-5 fixes
  that; the flag stays the escape hatch.
