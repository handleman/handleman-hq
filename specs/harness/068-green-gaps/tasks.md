# 068 Green Gaps — Tasks

- [x] T1 (AC-1): Add `tests/test_cli_e2e.py` subprocess coverage for the public
  verbs and leading options (`hq run --spec … --help`, `preflight --help`,
  `accept --help`, `spec-check --spec`, `verify-flake --run`). A broken entry
  point must fail the factory suite.
- [x] T2 (AC-2): Make `hq accept --live` fail stale reports
  (`SWARM_ACCEPT_LIVE_MAX_AGE_DAYS`, default 7) and, when `Commit:` is present,
  reports whose source changed since. Add `Commit: <sha>` to the app's
  `harness/live_acceptance.py`.
- [x] T3 (AC-3): Print the operator-rescue rate in `hq report`
  (`manual/total`, percentage) with the reason-code groups and
  `manual_pending_verification`.
- [x] T4 (AC-4): Run the factory suite, ruff and `factory-audit`; after the 007
  pilot, bump/pin the app and confirm `make swarm-test`/`spec-check` stay green.
- [x] T5 (AC-5): Canonicalise brief-named e2e paths against the contract in
  `guards.delta_record`; cover the `e2e/x.spec.ts` -> `frontend/e2e/x.spec.ts`
  existing/created cases in `tests/test_guards.py`. This closes the 007 T9
  `delta_incomplete` false red.
