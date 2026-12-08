# 082 Retry Discipline — Spec

## What / Why

On 2026-12-08 one app task (053) cost **$30.65 across eight attempts**
while the change was ~100 lines; two misfired runs added **$8.04**. The
feature itself is $2-5. The waste had four causes:

1. a task could take three rejected rounds per attempt, then resume and repeat;
2. a one-line config task burned **$6.57 in one round** before the task cap;
3. the brief parser dropped any instruction block after a blank line, so the
   exact test bodies never reached the crew and it deleted tests (guard →
   revert → retry);
4. the full e2e suite ran for a test-only delta, so an unrelated flaky spec
   failed the round.

## Scope

- **Retry policy**: at most **two rejected rounds per attempt** by default.
  A third round needs `--retry` (env `SWARM_RETRY=1`); the run stops with
  `run.json.retry_stop` and keeps the delta.
- **Retry budget**: before a retry, if the rejected-round spend already exceeds
  **60% of the task cap**, stop with `retry_stop=retry_budget`.
- **Brief completeness**: blank lines no longer end an indented continuation
  block; a per-task `<task>-notes.md` is appended to the brief (bounded).
- **Affected e2e**: when the delta touches only e2e specs, run only those
  specs; any product change still runs the full suite.
- `--retry` CLI flag.

## Non-goals

- Model routing changes; server-port hygiene (follow-up).
- Changing the per-task/daily caps.

## Acceptance Criteria

- [x] AC-1: Two rejected rounds stop the run by default; `--retry` allows a
  third; the delta is kept and `retry_stop` records why.
- [x] AC-2: A retry whose rejected spend exceeds 60% of the task cap stops
  with `retry_stop=retry_budget`.
- [x] AC-3: An indented paragraph or fenced block after a blank line stays in
  the brief; `<task>-notes.md` is appended to it.
- [x] AC-4: A test-only delta selects its specs; a mixed product delta runs
  the full suite.
- [x] AC-5: Full suite, ruff and factory audit are green; released and pinned.
