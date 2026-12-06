# 067 Green Integrity — Spec

Status: approved (2026-11-28) — the 043/044/045 pilot retrospective.

## What / Why

The harness is good at **recording** failure and still too permissive about
**declaring success**. Recent runs across the comfort-walking-router target:

| Symptom | Evidence |
| --- | --- |
| Green without the AC's oracle | 045 T1 went green with only a local-store module: no UI wiring, no tests. |
| `no_delta` is still terminal in v1 | 045 T2 v1 spent 21 calls and wrote nothing; 043 T2’s cheap round spent 60 calls and wrote nothing. v2’s feedback/escalation recovered 042 T2. |
| Caps fire after the work is done | 045 T7: implementation complete, $3.21 > $3; 045 T2 v2: $5.45, gates green, cap hit before the audit. |
| Crew timeouts are not model-aware | 045 T2 v1 `coder:step2` hit 300 s with no delta; 044 T1 senior verify hit 300 s; 900 s fixed the retry. |
| Capability is found at call time | Gemini/Claude reject CrewAI strict tools; DeepSeek V4 Pro is text-only; GLM/Kimi are multimodal and tool-capable. |
| UI green while the surface is broken | 041/042 passed while the Build route CTA was unstyled; the 90 % visual gate + live route check caught it. |
| Fixtures-only green hides live failure | The live `/route` returned 502 while the fixture e2e was green. |
| One path, two meanings | `specs/harness/` was an archive in the app and the queue in the factory; a run staged 148 deletions there (063 fixed the path). |
| Tests can be green and flaky | `savedStore` recall test flaked on `last_accessed_at`; quota e2e failed on duplicate selectors/source import. |
| Manual records hide the rate | 041 exception plus operator completions for 042 T4, 043 T3–T8, 044 T1–T5, 045 T1/T2/T7. |

The goal is not more roles. It is to make **green** mean *the task's own oracle
ran, the deployed surface matches, and a budget stop after green work is
resumable*.

## Evidence

See [`evidence.md`](evidence.md). The short version

- 242-run corpus: 95 green / 125 `needs_human`; 58 delta-guard stops; 29 blocked
  verifiers.
- 045 T1: green with no wiring/tests; T7 $3.21; T2 v2 $5.45 with gates green.
- 043 T2: v2 cheap 60 calls no delta; Gemini/Claude schema rejection; v1 green
  in $0.61.
- 044 T1: v1 senior verify 300 s timeout; the context module was completed
  manually.
- 041/042: green with unstyled UI/live 502; the 90 % visual gate and live route
  then caught it.

## Design

### 1. Task readiness and an AC oracle (AC-1)

A product spec must declare, per AC, a check, `covered_by`, `not_applicable` or
`live` entry. A task brief must name the oracle path/command it is expected to
exercise. A new `hq spec-check` (or `swarm.readiness`) validates this before the
queue sees a task; `make swarm-up`/preflight refuse an invalid spec. The
per-task acceptance runs in **strict** mode after green and a missing oracle is
a red, not a warning.

### 2. Write telemetry and no-delta escalation (AC-2)

- Record every file-tool call (agent, tool, path, ok, chars) in
  `<run>/tool_log.jsonl`; `run.json.rounds` records `read_calls`, `write_calls`,
  `landed`.
- A final implementer answer with zero writes and an empty delta is a rejected
  round. v2 already feeds this back and escalates; **v1 must do the same** (one
  senior landing pass with the guard feedback) or v1 is removed from the queue
  in 0.9.
- A `no_delta` stop keeps the reason and the tool log, so the next operator can
  see why the write failed (no-match Edit, tool schema, iteration cap).

### 3. Budget checkpoint and resume (AC-3)

- Add a **task-shape profile** (e.g. `frontend`/`multi-file` when the brief names
  >2 files or >2 ACs) with the same evidence-based headroom as 060’s e2e/visual
  tails; keep the coding cap otherwise.
- If a cap fires when gates are green and the review passed, record
  `budget_exhausted` with `resume_ready: true` and a `resume` path that skips the
  implementation and runs the audit/acceptance on the surviving delta. Never
  discard a complete green delta just because the audit was the next call.
- Keep the 060 “no partial delta leaks into the next task” rule.

### 4. Model-aware timeouts and capability probes (AC-4)

- One timeout rule per role/model class: mechanical coder 300 s; reasoning
  implementer/escalation/auditor/senior/verifier 900 s (configurable, bounded by
  the wall). `run.json.phases` records `phase_timeout` distinctly.
- Preflight `--probe-tools` makes one small **tool call** per tool role and one
  image check per vision role (skipped offline); a VLM-only adapter is rejected
  for implementer/auditor/escalation (0.8.2 static guard already does this).
