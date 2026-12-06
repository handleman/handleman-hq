# 069 Full Task Briefs — Spec

Status: approved (2026-12-05).

## What / Why

`parse_tasks_md` takes only the first line of a task. The 046 pilot exposed the
cost: a multi-line brief's file list, oracle and e2e path were invisible to the
prompt, the delta guard, the task allowlist and the task-shape budget profile.
The profile classified frontend/backend tasks as plain `coding`, the cap fired
after green work, and the coder had to infer the rest from the spec.

The fix must not reopen the done ledger: `task_hash` is recorded in every
history commit and includes the brief. Existing hashes are based on the first
line, so the full brief must be split into a stable `headline` (for the hash)
and the full `brief` (for consumers).

## Acceptance Criteria

- [x] AC-1: **Full brief.** `parse_tasks_md` captures the headline and every
  indented continuation line, stopping at the next task or a non-indented line.
  One-line tasks are unchanged.
- [x] AC-2: **Hash compatibility.** `done.task_hash` hashes the headline, so a
  task recorded before this change keeps its exact hash and stays green; a new
  multi-line task hashes only its headline too.
- [x] AC-3: **Consumers.** Prompts, `brief_paths`, the task allowlist, the delta
  guard and `budget.task_profile` receive the full brief. A 046-style multi-line
  task is classified `frontend`/`multi-file` and its e2e path is visible.
- [x] AC-4: **Verification/release.** Factory pytest/ruff/audit, the app's
  `make swarm-test`/`spec-check` after the pin; no done task reopens.

## Non-goals

- Changing the task format or the done-ledger schema.
- Re-hashing existing records or migrating history.
- Reworking the spec parser beyond tasks.md.

**Landed:** released v0.9.2; all tasks checked. AC boxes closed 2026-12-06.
