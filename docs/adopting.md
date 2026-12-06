# Adopt the factory on your product

**Audience:** the product owner and the coding agent that will operate the
factory on their repo.

**Outcome:** a repo with a contract, an agent hand-off, a first spec with real
oracles, a green preflight, and a queue that merges one task at a time.

This is the start-here guide. `docs/install.md` tells you how to install the
package; this file tells you how to **start a product** with it. Both ship in
the factory repo at the pinned tag; the raw template URL in A4 works without a
source checkout.

## The deal (read this before anything else)

The factory is a **delivery system**, not an autocomplete:

- **You decide; the queue builds.** The human settles the product decisions.
  The outer coding agent writes the spec and the tasks. The swarm writes the
  product code.
- **Product code is swarm-only.** The outer agent does not hand-edit `app/`,
  `src/`, `frontend/`, `tests/` or `contracts/` — no one-liners, no hotfix
  lane. Reproduce the problem, encode it in a spec, and let the queue do it.
- **One task = one AC.** A task is a self-contained brief: one behavior, exact
  paths, and what "done" means. The queue executes tasks in file order.
- **Green means evidence.** A task is green only when the recorded gate exits
  are 0, the verifier passed and the full suite ran at the final delta. A
  model's prose never decides.
- **The queue cannot ask questions.** An ambiguous brief produces a guess or a
  `needs_human` stop hours later. Settle every decision **before** `tasks.md`
  is written.
- **Live is separate from hermetic.** Fixtures/no-DB prove the logic; a real
  provider, deployment or phone proves the live AC. Never fake a live check.

## How the factory plugs in

The factory is a **separate Python package**, not a template and not vendored
source:

| Layer | Owned by the factory | Owned by your product |
| --- | --- | --- |
| Code | queue, roles, prompts, guards, verification, drivers | `app/`, `frontend/`, `tests/`, `contracts/` |
| Contract | reads `swarm.yaml` | writes `swarm.yaml` (specs dir, scope, gates, e2e) |
| Models | routing, fallbacks, preflight, cost ledger | `.env` (ids/keys per product) |
| Queue | task parsing, green evidence, commit/push | `specs/<SPECS_DIR>/{spec,plan,tasks}.md` |
| Acceptance | browser oracle, live gate, report | the declarations (`acceptance.toml`, `live.toml`) |
| CI/deploy | optional queue runner | the product's existing pipeline |

Consequences:

- **Do not copy `src/swarm/`** into the product. Install and pin the package;
  the product only carries its contract, specs, `.env` and tests.
- **One install can serve many products.** The target is the directory `hq`
  runs in; each product has its own `swarm.yaml`, `.env`, venv and `runs_dir`.
- **Upgrades are per product.** Change the pinned tag in that product's docs,
  reinstall, and re-run `hq preflight`; `swarm.yaml` tolerates unknown keys.
  Never upgrade every product by surprise from a global `main`.
- **The product keeps its own CI/deploy.** The factory adds a queue and a
  release gate; it does not replace the product's pipeline, hosting or
  on-call.
- **Support artifact = the run record.** Attach `runs_dir/<run>/run.json` and
  `human_log.txt` to an issue; the dashboard and chat log are not the record.

## What you need before the first run

| Need | Why |
| --- | --- |
| A git repo with a clean working tree | The queue commits and pushes green tasks. |
| The product's own toolchain | The harness does not install your language runtime. |
| At least one **passing** gate | A gate that is red before you start is not a gate. |
| A test or browser suite for the riskiest AC | Green without an oracle is a guess. |
| Provider keys (or a local Ollama profile) | The queue needs a model for every role. |
| 30–60 minutes for the first vertical slice | The first task should be small and observable. |

A first slice is not "the app". It is one thin end-to-end behavior: a route
returns a value, a page renders it, one test and one gate prove it. Build the
foundation, then let the queue add behavior.

## Choose your path

