# Harness roadmap (handleman-hq)

**Revised 2026-11-26.** The factory is published and the app consumes it; this
is the order for the remaining harness work. Update the boxes as work lands.

Status: `[ ]` not started · `[~]` in progress · `[x]` done · `[-]` dropped.

## Approved — v0.10 (control-plane; implement directly)

Approved 2026-12-06 after the grilling round. The factory queue skips
`specs/harness`, so these are implemented directly in the factory with the
factory suite as evidence, not queued as product tasks.

| Spec | Idea | Priority |
| --- | --- | --- |
| [`079-conversation-compaction/`](079-conversation-compaction/) | Deterministic observation masking + handoff for the v2 long loop (research-backed) | **1** |

Order: **073 → 079**, then 074/075 in parallel, then 076. 073/079 target
quality and long-run cost; 074 makes the work measurable; 075 makes unattended
operation safe; 076 reduces exploration before reads.

Research for 079: SWE-agent history processors (`last_n_observations`),
JetBrains “The Complexity Trap” (observation masking ≈ LLM summarization at
~half cost), OpenHands `LLMSummarizingCondenser` (keep head/tail, summarize
middle), Claude Code/Cursor auto-compaction (structured summary, preserved
rules/files, subagents).



## Done

- `[x]` **082 retry discipline** — v0.9.18. Two rejected rounds by default
  (`--retry` to continue), 60%-cap retry stop, notes-file briefs, affected e2e.

- `[x]` **081 queue safety** — v0.9.17. Explicit `--spec/--task` wins over
  `--resume`; `manual-only` tasks are never queued.

- `[x]` **079 conversation compaction** — v0.9.15/v0.9.16. Deterministic mask,
  opt-in handoff, `run.json.compaction_v2`, pilot (null trigger at the
  6,000-char budget).

- `[x]` **080 retry economics** — v0.9.16. Weakening rejected before the
  auditor, two weakened rounds stop, per-round cost ceiling keeps the delta,
  `run.json.retry_*`, readiness rejects run-artifact paths.

- `[x]` **075 fail-closed operations** — v0.9.14. Daily budget, sandbox mode,
  risk approval, non-destructive rollback, process-group kill.

- `[x]` **076 localization and repo map** — v0.9.13. Failure localization,
  bounded repo map, prompt injection, `hq localize`/`hq repomap`.

- `[x]` **074 spec traceability and lanes** — v0.9.12. `hq trace`,
  `hq status --lanes`, `hq retrospect`, `run.json.lane`, strict new specs.

- `[x]` **073 holdout verification** — v0.9.11. command/HTTP/browser
  holdouts, fail-closed gate, `run.json.holdout`, auditor evidence, selftest.

- `[x]` **072 measured model routing** — v0.9.10. Observe-first table from
  run.json; auto selection wired with restore; `hq route --explain`;
  `run.json.routing` recorded.

- `[x]` **064 operator edit attribution** — v0.9.9. Preexisting dirty paths
  and the staged subset are recorded and never reverted; durable
  `reverted/manifest.jsonl`; docs/lessons + incident regression test.
- `[x]` **065 contract paths** — v0.9.9. Generic test-path regex,
  contract-driven flake roots, generic frontend profile, core-path literal test.
- `[x]` **066 hermetic factory suite** — v0.9.9. Hermetic session env,
  repo-scoped `stop.sh`, absolute `run.sh`, CI on 3.12/3.13.

- `[x]` **077 CLI flag forwarding** — v0.9.8. Forwarding verbs dispatch
  before the parent parser; `hq preflight --probe-tools` and the other child
  flags reach their module. Child help/unknown flags stay in the child.

- `[x]` **078 e2e oracle evidence** — v0.9.7. The auditor now receives the
  current e2e execution and accepts it as a browser-spec oracle; stale, missing
  and red runs still block. 047 T1 went green (e2e 40/40, auditor PASS).

- `[x]` **048 packaging → release** — `src/swarm/`, `hq` CLI, `swarm.yaml`
  contract, drivers boundary, `runs_dir`; releases **v0.2.0 → v0.3.5**.
- `[x]` **053 swarm hardening** — grounded reviewer blocks, reference-vs-required
  paths, per-task allowlist, e2e launch = `env`, roster cap, `make swarm-health`.
