# 078 E2E Oracle Evidence — Spec

Status: proposed (2026-12-06); found by 047 T1.

## What / Why

The v2 flow runs the browser suite after the static gates and records the
execution in `run.json.e2e` and `shell_log.jsonl`. The auditor only receives
`_v2_audit_context`, which contains the **static** gate transcript plus the
scenario context. When a task declares a Playwright spec as its `covered_by`
oracle, the auditor sees no e2e execution and blocks a green delta.

047 T1 is the recorded case: the full suite passed **40/40** at the current
delta (`run.json.e2e.exit = 0`, `current = true`), yet the auditor returned
`VERDICT: BLOCKED` because the gate transcript listed only `pytest`, `ruff`,
`mypy`, `svelte-check`, `lint`, `vitest` and `npm ci --dry-run`, and noted that
`vitest` does not execute `@playwright/test` specs. The code passed; the
evidence channel was incomplete.

## Scope

- `_v2_audit_context` appends an **E2E EVIDENCE** block whenever the browser
  suite was required and recorded: argv, exit code, `current` flag, the delta
  hash/recorded-at, and a bounded tail (last failure output when red).
- `oracle.unsupported_reason` accepts a current `e2e.exit == 0` record as the
  execution evidence for a `covered_by` Playwright spec; a stale, missing or
  red e2e record still blocks with a typed reason.
- The auditor prompt states that the recorded e2e execution is the oracle
  evidence for a browser-spec `covered_by`; it does not need to re-run it.
- Tests use recorded `run.json`/`shell_log` fixtures; no live Playwright call
  is needed for the unit test.

## Non-goals

- Changing e2e execution, triage or self-heal.
- Letting a stale or red e2e record pass.
- Weakening the auditor or replacing the recorded gate evidence.
- Re-implementing 078 in the app repo; this is a factory fix released as a tag.

## Acceptance Criteria

- [x] AC-1: The auditor context includes a current e2e execution (argv, exit,
  `current`, bounded tail) when the task required the browser suite.
- [x] AC-2: A `covered_by` Playwright oracle with `e2e.exit == 0` and
  `current == true` can receive a PASS; a stale or missing e2e record still
  blocks with a typed reason (`e2e_stale`/`e2e_missing`).
- [x] AC-3: A unit-test `covered_by` oracle still uses the changed-file or gate
  transcript evidence and is not falsely blocked.
- [x] AC-4: Tests cover current-green, stale, missing and unit-test cases
  without running a browser.
- [x] AC-5: Verification/release: factory suite, ruff, audit; a tag; the app
  pin; then re-run `047 T1 --verify-only` and confirm the e2e evidence reaches
  the auditor.
