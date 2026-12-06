# 075 Fail-Closed Operations — Spec

Status: approved (2026-12-06); grill complete.

Approved 2026-12-06. Grill: fail-closed defaults — daily budget on (conservative $25/day), sandbox-required on, risk-class 3/protected paths require approval; all operator-overridable.

## What / Why

The queue merges green work by itself, runs shell tools on the host, and caps
spend per run/task. Competitors are stricter for unattended operation:

- GiTF: factory-wide **daily spend ceiling**, sandbox-required mode, killable
  subprocesses, non-destructive rollback.
- Strands Factory: agent runtime and sandbox are split; no sandbox → refuse.
- Orbi/uzi/Strands: human merge, never protected branches.

The harness should be safe to leave running overnight, not only correct when
everything goes well.

## Scope

- `SWARM_DAILY_BUDGET_USD` (default 0 = off): a persisted rolling-24h ledger;
  the queue stops before the next model call with `daily_budget`, never after.
- `SWARM_SANDBOX_REQUIRED=1`: shell tools run under `bwrap`/`sandbox-exec`/
  Docker, or refuse; preflight/`hq doctor` fail closed.
- Risk-based merge policy: risk class 3/protected paths require approval; the
  queue never pushes a protected branch directly. Reuse `--require-approval`
  but trigger it automatically for the policy.
- Non-destructive failure: no `reset --hard` on a tree with operator work;
  rollback uses `git revert`/worktrees and archives the diff.
- Kill discipline: every subprocess has a wall cap, children are reaped, and a
  killed run leaves no orphan pytest/uvicorn/vite.

## Non-goals

- A remote sandbox service; local bwrap/sandbox-exec/Docker only.
- Changing the merge queue for low-risk tasks that are already green.
- A secrets manager; credentials stay in `.env`/the provider.

## Acceptance Criteria

- [x] AC-1: Daily budget persists across runs, is checked before model calls,
  and a breach stops the queue with `daily_budget` and no further spend.
- [ ] AC-2: In sandbox-required mode an unsandboxed shell call is refused; the
  preflight/doctor reports the sandbox backend and fails closed.
- [ ] AC-3: A risk-class 3 task/protected path stops at approval and cannot be
  pushed/merged by the queue; the approval is auditable.
- [ ] AC-4: Failure cleanup never discards staged/operator work; a rollback test
  proves `git revert` and the archive.
- [ ] AC-5: Kill discipline: a timeout kills the child tree; tests leave no
  orphan processes.
- [ ] AC-6: Verification/release.
