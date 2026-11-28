# 067 Green Integrity — Plan

1. **Readiness and oracle.**
   - Add `src/swarm/readiness.py`: load every spec under the contract’s
     `specs_dir`, require a `check`/`covered_by`/`not_applicable`/`live` entry for
     every AC, and a task brief that names an oracle (path, command or
     acceptance kind).
   - Expose `hq spec-check` (and run it in preflight/`hq run`); a bad spec is a
     red before the first model call.
   - In `drivers/acceptance.py`, make the per-task acceptance strict for product
     specs and record the oracle result in `run.json`/the reason code.
2. **Tool telemetry and no-delta.**
   - Add `tool_log.jsonl` to the run dir from the file tools (agent, tool, path,
     ok, bytes; never contents).
   - `run.json.rounds` records `read_calls`, `write_calls`, `landed`.
   - v2 already feeds a no-delta round back; backport the same one-pass senior
     “land this” round to v1 (or gate v1 behind a deprecation flag). A final
     answer with no write and no delta is `no_delta` with the tool log.
3. **Budget checkpoint/resume.**
   - Extend `budget.py` with a task-shape profile (`frontend`/`multi-file`) using
     the 060 data, and record it as `budget.profile`.
   - If a cap fires when gates are green and the review passed, set
     `resume_ready: true` and keep the delta; add `hq run --resume --verify-only`
     (or equivalent) that skips implementation and runs audit/acceptance.
   - Keep the per-task-cap delta isolation rule (059) for non-green deltas.
4. **Model-aware timeouts and probes.**
   - In `llms.py`/`model_config.py`, one timeout per role class: mechanical
     coder 300 s; reasoning implementer/escalation/auditor/senior/verifier 900 s
     (env-overridable, bounded by the wall).
   - `preflight --probe-tools`: a tiny tool call per tool role and one image
     check per vision role (offline skips); reject a VLM-only adapter for tool
     roles (0.8.2 already has the static guard).
   - Price rows required for every configured paid id; a missing row is a
     preflight error.
5. **Auditor oracle.**
   - Extend the auditor prompt/context with the acceptance oracle and the
     recorded e2e/visual/live result.
   - A PASS whose named oracle is missing/not executed becomes
     `review_unsupported` (typed reason, no green) instead of prose.
6. **Live/visual strictness.**
   - Make the queue’s per-task acceptance strict; design specs need a
     `[[visual]]` entry (062).
   - A `live.toml` spec must have a live report at release; add `hq accept
     --live`/a `make` gate that fails on a declared-but-unreported live check.
7. **Path and mass-deletion guards.**
   - `readiness` rejects a `specs_dir` that contains an archive/nested archive or
     a spec id that is not queue-owned.
   - In `flow.py`, a run that stages/deletes more than `SWARM_MASS_DELETE_LIMIT`
     files, or any tracked `specs/archive`/contract file, is a typed stop with
     the archived diff.
8. **Flake gate.**
   - Add `hq verify-flake --changed` (or a task-runner hook): run changed test
     files twice in fresh processes; a differing result is `flaky_test`.
   - E2E docs require scoped testids, deterministic clocks, and no source-module
     imports in the preview build; add the savedStore/quota cases as the
     regression examples.
9. **Manual taxonomy.**
   - Extend `record.py`/`report.py` with `Swarm-Manual-Reason`
     (`swarm-failed`, `cap`, `operator-exception`, `verification`) and a
     `manual_pending_verification` report class/rate.
10. **Release.**
    - Factory suite, ruff and `factory-audit`; release notes; pin the app and
      pilot 045 T3–T6 (or the next product spec). Keep v1 one release; remove it
      if the pilot meets v2 green-rate/cost parity.

## Tests

- `test_readiness.py`: missing AC oracle, missing acceptance file, archive
  `specs_dir`, task without an oracle.
- `test_tool_log.py`/flow: write telemetry, no-write rejection, v1 landing pass.
- `test_budget_resume.py`: cap after green gates, resume/audit without rework,
  non-green cap still isolated.
- `test_model_config.py`/preflight: role timeouts, tool/vision probe shapes,
  price-row errors.
- `test_acceptance.py`: oracle context, `review_unsupported`, strict per-task.
- `test_guards.py`: mass deletion, archive path, allowlist.
- `test_report.py`: manual reasons/rate.
- Repeat changed tests twice; run the factory suite/ruff/audit.

## Risks

- Strict readiness can block old specs; grandfather existing product specs with
  a one-time report and fix them in a separate task.
- A second test pass costs time; target changed files, not the whole suite.
- Tool telemetry must not store file contents or secrets.
- A resume after a cap must not skip the gate re-check at the final delta.
- The mass-deletion guard must allow an explicit operator archive operation.
