# 073 Holdout Verification — Spec

Status: approved (2026-12-06); grill complete.

Approved 2026-12-06. Grill: fail-closed for all kinds (command, HTTP, browser); a declared missing/stale/failing holdout blocks green.

## What / Why

Green can still mean “the visible checks pass”. The 041/042 episode passed
tokens and interaction e2e while the real surface was broken; 046’s visual
baselines are implementation screenshots, not holdouts. Competitors use
behavioral holdouts and fresh-context critics: GiTF gates on holdout scenarios
not shown to the implementer, Strands runs a critic with a fresh context and
the same tools, and spec-first has a fresh reviewer attack the spec.

The harness should prove behavior the implementer never saw, not only the
brief’s own test.

## Scope

- `<spec>/holdout.toml`: small scenarios the implementer does not see.
  Supported kinds: `command` (argv, timeout, expect exit/stdout), `http`
  (method, path, expect status/body), `browser` (reuse e2e helpers or an
  `acceptance.toml` check).
- Run holdouts after green gates (v2) and in strict acceptance; a failure is
  `holdout_failed` and queues a fix task.
- Fresh critic crew: brief + ACs + delta + gate/holdout evidence only; no
  author reasoning/transcript. Read-only tools plus shell for reproduction.
- `run.json.holdout` records scenarios/results; `review_unsupported` if a PASS
  has no executed holdout where one is declared.
- `SWARM_HOLDOUT=0` disables; `--selftest` proves a holdout can fail.

## Non-goals

- Replacing the existing gates or visual/live checks.
- A general fuzzing framework; holdouts are hand-authored, small and
  deterministic.

## Acceptance Criteria

- [x] AC-1: A holdout schema/runner covers command, HTTP and browser scenarios
  with timeouts and deterministic assertions.
- [x] AC-2: A holdout failure blocks green (`holdout_failed`), names the
  scenario and queues a fix task; the implementer cannot waive it.
- [x] AC-3: The fresh critic receives no author transcript and can reproduce a
  claim; an unexecuted declared holdout makes a PASS `review_unsupported`.
- [x] AC-4: Tests cover pass/fail/selftest, a missing holdout, and the fresh
  context; `--selftest` can make every holdout fail.
- [x] AC-5: Verification/release and a pilot on a current product spec.
