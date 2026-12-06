# 079 Conversation Compaction — Plan

1. **Mask first (deterministic).** Add `context_compact.py` with a pure
   `mask(history, keep_last, budget)` that preserves the stable prefix, the
   current failing evidence and the last N observations; older observations
   become one-line digests with a path to the full output under
   `<run>/context/`. Apply in blocks (`SWARM_COMPACT_POLLING`) to keep the
   prefix cacheable.
2. **Trigger.** Before each v2 tool round, estimate the prompt size from the
   same token accounting as `usage`; trigger at `SWARM_COMPACT_AT_TOKENS` /
   `SWARM_COMPACT_AT_CHARS`. Prefer a phase boundary.
3. **Handoff.** If the masked history is still over budget, stop the loop and
   build a fresh implementer context from the stable prefix + `WORK STATE` +
   recent observations; write `<run>/context/handoff-N.md`. The critic receives
   the same state and evidence, never the author transcript.
4. **Optional summary.** `SWARM_COMPACT_SUMMARY=1` sends only the masked middle
   to a cheap/local model with a fixed structured prompt (goal, confirmed facts,
   files changed, checks/results, unresolved, next). Record it; never default.
5. **Telemetry.** `run.json.compaction_v2` and `run.json.rounds`; a `--explain`
   path for an operator to inspect what was kept/masked.
6. **Tests.** A fake long trajectory: mask keeps last N and evidence; handoff
   has the state and path; off is unchanged; deterministic; no transcript leak;
   cache-block behavior; empty/missing context.
7. **Pilot.** Run `off` and `mask` on one app task (the next 047/048 task),
   compare prompt tokens, cost, green and wall time; then decide on `handoff`.

## Risks

- Masking the wrong observation loses the failing assertion; gate/holdout and
  the current failure are explicitly protected.
- Handoff can drop an unstated assumption; the work state must name decisions,
  not just files.
- LLM summaries can elongate trajectories (JetBrains); keep the summary opt-in
  and measure.
- Masking changes the prompt prefix; polling blocks protect provider caches.