| Path | Start at | First task |
| --- | --- | --- |
| **A. Greenfield product** | [A0](#a0-decide-the-first-slice) | The thinnest end-to-end behavior. |
| **B. Existing codebase** | [B0](#b0-baseline-before-you-add-the-swarm) | One small behavior with a test, not a refactor. |
| **C. Several products, one install** | [C0](#c0-one-cli-many-targets) | Same as A or B, per repo. |

---

# A. Greenfield product

## A0 Decide the first slice

Write down, in the product's own words:

- the user and the job;
- the smallest observable behavior that proves the loop;
- the stack and the commands that build/test it;
- what is explicitly **not** in the first slice.

Then create the minimum buildable skeleton yourself: the language manifest, one
package/binary entry point, one passing unit test, and — if the product has a
UI — a page that builds. The factory adds behavior; it does not scaffold your
toolchain.

## A1 Install the factory

Pin the tag. Never install from `main` for a product.

```bash
pipx install "git+https://github.com/handleman/handleman-hq@v0.9.5"
hq --version        # hq 0.9.5
```

A private venv works too:

```bash
python3.12 -m venv ~/.venvs/hq
~/.venvs/hq/bin/pip install "git+https://github.com/handleman/handleman-hq@v0.9.5"
```

The harness is **not** installed into the product's venv. `swarm.yaml` tells
the gates which interpreter to use.

## A2 Write the contract

```bash
cd <repo>
hq init             # writes a starter swarm.yaml; it never overwrites one
```

The starter is a guess, not a contract. Edit it for this repo:

```yaml
# <repo>/swarm.yaml
specs_dir: specs/product

# What the coder may write. Directories end with "/", or name exact files.
scope:
  - app/
  - src/
  - tests/
  - contracts/
  - pyproject.toml

# The commands that must be green. Start with what already passes.
gates:
  - pytest -q
  - ruff check .
  - mypy app tests

# Optional: only run the gates a delta can break.
gate_map:
  "app/**": [pytest -q, ruff check ., mypy app tests]
  "tests/**": [pytest -q, ruff check ., mypy app tests]

# The browser suite a task naming an e2e spec must record.
e2e:
  command: npm --prefix frontend run test:e2e
  specs: frontend/e2e

# Optional integrations.
python:
  venv: .venv
runs_dir: .hq/runs
```

Rules that bite:

- `scope` is a **whitelist**. If a task needs `scripts/` or `docs/`, name it.
  `specs/`, `.env*` and the harness are off-limits to the coder by design.
- `gates` must be commands that already exit 0 on the untouched repo. Add the
  rest after the first slice.
- `e2e.command` is the exact command the harness runs; `e2e.specs` is the
  prefix a task names. Delete `e2e` if the product has no browser suite, and
  delete `db` if it has no database lane.
- `python.venv` is the **product's** venv. The harness venv is separate.
- Add `runs_dir`, `designs/`, `test-results/` and the e2e report dirs to
  `.gitignore`.
- Do not hardcode these paths in specs or tests; read them from the contract.

## A3 Choose the model profile

Model ids, keys and fallbacks live in `<repo>/.env` (never committed; commit
`.env.example` instead). `hq` reads `.env` from the directory it runs in, so
one install can drive many repos with different profiles.

Minimum shape:

```dotenv
# <repo>/.env — commit only a key-free .env.example
OPENCODE_GO_API_KEY=...
SWARM_IMPLEMENTER_MODEL=opencode-go/deepseek-v4-pro
SWARM_IMPLEMENTER_FALLBACK_MODEL=opencode-go/glm-5.3-flash
SWARM_ESCALATION_MODEL=opencode-go/kimi-k3
SWARM_ESCALATION_FALLBACK_MODEL=opencode-go/deepseek-v4-pro
SWARM_AUDITOR_MODEL=opencode-go/qwen3.8-flash
SWARM_ALLOW_PAID=1
```

- **Tool roles** (implementer, escalation, auditor) must accept tool calls.
- **Judgement roles** (auditor/verifier) need a **reasoning** model. The
  cheapest flash tier is for mechanical work; a cheap reviewer that blocks a
  green task is not cheap.
- Every fallback is validated too. A typo fails at preflight, not mid-task.
- No paid keys? Use a local Ollama profile; the factory supports it (see
  `docs/model-usage.md` and `docs/setup.md`).

Prove the whole profile before the first task:

```bash
hq preflight
```

`hq preflight` validates every configured id, fallback, key, venv, gate and
design cache. For the deeper reachability/tool probe, run the module with the
harness interpreter (the 0.9.5 `hq` CLI does not forward flags to the
subcommand):

```bash
python -m swarm.preflight --probe-tools   # same interpreter that installed hq
```

A green preflight with an empty `.env` only means the contract parses; the
readiness checklist still requires a real model profile.

## A4 Give the agent its instructions

This guide and the template live in the factory repo at the pinned tag, so an
end user does not need a source checkout:

```bash
# installed package / no checkout
curl -fsSL \
  https://raw.githubusercontent.com/handleman/handleman-hq/v0.9.5/templates/AGENTS.product.md \
  -o AGENTS.md

# or from a source checkout
cp <factory>/templates/AGENTS.product.md <repo>/AGENTS.md
```

Fill the placeholders and keep the hard rules. This file governs the **outer**
agent. The swarm never reads it: crew behaviour comes from the task briefs,
the spec, `swarm.yaml`, the packaged prompts and `agents/skills/<role>.md`.

Then give your coding agent this first prompt:

> Read `AGENTS.md`, `swarm.yaml`, `specs/` and the factory's `docs/adopting.md`.
> You are the outer agent: you write specs, plans, tasks and acceptance
> oracles; the queue writes product code. Do not edit product files. Ask me
> every product question through the question tool before writing the first
> spec. Start by checking the readiness checklist in `docs/adopting.md`.

If the agent cannot reach the factory docs, paste the checklist and the
template; the repo's `AGENTS.md` must be self-contained enough to operate.

## A5 Write the first spec

Create `specs/product/001-<first-slice>/` with four files.

### `spec.md`

```markdown
# 001 <First slice> — Spec

## What / Why
<The user, the job, the smallest behavior that proves it.>

## Scope
- <What is in.>
- <The exact observable behavior.>

## Non-goals
- <What is explicitly out.>

## Acceptance Criteria

- [ ] AC-1: <A testable statement.>
- [ ] AC-2: <A second statement, or a UI/contract check.>
```

Every AC must be checkable. "Works well" is not an AC; "GET /health returns
200 with `{"status":"ok"}`" is.

### `plan.md`

The approach, ordered steps, the files you expect to change, and the risks.
The planner uses it; the queue does not treat it as a wish list.

### `tasks.md`

The queue parser reads **only** unchecked lines in this exact shape:

```markdown
# 001 <First slice> — Tasks

- [ ] T1 (AC-1): Add `GET /health` in `app/main.py` and a test in `tests/test_health.py`; it returns 200 with `{"status":"ok"}`.
- [ ] T2 (AC-2): Render the health status in `frontend/src/App.svelte`; keep `npm --prefix frontend run check` green.
```

Rules:

- `T1`, `T2`, …; `T1a` is not recognized.
- One behavior per task, exact paths, self-contained brief.
- Task order is execution order.
- The swarm does **not** edit specs. You mark `[x]` after the green record.
- Keep tasks coder-sized; split anything larger.

### `acceptance.toml`

Give every AC an oracle. This is what `hq spec-check --strict` reads.

```toml
# A test that already exists (or the task will add).
[[covered_by]]
ac = "AC-1"
test = "tests/test_health.py"

# A browser/acceptance check declared for the release pass.
[[check]]
ac = "AC-2"
kind = "exists"
selector = "[data-testid='health']"
viewport = "both"

# A non-UI AC that cannot be checked in the browser.
[[not_applicable]]
ac = "AC-3"
note = "deployment configuration; checked by the live gate"
```

`covered_by` names a real test path; the run validates it exists. `check`
kinds include `exists`, `absent`, `count`, `min_count`, `text`, `value_set`,
`route_request`, `console_errors`, `click`, `wait_for`, `select`, `no_match`,
`location_denied`, `geo_step`. The app-specific acceptance driver may add
more; read the factory's `docs/` before inventing one.

For a live-only AC, add `live.toml`:

```toml
[target]
kind = "remote"
url = "https://<your-deployment>/"

[[check]]
ac = "AC-3"
kind = "exists"
selector = "#app"
viewport = "mobile"
note = "the public deployment serves the built app"
```

Live checks are proven by `hq accept --live` (or the repo's live target), which
writes `acceptance-live.md`. Never mark a live-only AC `not_applicable`.

## A6 Run the readiness checklist

Do not run the queue until every line is true. This is the strict gate.

- [ ] `hq --version` matches the pinned tag.
- [ ] `git status` is clean.
- [ ] `swarm.yaml` names the real specs dir, scope, gates and e2e.
- [ ] Every gate in `swarm.yaml` exits 0 on the untouched repo.
- [ ] `hq preflight` is green with a real `.env`; the model/tool probe passes.
- [ ] `.env` is gitignored; `.env.example` is key-free.
- [ ] `AGENTS.md` exists and names the swarm-only rule.
- [ ] The first spec has `spec.md`, `plan.md`, `tasks.md`.
- [ ] Every AC has a `covered_by`, `check`, `live` or `not_applicable` entry.
- [ ] `hq spec-check --strict` is green.
- [ ] The first task is one small, observable behavior with exact paths.
- [ ] You know how to stop the queue and where the run traces go.

```bash
hq spec-check --strict
git status --short       # must be empty
```

## A7 First run

One task, foreground, with a human watching:

```bash
hq run --spec 001 --task T1 --single
```

Read the evidence, not the chat:

- `runs_dir/<run>/run.json` — status, gate exit codes, changed files, usage.
- `runs_dir/<run>/human_log.txt` — why it stopped, in plain text.
- `hq report` — the ledger across runs.

A green task is committed and pushed by the harness. Mark `[x]` **after** the
green record, then write the next task.

If it is red:

1. Read the typed reason and the failing gate.
2. Decide whether the spec, the brief, a gate or the environment was wrong.
3. Amend the spec/brief (or fix the environment). Do **not** hand-edit the
   product code.
4. Re-run the same task.

`needs_human` is a hand-off, not a failure of the agent. Bring the run dir and
the question back to the human.

## A8 After the first slice

- Keep the queue small: one spec in flight, one task at a time.
- Add gates as the product grows (types, lint, unit, e2e).
- Add an e2e spec for every riskiest UI behavior; name it in the task brief.
- Add a `live.toml` only when the AC needs the real deployment/provider/phone.
- Run `hq accept --strict` before a release; `hq accept --live` for live ACs.
- Record a changelog or release note in the same change as the behavior.

---

# B. Existing codebase

## B0 Baseline before you add the swarm

1. Run the commands you intend to use as gates on the current tree. If any is
   red, fix it **before** the queue or choose a smaller gate set.
2. Write down the repo shape: specs dir, source roots, tests, e2e root, which
   generator/build system owns `dist/`, and whether a database is required.
3. Add the contract (`swarm.yaml`) with the **real** paths and gates.
4. Add `.env` and `.env.example`; run `hq preflight`.
5. Copy `templates/AGENTS.product.md` to `AGENTS.md` and fill it in.

## B1 Pick the first task

Use a **small behavior with an existing test seam**, not a refactor:

- a bug with a failing test;
- a new field on an existing endpoint;
- one UI state with a screenshot or e2e check;
- a copy/metadata change with a test.

Do not start with "rewrite the auth layer" or "upgrade the framework". The
first task proves the loop and the evidence, not the architecture.

## B2 Keep the existing harness working

- Keep the repo's existing CI and deploy; the factory adds a queue, it does not
  replace them.
- Declare the e2e/db drivers only when the target owns them; the packaged
  fallback stays until the target driver has passed one real task.
- If a gate is slow or flaky, fix that before trusting a green task.
- Remove `db:` from `swarm.yaml` if the product has no database lane.

## B3 Migrate one behavior at a time

For each behavior: spec → task → green → `[x]` → next. Do not batch unrelated
ACs into one task. Do not let two agents operate the same repo's queue.

---

# C. Several products, one install

## C0 One CLI, many targets

`hq` is a global CLI; the target is **the directory it runs in**. Each product
keeps its own `swarm.yaml`, `.env`, `.gitignore`, `runs_dir` and venv.

```text
~/.venvs/hq/                 one harness install (and one pinned version)
~/src/product-a/             swarm.yaml + .env + specs/ + app venv
~/src/product-b/             swarm.yaml + .env + specs/ + app venv
```

- Run `hq` from the product directory; never from a shared parent.
- Never point two products at one `.env` or one `python.venv`.
- One queue per repo. Two queues in one repo race on the same worktree.
- Pin the harness per product in its docs/`requirements` (or at least record
  the tag); upgrading one product is a decision, not a global surprise.
- `runs_dir` is product-local and gitignored. Back up nothing from it; the
  ledger is reproducible from git + specs.

## C1 Shared standards, local contracts

Put the shared rules in each product's `AGENTS.md` (or a small shared doc) and
the product-specific paths/gates in `swarm.yaml`. The factory core is
target-agnostic; the product owns its build system.

---

# The contract reference (`swarm.yaml`)

| Key | What it decides |
| --- | --- |
| `specs_dir` | Where `spec.md`/`plan.md`/`tasks.md` live (e.g. `specs/product`). |
| `scope` | The **only** paths the coder may write. Prefixes end in `/`; exact files are allowed. |
| `gates` | Commands whose recorded exit codes prove green. |
| `gate_map` | Optional: which gates a changed path selects. Unmapped paths select all gates. |
| `e2e.command` | The browser suite the harness runs when a task names an e2e spec. |
| `e2e.specs` | The e2e root/prefix the briefs name (e.g. `frontend/e2e`). |
| `drivers` | Optional target-owned commands: `e2e`, `acceptance`, `smoke`, `db` (JSON protocol). |
| `risk` | Measurement only: profile + path classes for cost/escape telemetry. |
| `runs_dir` | Where run traces (`run.json`, `human_log.txt`, events) go. Gitignore it. |
| `db.script` | Optional target DB lifecycle (`env|up|down|status|migrate`). |
| `python.venv` | The **product's** venv; the gates use it. |
| `lock_dir` | Optional: the directory whose lockfile must stay in sync. |
| `design` | Optional Figma lane: provider, transport, file key, allowlisted nodes, cache dir. |

`hq preflight` validates keys, model ids and fallbacks. `python -m swarm.contract`
prints the resolved contract when a path behaves unexpectedly.

# The spec kit

| File | Purpose |
| --- | --- |
| `spec.md` | What/why, scope, non-goals, ACs (`AC-1`, …). |
| `plan.md` | Approach, ordered steps, expected files, risks. |
| `tasks.md` | The queue: one unchecked `T<n> (AC-…)` line per task. |
| `acceptance.toml` | Per-AC oracles: `covered_by`, `check`, `not_applicable`. |
| `live.toml` | Optional live target/checks; proved by `hq accept --live`. |

The task grammar is exact:

```markdown
- [ ] T1 (AC-1): brief text
```

The brief is everything after the colon and must be self-contained. Indented
notes below the line are fine but do not replace the brief. The parser skips
`[x]`; mark it only after the green record.

# Operating the queue

| Command | Use |
| --- | --- |
| `hq run --spec <spec> --task <T> --single` | One task, foreground, with a human watching. |
| `hq run` | Resume the queue from the checkpoint. |
| `hq run --resume --single` | Retry the checkpoint task only. |
| `hq run --replan` | Ignore a cached plan after editing the spec. |
| `hq run --no-commit` | Do not commit/push a green task (review first). |
| `hq run --verify-only` | Audit the existing delta without reimplementing. |
| `hq up` / `hq stop` / `hq dash` | Background queue + dashboard. |
| `hq report` | The ledger: green, manual, rescue, cost. |
| `hq spec-check --strict` | Every AC/task names an oracle. |
| `hq accept --strict` | Browser/spec acceptance; appends fix tasks. |
| `hq accept --live` | Declared live gate; needs a current PASS report. |
| `hq verify-flake` | Run changed tests twice; flag a flaky test. |

Budget knobs live in `.env` (`SWARM_MAX_COST_PER_TASK`, `SWARM_MAX_RUNTIME_SECONDS`,
`SWARM_TASK_WALL_BUDGET`, …). A run that stops on `budget_exhausted` has spent
the cap; the delta may be kept for a resume, but do not treat it as green.

# What "green" actually means

1. The implementer changed only `scope` paths.
2. The verifier read the brief, ACs, plan and full delta and did not block.
3. The auditor saw the recorded gate evidence and the declared oracle.
4. QA ran every `gates` command at the final delta; all exit 0.
5. The e2e suite ran when the brief named an e2e spec.
6. The harness committed and pushed the task.

If any of those is missing, the run is not green — even if the model says
"done".

# The first-week anti-patterns

| Symptom | Cause | Fix |
| --- | --- | --- |
| The app freezes after a route/tap | A live payload field is null and an unguarded read throws; the fixture suite never returns null. | Add a `weather: null`-style regression test and a spec AC; do not hotfix by hand. |
| A task is green but the UI is blank | The oracle is a fixture-only test or a selector that matches a hidden node. | Add a browser check + screenshot; make the AC observable. |
| The reviewer blocks a green task | A cheap model on a judgement role. | Use a reasoning auditor; read `docs/model-usage.md`. |
| The queue needs five rounds and still fails | The brief is ambiguous or too large. | Split the task; name exact files and the observable result. |
| The queue spends the budget | A tool loop, a huge read, or a bad model/fallback. | Check `run.json` usage; tighten the brief; use the read/budget guards. |
| A live AC is "not applicable" | The strict stand cannot reach the deployment. | Declare `live.toml`; run `hq accept --live`; never fake it. |
| Two products fight over a venv | Shared `.env`/venv. | One repo, one env, one queue. |
| A green task is not in git | Dirty tree, out-of-scope write, or `--no-commit`. | Read `run.json.changed_files`; commit only the green delta. |

# Dry-run proof

The guide was exercised on a throwaway repo. The exact commands and observed
output are in [`adoption-dry-run.md`](adoption-dry-run.md). It proves install →
`hq init` → contract → first spec → `hq spec-check --strict` → `hq preflight`
diagnostics; it does not spend model tokens on a green task.

# Where to go next

- [`install.md`](install.md) — package install, upgrade, troubleshooting.
- [`setup.md`](setup.md) — model profiles, local/free/paid, preflight.
- [`how-it-works.md`](how-it-works.md) — roles, phases, the invariant.
- [`queue.md`](queue.md) — task grammar, resume, spec order.
- [`drivers.md`](drivers.md) — target-owned e2e/acceptance/smoke/db.
- [`run-guards.md`](run-guards.md) — every deterministic stop.
- [`model-usage.md`](model-usage.md) — which model each role needs.
- [`usage-and-budgets.md`](usage-and-budgets.md) — tokens, cost, caps.
- [`unattended.md`](unattended.md) — overnight runs and supervision.
- [`risk-classes.md`](risk-classes.md) — the risk label and escape rate.
- [`../templates/AGENTS.product.md`](../templates/AGENTS.product.md) — the
  copyable outer-agent hand-off.
