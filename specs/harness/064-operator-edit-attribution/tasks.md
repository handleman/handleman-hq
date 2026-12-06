# 064 Operator Edit Attribution — Tasks

- [x] T1 (AC-1): Snapshot `git status --porcelain` (path + XY) into the run state and journal at start, next to `base_sha`, as `preexisting_dirty`.
- [x] T2 (AC-2): Feed `_revert_out_of_scope()` the recorded step delta minus the start snapshot instead of a live `_git_changed()` sweep; keep out-of-scope crew writes reverting.
- [x] T3 (AC-3): Restore tracked paths worktree-only and remove any index-touching reset, so a staged operator change survives a run; cover it in `tests/test_hardening_053.py`.
- [x] T4 (AC-4): Persist `out_of_scope_reverted` with the archive path as it happens (journal + `human_log.txt` warning) so an abnormally stopped run still reports it.
- [x] T5 (AC-5): Correct `docs/run-guards.md` to the real behaviour and document `SWARM_REVERT_OUT_OF_SCOPE=0`; add the 2026-11-28 incident to `docs/lessons.md`.
- [x] T6 (AC-6): Regression test in `tests/test_hardening_053.py` (pre-dirty out-of-scope file + staged deletion, trip the guard, assert both survive and the crew file reverts).
- [x] T7 (AC-1): Release the version, bump the app's `harness/requirements.txt` pin, and confirm a live app run leaves an operator's `AGENTS.md` edit untouched.

**Green 2026-12-06:** pre-existing dirty paths and the staged subset are recorded at run start and filtered from the revert set; `_revert_paths` archives + writes `reverted/manifest.jsonl` and a journal event; docs/lessons updated; regression test covers a pre-dirty out-of-scope file + staged deletion + index preservation. Factory 1070 passed, 9 skipped; ruff/audit clean. T7 release/pin pending.