- `[x]` **054 signal integrity** — fresh-build e2e, evidence-backed PASS, oracle
  self-test (`--selftest`), acceptance-fix reconciliation, `factory-audit`,
  test-first fix prompt, core/driver split.
- `[x]` **App migration** — `comfort-walking-router` pins v0.3.5, harness in
  `harness/.venv`, traces in `harness/runs`, contract in `swarm.yaml`.
- `[x]` **Docs** — packaged layout, `model-usage.md`, `AGENTS.md`, runbooks,
  `swarm.yaml.example`; provider research recorded.

## Done — 055 provider matrix

Design: [`055-provider-matrix/`](055-provider-matrix/). Research:
[`docs/research/providers-2026.md`](../../docs/research/providers-2026.md).

1. `[x]` **T1 registry** — `src/swarm/providers.py` (prefix, keys, base, kind,
   catalogue, tools, docs); `model_config.provider()` delegates.
2. `[x]` **T2 routing** — every registry prefix routes to its provider; unknown
   prefix errors (no silent OpenRouter); current Go profile unchanged.
3. `[x]` **T3 validation** — preflight checks key env(s), base URL and
   model/prefix pairing; Bedrock/Vertex credential shapes.
4. `[x]` **T4 no-key probe** — `preflight --probe` classifies reachable /
   auth-required / wrong-base / unreachable / incident; public catalogues and
   local `/api/tags` also verify ids; mocked tests, offline by default.
5. `[x]` **T5 docs** — `docs/providers.md` matrix + recipes (OpenAI, Anthropic,
   Gemini, Groq, Mistral, OpenRouter, Ollama, generic compatible, subscriptions
   via a local LiteLLM proxy incl. Copilot device flow) + the explicit "no
   public temporary key" section.
6. `[x]` **T6 prices** — first-class families priced; unpaid/unpriced warns.
7. `[x]` **T7 regression** — pytest/ruff/mypy green, no network in tests.

## Done — v0.4 driver relocation (048 T11–T12)

Spec: [`056-driver-relocation/`](056-driver-relocation/). The target declares
`drivers.{e2e,db}` (`drivers/e2e.sh` in the app); acceptance/smoke stay packaged
until they diverge. v0.4.0 released.

8. `[x]` Move `smoke`, `corridor_check`, `db.sh`, the app-specific acceptance
   parts into the **target repos** under `drivers/`; the core calls them through
   `swarm.yaml` commands (`e2e`, `acceptance`, `smoke`, `db`). — **narrowed by
   056**: the app ships `drivers/e2e.sh` + `harness/db.sh` and declares
   `drivers.{e2e,db}`; `smoke`, `acceptance`, `visual` and the bench corpus stay
   packaged until they diverge, which is the decision 056 recorded, not a gap.
9. `[x]` Keep the packaged defaults working for users who have no drivers
   (`swarm.drivers` is still the fallback — it is what `hq 0.8.2` ships).
10. `[x]` Release **v0.4.0** with a migration note for the app. — tag `v0.4.0`
    exists; the app's migration is recorded in its changelog (0.3.3 onward).

## Done — acceptance coverage (14/14 strict)

11. `[x]` **Acceptance coverage** — 14/14 with `--strict`: 7 specs have browser
    probes, 7 declare their API/infra ACs `[[not_applicable]]`. N/A is a
    declaration, not an unchecked AC.
12. `[x]` **042 T3/T4** — `_visual_phase` records deterministic DOM facts and
    desktop/mobile screenshots in `run.json.visual` + `<run>/visual_qa/`; it is
    advisory (never flips green) and skips cleanly without a running stand.
13. `[x]` **048 T20** — `make swarm-accept --strict` passes 14/14 (the `--selftest`
    oracle check is the remaining v0.5 hardening, not a coverage gap).

## Done — v0.5 hardening

- `[x]` Interaction checks: `acceptance.toml` gains `click`/`wait_for`; 007 now probes
  the walk-start interaction (1 passed, 7 declared N/A).
- `[x]` **Check isolation:** the runner reloads at each spec boundary (an
  interaction in 007 hid the top card from 014/028/040), `route_request`
  resets its request counter and accepts an explicit `origin` (v0.4.9).
