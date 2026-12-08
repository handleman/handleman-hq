# 081 Queue Safety — Spec

## What / Why

On 2026-12-08 `hq run --resume` twice ran the user-only live-check task
(047 T5) instead of the explicitly requested spec/task: `--resume` overwrote
`--spec/--task` with the queue pointer, and the queue treats a manual live
check as implementable. It spent the task cap ($7.34) on a change that had to
be discarded.

## Scope

- `hq run --resume` honours an explicit `--spec` and `--task`; the queue
  pointer is used only when they are absent.
- A task whose brief contains the marker `manual-only` is never picked by the
  queue (resume/next); an explicit `--spec/--task` still runs it.

## Non-goals

- Changing the live/acceptance gate.
- Deciding which tasks are manual: the spec author marks them.

## Acceptance Criteria

- [x] AC-1: `--resume --spec X --task Y` resumes X/Y, not the queue pointer.
- [x] AC-2: A `manual-only` task is excluded from the queue's open set.
- [x] AC-3: Unit tests and the full factory suite stay green.
