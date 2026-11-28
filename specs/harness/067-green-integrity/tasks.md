# 067 Green Integrity — Tasks

- [x] T1 (AC-1): **Readiness + per-AC oracle.** Add `swarm/readiness.py` and
  `hq spec-check`; a product spec must declare a check/`covered_by`/
  `not_applicable`/`live` entry for every AC, and every task brief must name its
  oracle. Run it in preflight/queue start. Make the per-task acceptance strict
  and record the oracle result. Unit tests for missing oracle/acceptance and an
  archive `specs_dir`.

- [x] T2 (AC-2): **Writes and no-delta.** Add `tool_log.jsonl` from the file
  tools (path/outcome/bytes only), per-round `read_calls`/`write_calls`/`landed`
  in `run.json`, and reject a final answer with no write and no delta. Backport
  the v2 no-delta feedback + one senior landing pass to v1 (or deprecate v1).
  Tests: a no-write round is escalated, a no-delta stop carries the tool log.

- [x] T3 (AC-3): **Budget resume.** Add the task-shape `frontend`/`multi-file`
  profile to `budget.py`; when a cap fires after green gates + review pass,
  record `resume_ready` and keep the delta. Add a verify-only resume that runs
  audit/acceptance without re-implementing. Non-green cap still isolates/discards
  the delta (059). Tests for both paths.

- [x] T4 (AC-4): **Model-aware timeouts/probes.** One timeout per role class
  (mechanical 300 s; reasoning 900 s, env-overridable, wall-bounded); record
  `phase_timeout` separately. Add `preflight --probe-tools` (small tool call per
  tool role, image check per vision role, offline skip); reject VLM-only adapters
  for tool roles; error on a missing price row. Tests for the timeout matrix,
  probes and price errors.

- [ ] T5 (AC-5): **Auditor oracle.** Feed the acceptance oracle (check/
  `covered_by`/e2e/visual/live) and its recorded result into the auditor context.
  A PASS whose oracle is missing/not executed is `review_unsupported`, never
  green. Tests in `tests/test_acceptance.py` with a green-gate/no-oracle task
  and a named-oracle pass.

- [ ] T6 (AC-6): **Live/visual release checks.** Make the queue’s per-task
  acceptance strict; design specs require a `[[visual]]` region (062). A
  `live.toml` spec must have a live report in the release gate; add
  `hq accept --live`/`make` wiring and fail a declared-but-unreported check.
  Tests for a missing visual entry and a missing live report.

- [ ] T7 (AC-7): **Path isolation + mass deletion.** Readiness rejects a
  `specs_dir` that is an archive or contains one; a run deleting more than
  `SWARM_MASS_DELETE_LIMIT` files (or any tracked archive/contract path) is a
  typed stop with an archived diff. Tests in `tests/test_guards.py` for both,
  and an explicit operator archive command bypass.

- [ ] T8 (AC-8): **Flake gate.** Add `hq verify-flake --changed` (two fresh-
  process runs of changed tests); a differing result is `flaky_test`. Document
  scoped testids, deterministic clocks and no source-module imports in e2e;
  convert the savedStore recall and quota e2e failures into regression cases.

- [ ] T9 (AC-9): **Manual taxonomy.** Add `Swarm-Manual-Reason`
  (`swarm-failed`, `cap`, `operator-exception`, `verification`) in
  `record.py`; group the rate and a `manual_pending_verification` class in
  `report.py`/`humanlog.py`. Tests for each reason and the report lines.

- [ ] T10 (AC-10): **Verification/release.** Run the factory suite, ruff,
  `factory-audit`; write the release note/ROADMAP update; pin the app and pilot
  045 T3–T6 (or the next product spec). Record v1 removal as the follow-up
  decision if v2 matches v1 green-rate/cost.
