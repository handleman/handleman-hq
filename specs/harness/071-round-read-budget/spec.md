# 071 Round Read Budget — Spec

Status: approved (2026-12-06).

## What / Why

The 046 cap runs were dominated by escalation prompt tokens: 2.15M and 1.76M
input tokens in a single Kimi K3 implementer call. The model had read files
repeatedly across the crew's internal calls; each call re-sent the growing
context. The dollar cap then fired after the work was already green.

A dollar cap cannot fix a context-growth problem. The implementer needs a
model-agnostic **read budget per round**: once it has pulled enough file
content, it must write with `Repo Edit`/`Repo Create` instead of reading more.

## Scope

- `tool_log` tracks read characters per round and blocks further read tools for
  writer roles (`implementer`, `coder`, `senior`, test/conflict writers) once
  `SWARM_ROUND_READ_CHARS` (default 300000) is reached. `0` disables.
- The read tools return a short `BLOCKED: read budget exhausted — write now`
  message; they do not return more content.
- The budget resets at `start_round` and is recorded in `run.json.rounds`.
- Auditor/verifier reads are unaffected: they need the whole scenario and have
  their own read/iteration caps.

## Non-goals

- A dollar cap coefficient for escalation (070 auto-verify covers the
  after-green cap; this spec makes the prompt smaller instead).
- Changing per-read truncation (`SWARM_CODER_READ_CHARS`).
- Blocking shell/search output or writes.

## Acceptance Criteria

- [x] AC-1: **Budget.** Writer-role read tools stop returning content after the
  per-round character budget; a fresh round resets it. `SWARM_ROUND_READ_CHARS`
  overrides the default and `0` disables.
- [x] AC-2: **Telemetry.** `run.json.rounds` records `read_chars` and the
  configured budget; a capped round is visible.
- [x] AC-3: **No judgement impact.** Auditor/verifier reads are not blocked;
  tests cover a writer stop and an auditor pass.
- [x] AC-4: **Verification/release.** Factory pytest/ruff/audit, app pin,
  `make swarm-test`/`spec-check`.

**Landed 2026-12-06:** v0.9.4. Writer reads stop at `SWARM_ROUND_READ_CHARS` (300k default); `run.json.rounds` records `read_chars`/`read_budget`; auditor/verifier reads are exempt; tests cover stop/reset/disable/exemption. The app pin is 0.9.9, which includes it.
