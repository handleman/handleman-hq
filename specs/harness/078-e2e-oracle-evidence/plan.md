# 078 E2E Oracle Evidence — Plan

1. **Reproduce from the record.** Use the `047 T1` run: `run.json.e2e` is
   `exit=0,current=true`, but the auditor context lacks it and the verdict is
   `BLOCKED`. Capture the gate transcript and the e2e record in a test fixture.
2. **Add the evidence block.** In `src/swarm/flow.py`,
   `_v2_audit_context(task, changed, transcript)` appends an `E2E EVIDENCE`
   section from `_e2e_state()` and the latest `shell_log` execution: argv,
   exit, `current`, recorded-at/hash, and a tail capped like the gate tails.
   Keep the block empty when the suite was not required.
3. **Tighten the oracle check.** In `src/swarm/oracle.py`,
   `unsupported_reason` needs the e2e state (or a `current` flag) for a
   `covered_by` path that is a browser spec. A current `exit=0` satisfies it; a
   stale/missing/red record returns a typed reason. Unit-test paths keep the
   existing changed/transcript rule.
4. **Prompt wording.** In `src/swarm/prompts.py`, state that the recorded e2e
   execution is the oracle for a browser-spec `covered_by` and that the
   auditor must not demand a second run.
5. **Tests.** Add fixtures under `tests/` for current-green, stale, missing and
   unit-test cases; assert the context block and the typed reason. No
   Playwright process in the unit test.
6. **Release and prove.** Run pytest/ruff/audit, tag the fix, update the app
   pin, then `hq run --resume --verify-only` on `047 T1` with the existing
   delta. The auditor should now PASS on the recorded 40/40 e2e.

## Risks

- The tail must be bounded so a large Playwright failure cannot flood the
  auditor context.
- A stale e2e must still block; do not treat "a record exists" as current.
- The change must not alter the static gate evidence or the green definition.
