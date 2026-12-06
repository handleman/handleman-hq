# 068 Green Gaps — Spec

Status: approved (2026-11-29).

## What / Why

067 closed the big green-integrity gaps, but three cheap ones remain and each
has already produced a false signal:

1. **The public CLI is not covered.** `hq run --spec …` was broken in 0.8.2
   while 999 unit tests passed: argparse's `REMAINDER` dropped leading options.
   The suite tests modules, not the entry point an operator types.
2. **A live report never expires.** `hq accept --live` checks that a PASS
   report exists, not that it is current. The app's 008/035 reports predate 045
   and 043 has no report at all; a stale file would satisfy the gate.
3. **The rescue rate is not the headline.** Manual records now carry reason
   codes, but `hq report` does not state the one number that judges 067:
   manual completions / total.

This is a small follow-up, not another program.

## Scope

- Subprocess tests for the public `hq` verbs (`run`, `preflight`, `accept`,
  `spec-check`, `verify-flake`) proving leading options and `--help` work.
- `hq accept --live` freshness: `SWARM_ACCEPT_LIVE_MAX_AGE_DAYS` (default 7)
  fails an old report; when `acceptance-live.md` records `Commit:`, the commit
  must be an ancestor of HEAD and no contract-scope source may differ since.
- The app live lane writes `Commit: <sha>` into its report.
- `hq report` prints `operator-rescue: manual/total (pct)` plus the existing
  reason-code groups and `manual_pending_verification`.

## Non-goals

- A first-class resume artifact (`--verify-only` keeps its current worktree
  contract until the 007 pilot data shows the need).
- `hq archive` replacing `SWARM_ALLOW_MASS_DELETE=1`.
- A static model-capability matrix or cheaper flake-gate e2e runs.
- Ledger-vs-checkbox UX.

## Acceptance Criteria

- [x] AC-1: **CLI contract.** A subprocess test runs `hq <verb> …` against a
  temporary target and proves that leading options are forwarded and `--help`
  works; a regression like `hq run --spec` fails the factory suite.
- [x] AC-2: **Live freshness.** `hq accept --live` fails a report older than
  `SWARM_ACCEPT_LIVE_MAX_AGE_DAYS` (default 7). A report with a `Commit:` line
  fails when the commit is not an ancestor of HEAD or contract-scope source
  changed after it. The app's live report records the commit it tested.
- [x] AC-3: **Rescue metric.** `hq report` prints the operator-rescue rate
  (`manual/total`, percentage) and the reason-code groups, including
  `manual_pending_verification`.
- [x] AC-4: **Verification.** Factory pytest/ruff/audit are green; the app's
  `make swarm-test`/`hq spec-check --strict` stay green after the pin.
- [x] AC-5: **Path-aware delta guard.** A brief naming `e2e/x.spec.ts` resolves
  against the contract's `e2e_root` (e.g. `frontend/e2e/x.spec.ts`); it is not a
  false missing deliverable, and a created file at the resolved path satisfies
  the brief. Tests cover the existing and newly-created cases.

**Landed:** released v0.9.1; all tasks checked. AC boxes closed 2026-12-06.