- Every configured id must have a price row; a paid role without one is a
  preflight error, not an “unknown cost” at run time.

### 5. Auditor sees the oracle (AC-5)

The auditor context includes the task brief, referenced ACs, **acceptance
oracle** (check/covered_by/e2e/visual/live) and the recorded gate/e2e evidence.
A PASS with a missing or non-executed named oracle is `review_unsupported`, not
green. This is the 062 principle extended from design to every task.

### 6. Live and visual are release checks (AC-6)

- A spec with a `design.toml` must have a `[[visual]]` region; `--strict`
  already enforces it (062). The queue’s per-task acceptance must use strict.
- A spec with real-provider/deployment ACs must declare `live.toml`; the release
  gate (`make swarm-accept` or `hq accept --live`) records the live verdict and
  fails when a declared live check has no report. Hermetic fixtures are not a
  substitute.

### 7. Path isolation and mass-deletion guard (AC-7)

- The queue’s `specs_dir` may contain only queue specs; archives live elsewhere
  and are not resolvable as a spec dir. A readiness check rejects a `specs_dir`
  that is an archive or contains a nested archive.
- A run may not stage/delete files outside the task allowlist; a mass deletion
  (>N files, or any tracked spec/archive path) is a typed stop and an archived
  diff. 063 fixed the app path; this enforces it.

### 8. Test isolation and flake gate (AC-8)

- New or changed test files run **in isolation and twice** (fresh process) before
  a task can be green; a differing result is `flaky_test`, not green.
- E2E tests use scoped test ids, no source imports in the preview bundle, and a
  deterministic clock for TTL/quota. The failure text names the selector/clock.
- The factory suite itself is hermetic (066) and stays so.

### 9. Manual-record taxonomy and rate (AC-9)

`Swarm-Manual` carries a reason code: `swarm-failed`, `cap`, `operator-exception`
(the 041 case), `verification`. `hq report` shows the rate and a
`manual_pending_verification` class; a manual task is a candidate for a
verification run, not a silent done. The 041 exception is explicit.

### 10. Rollout and verification (AC-10)

Ship as a minor release, with a pilot on 045 T3–T6 (or the next app spec) and a
factory-suite/ruff/audit pass. Keep v1 rollback one release; remove it after the
pilot if v2’s green rate and cost are at least v1’s.

## Acceptance Criteria

- [x] AC-1: **Readiness.** A product spec without a per-AC oracle (or a task
  without a named oracle) is rejected by `hq spec-check`/preflight; the
  per-task acceptance is strict and a missing oracle cannot be green.
- [x] AC-2: **Writes and no-delta.** File tools are logged; a round with no
  write and no delta is rejected and escalated (v1 backport or v1 removal); the
  reason and tool log are in `run.json`.
- [x] AC-3: **Budget resume.** A task-shape profile exists; a cap after green
  gates records `resume_ready` and can audit/accept the surviving delta without
  re-implementing or discarding it.
- [x] AC-4: **Model capability.** Model-aware crew timeouts; tool/vision probes
  in preflight; price-row validation; a phase timeout is distinguishable from
  the wall.
- [x] AC-5: **Auditor oracle.** The auditor receives the acceptance oracle and
  blocks a PASS whose oracle is missing/not executed (`review_unsupported`).
- [x] AC-6: **Live/visual release.** Strict per-task acceptance requires visual
  regions for design specs; declared live checks must have a live report in the
  release gate.
- [x] AC-7: **Path isolation.** A queue `specs_dir` pointing at an archive is
  rejected; a mass deletion outside the allowlist is a typed stop with an
  archived diff.
- [x] AC-8: **Flake gate.** Changed tests are run twice in isolation; a differing
  result is `flaky_test`; e2e selectors/clocks are deterministic.
- [x] AC-9: **Manual taxonomy.** Manual records carry a reason code and the
  report shows the rate; `manual_pending_verification` is visible.
- [x] AC-10: **Verification.** Factory suite, ruff and `factory-audit` pass;
  release notes and the pilot result are recorded; v1 removal is a follow-up
  decision after the pilot.

## Non-goals

- New agent roles or another v3 redesign.
- Raising every cap; 060 remains the base and the shape profile is evidence-led.
- Making the vision model a green authority; it stays advisory.
- Rewriting app specs; this is the factory’s green-integrity work.

## Risks

- A strict per-task acceptance adds latency; target only the task’s spec, not the
  whole batch.
- A flake gate doubles test time; apply it to changed tests, not the whole suite.
- Tool telemetry must not capture secrets or file contents; record paths and
  outcomes only.
- Path guards can block an intentional archive move; require an explicit
  operator command for archive operations.

**Landed:** released v0.9.0; all tasks checked. AC boxes closed 2026-12-06.
