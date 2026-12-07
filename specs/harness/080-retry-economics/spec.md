# 080 Retry Economics — Spec

## What / Why

A retry must not cost more than the feature. On 2026-12-07 a one-file config
task (052) was retried for an authoring mistake (`delta_incomplete`) and a
sentinel task (050) paid three resumes because the implementer deleted a test
twice: the auditor only discovers a weakened spec at the end of a paid round,
and a single round could consume the whole per-task budget ($6.57 against $6).

Three deterministic facts were missing:

1. the weakening guard ran at finalize, after the auditor had been paid;
2. a brief could name a path under the run directory, which the delta guard
   then demanded be created (`delta_incomplete`) — an authoring bug paid for
   by a full run;
3. nothing recorded what the retries cost, so the operator could not tell
   feature spend from retry spend.

## Scope

- Run the e2e weakening guard **inside** the round, immediately after the gates
  and before the auditor. A weakened delta is rejected with the guard's exact
  message and **no auditor call**; two weakened rounds stop the run
  (`retry_stop=e2e_weakened_repeat`).
- `SWARM_MAX_COST_PER_ROUND` (default off): a round that exceeds it raises the
  existing budget stop with a note that the delta is kept for a resume.
- `run.json.retry_cost`, `retry_rounds`, `retry_stop`: the cost and count of
  rejected rounds, and why a repeat stopped.
- Readiness rejects (`task_names_run_artifact`) a task brief that names a path
  under the target's `runs_dir`.

## Non-goals

- Changing the models, the per-task cap or the daily budget.
- Selecting affected e2e specs per delta (a separate optimisation).

## Acceptance Criteria

- [x] AC-1: A round over `SWARM_MAX_COST_PER_ROUND` stops as a budget stop and
  keeps the delta for a resume.
- [x] AC-2: A weakened e2e delta is rejected before the auditor, and a second
  weakened round stops the run with `e2e_weakened_repeat`.
- [x] AC-3: `run.json` records `retry_cost`, `retry_rounds` and `retry_stop`.
- [x] AC-4: Readiness rejects a brief that names a run-directory artifact.
- [x] AC-5: Unit tests, full suite, ruff and factory audit are green.
