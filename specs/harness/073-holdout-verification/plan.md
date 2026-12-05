# 073 Holdout Verification — Plan

1. `swarm/holdout.py`: `tomllib` loader, schema validation, and runners for
   command/HTTP/browser. Reuse `drivers.e2e`/acceptance kinds where possible;
   never run a scenario the implementer can edit.
2. Wire in `SwarmFlow._run_crew_v2` after gates and before the auditor; add
   `holdout_failed` to the reason codes and the fix-task queue.
3. `crew.build_critic_crew`: FullFileRead/Search/Shell (read-only, no gates),
   fresh context renderer with brief/ACs/delta/gates/holdout results only.
4. Verdict merge: gates green + holdouts pass + critic pass. A critic PASS with
   no holdout run is `review_unsupported`.
5. Tests: fixture specs under `tests/fixtures/holdout/`, `--selftest`, and a
   stub crew proving the author transcript is absent.

## Risks

- Holdouts cost time and can flake; keep them small, hermetic and opt-in per
  spec.
- A holdout can leak the brief; author it after the spec, not from the diff.
- Browser holdouts need the same deterministic testids/clock rules as 071.
