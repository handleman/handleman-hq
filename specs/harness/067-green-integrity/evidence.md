# Evidence — Green Integrity

Sampled from the comfort-walking-router `harness/runs/*/run.json` and the
factory run traces on 2026-11-28. Costs are the harness estimate; durations are
recorded run times.

## Corpus (2026-11-28)

- 242 runs with a record: **95 green**, **125 needs_human**, 10
  `budget_exhausted`, 10 `crew_error`, 1 `preflight_failed`, 1 `interrupted`.
- **58 runs** stopped on the delta guard (`no_delta` 31, `delta_incomplete` 27);
  **29** had a blocked verifier.
- Plan mean 2.33 steps; coder family $7.08 / 1052 calls; senior $5.36 / 81 runs;
  verifier $0.57 / 94; QA $0.37 / 282.

## 045 Local Saved Routes pilot

| Task | Result | Evidence |
| --- | --- | --- |
| T1 local module | **green**, but only `savedStore.ts` changed | $0.50, 370k tokens, 631 s; no UI wiring/tests; gates only |
| T7 wiring | implementation complete, **budget_exhausted** | $3.21 > $3, 1.77M tokens, 1999 s; `review_verdict=pass`, gates empty; 4 files changed; e2e/audit not run |
| T2 v1 retry | **no_delta** | 21 calls, 105k tokens, 319.8 s, no changed files |
| T2 v2 | implementation + quota/TTL tests, **budget_exhausted** | $5.45 > $3, 2.53M tokens, 564 s, 122 calls, 3 implementer rounds/2 escalations; all gates 0; 5 files |
| T2 verification | operator green | 154 Vitest, 216 pytest, 24 e2e, ruff/mypy/check/lint after fixing two test fixtures |

T2/T7 show the same shape: the model did the work, then the cap fired before the
audit/acceptance. The capability was present; the budget and the “green =
evidence” step were not.

## 043 Live parity pilot

- T2 builder CSS on v2: cheap round 60 calls/868k tokens, empty delta; the
  escalation round hit CrewAI serialization; Gemini 4 Argon and Claude Haiku 5.5
  were rejected by the Go gateway’s tool schema.
- T2 on v1: **green** in 811 s, $0.61, one file.
- T3/T7/T8: multiple swarm attempts ended in test mismatches/timeouts; the
  corridor join became a small operator fix. The live route then answered
  **200 in ~2.8–10 s** (previously the Render gateway returned 502).

## 044 Local autocomplete

- T1 v1: **wall_budget** at `senior:verify1` (300 s); 224k tokens, 1021 s.
- The context module was completed manually; the live endpoint then returned
  `BY / Minsk / 27.373,53.792,27.790,53.971` in 0.46 s and a scoped `Lenina`
  query returned a Minsk street.
- T2–T5 were operator-completed and recorded manually.

## UI/live gaps

- 041/042 passed tokens/regions and the interaction e2e while the **Build route
  CTA was unstyled** and the live route 502’d. The 90 % visual regions and the
  live route check exposed it; the spinner was also hidden under the top card
  until the overlay was moved to the root and raised to z-index 2000.
- The app’s `specs/harness/` archive was staged for **148 deletions** during a
  run (T7), because the same path is the factory’s queue input. 063 relocated the
  history; the run-level mass-deletion guard is still missing.

## Test quality

- `savedStore` recall test flaked because recall now refreshes
  `last_accessed_at`; the test compared whole objects.
- The quota e2e initially failed on duplicate selectors (desktop + start modal)
  and a source-module import in the preview build; it needed a scoped testid and
  a real UI path.
- These were caught only by running the new tests, not by the first green gates.

## Manual records

The `--fail-on-manual` audit lists 041 (7), 040 T25, 042 T4, 043 T3–T8, 044
T1–T5 and 045 T1/T2/T7. 041 is the agreed exception; the rest are
`swarm-failed` or `cap`. A manual record is honest, but the rate is a harness
signal.

## What this evidence supports

1. The AC oracle must be part of the green decision (T1).
2. `no_delta` must escalate in v1 too, or v1 must go (T2 v1, 043 T2).
3. A cap after green gates must be resumable/auditable (T2/T7).
4. Timeouts must follow the model; a 300 s cap on a reasoning model is a false
   wall (044 T1).
5. Tool/vision capability belongs in preflight (Gemini/Claude/DeepSeek).
6. Visual and live evidence are first-class (041/042).
7. Path isolation and test isolation are guards, not documentation (148
   deletions, flaky quota/savedStore tests).

## v0.9.0 verification (2026-11-28)

- Factory suite: **1033 passed, 9 skipped** (~23 s); `ruff check .` clean;
  `make factory-audit` OK.
- New tests: readiness (missing AC/task oracle, archives, covered_by paths),
  tool log/counters, v1 landing switch, budget profiles/resume predicate,
  verify-only auditor path, role timeouts/probes/price errors, oracle
  render/unsupported, live report gate, strict visual failure, mass deletion,
  flake pairs, manual reason codes and report groups, CLI forwarding.
- Release: **v0.9.0** tagged; release note `docs/releases/0.9.0.md`.
- App pilot (comfort-walking-router, 45 product specs): `hq spec-check
  --strict` → **0 errors, 0 warnings**; `make swarm-test` (pin + preflight) →
  green; app `pytest` 217 passed after the pin.
- Follow-up: keep v1 for one release; remove it after a v2-vs-v1 green/cost
  pilot. Regenerate the app's 008/035 live reports before `hq accept --live`
  becomes its release gate.
