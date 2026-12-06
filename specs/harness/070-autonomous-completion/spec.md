# 070 Autonomous Completion — Spec

Status: approved (2026-12-05).

## What / Why

The rescue rate is 46/131. The recent hard cases are not model incapability:

- **046 T1/T2:** all gates green, delta complete, then the $3 cap fired before
  the auditor; a human recorded both.
- **046 T3:** the implementer hit its 900 s phase cap with 0 tokens and no
  delta; a human implemented the backend.
- **007 T9:** a transient pytest timeout was the only red gate.

The harness should finish the work it already produced and retry the transient
stops, instead of handing them to an operator.

## Scope

- A cap after green gates + an in-scope delta triggers an **automatic
  verify-only pass** in the same queue invocation (gates + auditor + commit).
- A gate exit `124` is retried **once** before it counts as red.
- An implementer phase timeout is retried **once on the escalation tier** when
  the task wall has room.
- `hq report` separates **hard rescue** (`swarm-failed`/`cap`/
  `operator-exception`/unspecified) from **verification**, and readiness warns
  on an oversized task (>3 files or >2 ACs).

## Non-goals

- Raising the default caps or changing model prices.
- Re-hashing or rewriting historical manual records.
- Automatic task splitting.

## Acceptance Criteria

- [x] AC-1: **Auto finish.** A per-task cap with green gates and a non-empty
  in-scope delta keeps the delta, runs `verify_only` automatically, and commits
  if the audit passes; a failed verify stops without discarding useful work.
- [x] AC-2: **Gate timeout retry.** A gate command timing out (`124`) is rerun
  once; only a repeated timeout is red. The retry is recorded in run.json.
- [x] AC-3: **Phase escalation.** An implementer phase timeout consumes the
  next v2 round on the escalation model; a second timeout (or no wall budget)
  stops with `phase_timeout`.
- [x] AC-4: **Metric/readiness.** `hq report` prints hard rescue and
  verification separately; readiness warns on an oversized task.
- [x] AC-5: **Verification/release.** Factory pytest/ruff/audit; app pin and
  `make swarm-test`/`spec-check`; a cap-after-green regression test.

**Landed:** released v0.9.3; all tasks checked. AC boxes closed 2026-12-06.