- `[x]` **v0.5.1** publishes `location_denied` / `geo_step` (014 AC-1/AC-2/AC-6).
  v0.5.0 carried the kinds in source but the wheel dropped them, so the plan
  silently omitted the checks — a missing check must be reported, not skipped.
- `[x]` Oracle self-test in the factory: `acceptance --selftest` mutates each
  check's target and fails a check that still passes; the report lists it.
  **Verified on the app: 14/14 strict + selftest, no always-passing check.**

## Done — domain model (058)

- `[x]` Root `GLOSSARY.md` (factory language, `_Avoid_` lines), 
  `docs/domain-model.md` (contexts, aggregates, invariants, lifecycles, code
  map) and ADRs 0001–0004 (published contract, green = evidence, target-owned
  drivers, design cache/token-first). The app glossary now points here and its
  `pilot`/`run` overload is corrected.

## Done — task budget profiles (060)

- `[x]` 060: e2e and visual/screenshot tasks get a 2× budget profile (tokens,
  cost, runtime, per-task caps, wall), classified from the brief/spec and
  recorded in `run.json.budget`; evidence and env knobs documented.

## Done — harness integrity (059)

- `[x]` 059: manual completions carry a reason and a report gate; a per-task
  budget cap reverts its delta before the queue continues; design issues are
  evaluated before the acceptance report and colours compare semantically; a
  `covered_by` e2e declaration is validated and reported; a coder that never
  lands the named file is diagnosable.

## Done — history relocation (063)

- `[x]` 063: the app repo's `specs/harness/` (37 specs + roadmap, 009–054) moved
  here with its commits under [`../archive/`](../archive/); the build order is now a
  § History section of this file. The app repo keeps no harness specs and pins the
  package as data (`harness/requirements.txt`, asserted by `make swarm-test`).

## Now — design support (057)

The operator is preparing a Figma design. The queue implements frames from a
committed, versioned cache fetched over **MCP with first-run OAuth** (the run
shows the URL, waits for the callback, stores the token and continues) or over
**REST with a PAT** (`transport: auto|mcp|rest`); the human lane uses the same
remote MCP through OpenCode. Spec: `057-figma-design-support/`
(spec + plan + tasks). Key decisions: MCP is the primary transport for both lanes, REST is
first-class parity for CI/headless; the committed cache is what the queue reads;
design checks (tokens/regions/screenshot diff) are deterministic and the vision
pass stays advisory; a stale cache is a typed stop.

## Open questions

- `[x]` **Subscription ergonomics** — shipped `examples/litellm-proxy/` (compose +
  config + README); the harness points at it as `openai_compatible/<alias>`.
- `[ ]` **Prefix strictness** — `SWARM_STRICT_PREFIXES=0` keeps today's silent
  OpenRouter fallback; decide whether v0.4 flips the default to strict.
- `[x]` **Provider drift** — `make provider-audit` runs the no-key probe over every
  registry entry (38 providers; local ones are optional and never fatal).
