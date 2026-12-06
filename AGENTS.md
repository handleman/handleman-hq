# AGENTS.md — working on handleman-hq

This repo is the **factory**: a spec-driven, model-agnostic agent swarm packaged
for any target repo. The app that exercises it is
[comfort-walking-router](https://github.com/handleman/comfort-walking-router);
it consumes this package — it does not vendor it.

## Rules

- **Who reads what.** This file governs the **outer** agent (OpenCode, and any
  other tool that follows the `AGENTS.md` convention). The crew never reads it:
  behaviour comes only from the `tasks.md` brief line, the spec, the `swarm.yaml`
  contract (`src/swarm/contract.py`), the prompts in `src/swarm/`, and the shipped
  agent skills (`agents/skills/<role>.md`, injected per 044). A rule you want the
  crew to obey belongs in a spec or a skill file — never here.
- **One source of truth for the target.** `swarm.yaml` (loaded by
  `src/swarm/contract.py`) decides specs dir, scope, gates, e2e, risk, db, the
  python venv and where run traces go (`runs_dir`). Never hardcode a target path in the core; drivers may, and only
  through the contract.
- **Green means evidence.** A task is green only when the reviewer's recorded gate
  exits are 0, the verifier passed and the full suite ran at the final delta.
  A model's prose never decides (`docs/run-guards.md`).
- **Judgement needs reasoning.** Reviewer/verifier get a reasoning model; cheap
  models are for mechanical work. See `docs/model-usage.md` — the rule is backed
  by recorded failures, not taste.
- **Deterministic before paid.** Delta/scope/allowlist guards, e2e triage and the
  acceptance oracle self-test are code with tests; add a test with every guard.
- **Providers are data.** Add one row to `src/swarm/providers.py` and a recipe
  in `docs/providers.md`; never special-case a provider in the flow. An unknown
  prefix is an error (`SWARM_STRICT_PREFIXES=0` is the legacy escape hatch).
- **Language is a contract.** The ubiquitous language is `GLOSSARY.md`; the
  structure (contexts, aggregates, invariants, lifecycles) is
  `docs/domain-model.md`; hard decisions are `docs/adr/`. Update them when a
  term or invariant changes — a drifted glossary is worse than none.
- **Clarify by grilling first — always with the `question` tool.** Every question
  to the user (a grilling round, one ambiguity, a choice between approaches) goes
  through the `question` tool, never as prose in a reply. Probe goal, scope,
  priorities, edge cases and anything interpretable two ways; keep asking in
  rounds until the picture is unambiguous, then act. A round asks the whole
  frontier at once — one entry per decision, your recommended option first and
  labelled `(Recommended)`, `multiple: true` where choices stack — then waits.
  Where the `grilling` skill's numbered-round markdown format says otherwise,
  **this rule wins**.
- **The factory does not build itself.** `specs/harness/` is control-plane:
  the outer agent implements those changes **directly in this repo**, with the
  spec as the hand-off and `pytest`/`ruff`/`factory-audit` as the evidence.
  The queue skips every harness spec by kind (`_runnable_spec`), so never queue
  one, never point the queue at `specs/harness`, and never create a target
  `swarm.yaml` for the factory. The queue is for product repos and
  `specs/product` only.
- **Factory fixes stay in the factory.** Do not patch the harness inside a
  product repo, a vendored `harness/` copy, or an app's queue. Change
  `handleman-hq`, run its tests, tag the fix, and let products pin the tag.
- **The queue cannot ask you anything.** It is unattended CrewAI: an ambiguous
  product brief produces a guess or a `needs_human` stop hours later, not a
  question. Settle every decision that shapes a spec (product or harness)
  through the `question` tool *before* `tasks.md` is written: goal, scope,
  non-goals, edge cases, and what each AC will actually check. An ambiguous brief
  is an authoring bug, not the crew's problem; `spec.md` records the answers so the
  run stays explainable.
- **Spec before code.** Non-trivial harness changes go through
  `specs/harness/<NNN>-<name>/` (`spec.md` → `plan.md` → `tasks.md`) and are
  implemented directly by the outer agent. Small, isolated fixes may skip the
  spec.
- **E2E builds first.** `frontend` aside — a Playwright run must never serve a
  stale `dist/` (054 AC-1); the global setup enforces it.
- **Secrets stay out.** `.env`, keys and tokens never enter the tree; the factory
  audit checks caches, secrets, large blobs and hygiene before a push.

## Commands

```bash
make test          # unit tests (core green with no target tree)
make factory-audit # pre-push: caches, secrets, >1MB blobs, hygiene
make swarm-health  # target app tests + the e2e suite (needs a target)
make swarm-accept  # spec acceptance pass (ARGS="--selftest --strict")
hq --version       # the installed entry point
```

## Where to look

- `README.md` — what it is, quickstart, doc index.
- `GLOSSARY.md` — the ubiquitous language.
- `docs/domain-model.md` and `docs/adr/` — the structure and the decisions.
- `docs/how-it-works.md` — roles, phases, the invariant.
- `docs/model-usage.md` — per-role model requirements.
- `docs/run-guards.md` — every deterministic stop and its off switch.
- `docs/testing.md` — unit, browser, replay.
