# AGENTS.md — <PRODUCT>

This file governs the **outer coding agent** for this product (OpenCode, Claude
Code, Cursor, or any tool that reads `AGENTS.md`). The factory swarm never reads
this file: crew behaviour comes only from the task briefs, the specs, the
`swarm.yaml` contract, the packaged prompts and the shipped role skills. Put
anything the **crew** must obey in a spec, not here.

## 1. What this repo is

<One paragraph: the product, who it is for, the stack, the repo layout.>

The product is built by **handleman-hq** (the dark factory), pinned at
`<HQ_TAG>`. The factory owns the queue, roles, guards and evidence; this repo
owns `swarm.yaml`, `specs/`, `.env`, its own venv and its tests.

## 2. Hard rules

1. **Product code is swarm-only.** You write `specs/`, `AGENTS.md`, docs and
   factory configuration. You **do not** edit `app/`, `src/`, `frontend/`,
   `tests/`, `contracts/` or any product file by hand — not a one-line fix,
   not a live P0. Reproduce the problem, write the spec, and let `hq run`
   implement it. If the queue fails, fix the brief/spec or re-run; hand-editing
   is not a fallback.
2. **Ask before authoring.** The queue is unattended and cannot ask questions.
   Every product decision, ambiguity, edge case and choice between approaches
   goes to the human through the `question` tool first — one round, whole
   frontier, recommended option first. Then write `spec.md`.
3. **Spec before code.** A non-trivial change needs
   `specs/<SPECS_DIR>/<NNN>-<name>/spec.md` + `plan.md` + `tasks.md`. One task
   maps to one AC. Record completed work and blockers in the same change.
4. **Every AC names its oracle.** Add `acceptance.toml` entries:
   `[[covered_by]]` for an existing test, `[[check]]` for a browser check,
   `[[not_applicable]]` with a reason for a non-UI AC. `hq spec-check --strict`
   must be green before the first run.
5. **The contract is `swarm.yaml`.** It decides specs dir, scope, gates,
   affected-gate map, e2e command/spec root, risk, db, Python venv and runs
   dir. Never hardcode a target path in a spec, a test helper or a prompt.
6. **Green means recorded evidence.** A task is green only when the recorded
   gate exits are 0, the verifier passed and the full suite ran at the final
   delta. Never weaken a test, an AC or `swarm.yaml` to get green.
7. **Live is not hermetic.** The strict acceptance stand runs fixtures/no DB.
   ACs that need the real provider, deployment, database or phone declare
   `live.toml` and are checked by `hq accept --live` (or the repo's live
   target). Never fake a live-only AC in the strict stand.
8. **Models are configuration.** Provider ids, keys and fallbacks live in
   `.env` (never committed). Judgement roles need a reasoning model; cheap
   models are for mechanical work. Run `hq preflight` (and the
   `python -m swarm.preflight --probe-tools` probe, using the harness venv's
   Python) after any model change.
9. **Secrets stay out.** `.env`, keys, tokens and sync codes are never read,
   printed, committed or pasted into a spec.
10. **Stop and ask the human** for: a product/priority decision, credentials or
    account access, a real device/live check, a destructive migration, a budget
    exception, or two ACs that cannot both be true.

## 3. First session checklist

- [ ] `hq --version` matches `<HQ_TAG>`.
- [ ] `swarm.yaml` names this repo's real specs dir, scope, gates and e2e.
- [ ] `.env` has the model ids/keys; `hq preflight` is green and the tool probe passes.
- [ ] This file and the product's `GLOSSARY.md` exist.
- [ ] The first spec has testable ACs and `acceptance.toml` oracles.
- [ ] `hq spec-check --strict` is green.
- [ ] One small vertical slice is ready as the first task.
- [ ] The working tree is clean; `hq report` shows the expected queue.

## 4. The daily loop

1. Pick the next unchecked `- [ ] T<n> (AC-…)` line. It must be self-contained:
   exact paths, one behavior, what "done" means.
2. Run one task: `hq run --spec <spec> --task <T> --single`.
3. Read `runs_dir/<run>/run.json` and `human_log.txt` — not the chat prose.
4. Green: the harness commits and pushes it. Mark the task `[x]` only after the
   green record; then write the next task/AC.
5. Red / `needs_human`: read the typed reason and the failing evidence, amend
   the spec or brief, and re-run. Do not patch the app yourself.
6. Before a release: `hq spec-check --strict`, `hq accept --strict`, then
   `hq accept --live` for declared live specs; run the repo's smoke/deploy.

## 5. Commands

```bash
hq --version
hq init                 # only once; edit the starter swarm.yaml
hq preflight
hq spec-check --strict
hq run --spec <spec> --task <T> --single
hq run --resume         # retry the checkpoint / next task
hq report               # ledger
hq accept --strict      # browser/spec acceptance (no fix tasks: --no-queue)
hq accept --live        # declared live.toml gate
```

## 6. Read order for a new agent

1. `AGENTS.md` (this file)
2. `swarm.yaml` and `.env.example`
3. `specs/<SPECS_DIR>/` — the open spec, its `plan.md`/`tasks.md`
4. The factory's `docs/adopting.md`, `docs/how-it-works.md`,
   `docs/run-guards.md`, `docs/model-usage.md`
5. The product's `GLOSSARY.md` and `docs/` decisions

## 7. Do not

- Do not edit product code, tests or contracts directly.
- Do not check a task `[x]` before its green record.
- Do not invent a command: read `Makefile`, `swarm.yaml` and the factory docs.
- Do not run two queues in the same repo, or share one venv between products.
- Do not commit `.env`, `designs/` caches, run traces or test artifacts unless
  the repo's `.gitignore` says otherwise.
- Do not call a fixture-only pass "live" or a model's prose "green".