- `[ ]` **A run reverts operator edits it did not make** — spec
  [`064-operator-edit-attribution/`](064-operator-edit-attribution/). Found 2026-11-28 on
  the app's `045 T7`: `_revert_out_of_scope()` (`flow.py:3061`, 015 AC-10 + 053 AC-3)
  sweeps the whole dirty tree at save time, so it archived seven files the crew never
  wrote into `<run>/reverted/` and reset the index, undoing a staged `git rm`. The code
  comment concedes the attribution ("an operator editing the tree during a run is
  attributed to the run"); `run-guards.md` describes it as reverting "only that step's
  new paths", which is not what happens. Fix: attribute by the run's own delta and its
  start snapshot. *(2026-11-28: now actually queueable — `run.sh`/`up.sh`/`dash.sh`/
  `stop.sh` were still written for the vendored `swarm/` layout and `cd`'d to the repo's
  **parent**, so the factory could not start a run at all. Rewritten for this repo, with
  `runs_dir: runs` declared in `swarm.yaml`.)*
- `[~]` **Preflight and `make factory-audit` bypass the contract** — spec
  [`065-contract-paths-in-preflight/`](065-contract-paths-in-preflight/), AC-1..5 landed
  in `16fd7af` + the `.venv`. `preflight.py:727` used `REPO_ROOT / "swarm" / "db.sh"`
  instead of `db.script`, so the app's `database:` line had read `no swarm/db.sh` ever
  since packaging, though `harness/db.sh` exists and Postgres was up. `Makefile:5`
  `PY ?= python` is 2.7 in a non-login shell, so the documented pre-push gate died before
  checking anything. T5 closed by creating the `.venv` the contract always declared
  (3.12; 3.13 can't build `lancedb` here) — bare `make factory-audit` now passes.
  **Open:** T6 (path-literal grep guard), T7 (release + app pin) — **held behind 066**.
- `[~]` **The factory suite is not hermetic** — spec
  [`066-hermetic-factory-suite/`](066-hermetic-factory-suite/). Same commit, same
  dependency versions (litellm 1.105.3 / crewai 1.15.45 / pytest 9.2.0), two venvs:
  `tests/test_timeouts.py` gave 4 passed in the app's `harness/.venv` and 1 failed in the
  factory's `.venv`, and the core suite ran 23 s vs 157 s. **Cause found and fixed
  (T1–T3)**: three separate environment leaks, none of them a code bug —
  (1) `test_qa_shell_can_run_gates` ran the *whole suite* through `pytest -q` inside the
  guard's 120 s clock and **skipped whenever `.venv` was absent**, which was this repo's
  entire history until 065 created one; (2) `test_shell_allows_extended_readonly`
  shell-called `ruff`, so it needed the ambient `PATH`; (3) `test_timeouts` pinned the
  coder model but not senior's, and the `ollama/` branch of `llms._build` ignores a caller
  timeout in favour of `SWARM_OLLAMA_TIMEOUT_SECONDS` (1800) — the assertion only held
  because the app repo's `.env` leaked `180` into the session. Now: **988 passed,
  6 skipped, ~25 s, identical in both venvs**; `ruff` clean.
  **Open:** T4 (seal ambient `SWARM_*` — conftest currently *prefers* inherited values via
  `if not os.environ.get(key)`), T6 (repo-anchored `stop.sh`), T7 (CI from a bare clone),
  T8 (release only after that).
  **Closed:** T5 — `make setup` landed, and a fresh clone into a temp dir built the venv
  from nothing and passed the gate (`988 passed, 6 skipped`, audit OK). That also retro-fixed
  `docs/setup.md:19`, which had told people for months to copy a `.env.example` that never
  existed.
- [ ] **`stop.sh` kills by machine-wide pattern** — `pkill -f "swarm\.flow"` matches any
  target repo's pilot, so `make stop` in one checkout can stop another's run. Folded into
  066 AC-6 (repo-anchored pid + pattern).

## Dependencies

```
055 T1 ─→ T2 ─→ T3 ─→ T4 ─→ T5 ─→ T6 ─→ T7 ─→ v0.3.6 release
                                              └─→ v0.4 drivers ─→ v0.4.0
042 T3/T4 ─┐
coverage  ─┴─→ 048 T20 full AC pass
```

## History — the order the factory was built (009–054)

Imported 2026-11-28 from the app repo (`comfort-walking-router/specs/harness/`,
closing 048 T13). The full specs live in [`../archive/`](../archive/). This is a
**sequence record, not status** — every row below is superseded by the sections
above, and the source roadmap's own note stands: *"tasks.md checkboxes are
intentionally stale; the commit-trailer ledger is the source of truth."*

1. `009` swarm harness → `012` dark factory → `013` phase 2 → `015` economics
2. `016` conflict recovery · `017` coder self-check · `018` operator-readable runs
3. `019` scenario verifier · `020` efficiency · `021` fix loop · `022` lean loop
4. `023` parallel factory · `024` earned autonomy · `025` durable journal
5. `026` run guards · `027` e2e self-heal · `030` operator runbooks
6. `031` dashboard · `032` spec kind · `033` planner→coder chain · `034` spec folders
7. `037` swarm npm install · `038` swarm injection (the `swarm.yaml` contract and
   the split idea) · `041` restructure support
8. `042` visual QA · `043` spec acceptance · `044` agent skills · `045` agent dedup
9. `046` dark-factory resilience · `047` model-config consolidation
10. `048` multi-repo split · `049` senior on verifier block
11. `050` corridor reliability stand · `051` acceptance artifacts commit
12. `052` layout geometry + controls · `053` swarm hardening · `054` signal integrity

Dependency spine as it was worked:

```
047 ──────────────→ 048 Phase 2–3 (package) ─→ 048 Phase 7 (publish v0.2.1)
048 T5b test split ─→ T7 factory green ─→ T8–T12 drivers ─→ 053 ─→ 054
050 (independent)
```

## In progress — 068 green gaps (2026-11-29)

Spec: [`068-green-gaps/`](068-green-gaps/). Three cheap gaps left after 067:

- `[x]` **T1 CLI contract** — subprocess tests for the public `hq` verbs.
- `[x]` **T2 live freshness** — `SWARM_ACCEPT_LIVE_MAX_AGE_DAYS` and the
  recorded commit must match the source; the app live lane writes `Commit:`.
- `[x]` **T3 rescue rate** — `hq report` headlines
  `operator-rescue: manual/total (pct)`.
- `[x]` **T5 path-aware delta** — `e2e/x.spec.ts` resolves to the contract root;
  closes the 007 T9 false red.
- `[ ]` **T4 verification/release** — v0.9.1 bump/pin after the 007 T9 pilot.

## Done — 067 green integrity (v0.9.0, 2026-11-28)

Spec: [`067-green-integrity/`](067-green-integrity/); release note:
[`docs/releases/0.9.0.md`](../../docs/releases/0.9.0.md).

- `[x]` **T1 readiness** — `hq spec-check`, preflight block, strict per-task and
  supervisor acceptance.
- `[x]` **T2 writes** — `tool_log.jsonl`, per-round counts, one v1 landing pass.
- `[x]` **T3 budget** — frontend/multi-file profiles, `resume_ready`,
  `hq run --verify-only` (also fixes `hq run --spec/--task` forwarding).
- `[x]` **T4 model limits** — role-class timeouts, `--probe-tools`, price errors,
  `phase_timeout`.
- `[x]` **T5 auditor oracle** — oracle context and `review_unsupported`.
- `[x]` **T6 release** — strict visual, `hq accept --live`, live-report gate.
- `[x]` **T7 guards** — mass-deletion stop with archived diff, archive isolation.
- `[x]` **T8 flake** — `hq verify-flake --changed` and the flow hook.
- `[x]` **T9 manual** — reason codes, grouped rate, pending verification.
- `[x]` **T10 release** — v0.9.0 tagged; app pinned and piloted.
- `[ ]` **Follow-up** — remove v1 after a pilot compares v2 green-rate/cost with
  v1; regenerate the app's live reports before using `hq accept --live` as a gate.

## Done — 069 full task briefs (v0.9.2, 2026-12-05)

Spec: [`069-full-task-briefs/`](069-full-task-briefs/). The queue now reads the
whole task block while the done-ledger hash stays on the headline, so existing
records do not reopen.

- `[x]` **T1 parser** — indented continuation lines, one-line tasks unchanged.
- `[x]` **T2 hash compatibility** — headline-only hash; 0 open tasks after the
  upgrade.
- `[x]` **T3 consumers** — prompts/guards/profile receive the full brief.
- `[x]` **T4 release** — v0.9.2 tagged and pinned.

## Done — 070 autonomous completion (v0.9.3, 2026-12-05)

Spec: [`070-autonomous-completion/`](070-autonomous-completion/). Targets the
rescue rate directly.

- `[x]` **T1 auto verify-only** — a green cap finishes in the same invocation.
- `[x]` **T2 gate timeout retry** — `124` is retried once.
- `[x]` **T3 phase escalation** — the next v2 round uses the escalation model.
- `[x]` **T4/T6 metric** — hard/soft rescue and the oversized-task warning.
- `[x]` **T5 release** — v0.9.3 tagged and pinned.

## Done — 071 round read budget (v0.9.4, 2026-12-06)

Spec: [`071-round-read-budget/`](071-round-read-budget/). Bounds the escalation
context instead of raising the dollar cap.

- `[x]` **T1 budget** — writer reads stop at 300k chars/round.
- `[x]` **T2 telemetry** — `read_chars`/`read_budget` in `run.json.rounds`.
- `[x]` **T3 judgement** — auditor/verifier reads unaffected.
- `[x]` **T4 release** — v0.9.4 tagged and pinned.
