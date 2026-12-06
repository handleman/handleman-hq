# 072 Measured Model Routing — Spec

Status: approved (2026-12-06); grill complete.

Approved 2026-12-06. Grill: default `observe`; flip to `auto` only after samples; sequential 072 → 073 → 074/075 → 076 with a pilot after each.

## What / Why

The model profile is static per role. 046 showed the cost: the first-round
implementer produced no recorded usage, Kimi K3 escalation did the work, and
the task hit the $3 cap at $5.65/$6.77. Competitors with tiered routing report
a large lift: Aider→OpenHands at 61% solve / $0.72 per ticket versus 38–44% for a
single agent; agentic-software-factory ranks agents from local history; GiTF
uses model tiers and circuit breakers.

The harness already has the data to route honestly: `done.json`, `run.json`
`usage.by_role`, green status, cost, wall time. It should choose the
**cheapest model with a measured green rate** for each task profile, not a
static global role.

## Scope

- New `swarm/routing.py`: build a profile × model table from run history
  (`green rate`, `cost per green`, `p50 seconds`, `samples`).
- Profiles reuse `budget.task_profile` (`coding`, `frontend`, `multi-file`,
  `e2e`, `visual`).
- `SWARM_ROUTING=off|observe|auto` (default `observe`).
  - `observe`: choose the configured model, record what it would have chosen.
  - `auto`: choose the implementer model; escalation stays the explicit
    `SWARM_ESCALATION_MODEL`.
- Minimum samples, epsilon exploration, deterministic tie-break, and a guard
  against unpriced/unsupported models.
- `run.json.routing` records chosen model, reason, sample sizes and the table
  version.
- `hq route --explain [--json]` prints the table and the next choice.

## Non-goals

- Choosing reviewer/auditor models by price; judgement roles keep their
  explicit model (and a different family from the implementer).
- Benchmark-derived routing; only this target's run history counts.
- Removing the configured fallback chain.

## Acceptance Criteria

- [x] AC-1: `routing.py` computes a deterministic table from `run.json`/the
  done ledger: per profile/model green rate, cost per green, p50 seconds and
  sample count.
- [x] AC-2: In `auto`, a task selects the cheapest model above the green-rate
  threshold; below the sample minimum it uses the configured model and records
  `cold_start`. No unpriced or unknown-prefix model is ever selected.
- [x] AC-3: `hq route --explain` shows the table and why the next task would
  choose its model; `run.json.routing` is written for every task.
- [x] AC-4: Tests cover a cheap model with a better cost/green, a zero-green
  model never selected, cold start, epsilon exploration and a missing price row.
- [x] AC-5: Verification/release: factory suite, ruff, audit, app pin.
