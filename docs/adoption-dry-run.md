# Adoption dry-run — 2026-12-06

This is the transcript of following [`adopting.md`](adopting.md) on a throwaway
repo. It proves the **setup/readiness** half of the guide on a clean machine
state. It deliberately does **not** spend model tokens on a green queue task;
the queue/evidence half is covered by the factory's own tests and the app's
run history.

- Package: `handleman-hq` **v0.9.5**, `hq 0.9.5`
- Host: macOS, Python 3.12
- Repo: `/private/var/folders/…/opencode/adoption-smoke` (temporary, deleted
  after the run)
- Product skeleton: one `health()` function + one passing pytest gate. No
  server, no UI, no database.

## 1. Install and init

```console
$ hq --version
hq 0.9.5

$ hq init
wrote …/adoption-smoke/swarm.yaml
```

`hq init` writes a starter contract only. It does not scaffold the app, the
venv, the specs or `.env`; the guide edits the contract and creates the rest.
The starter assumed `src/`, pytest/ruff, `npm run test:e2e`, `scripts/db.sh`
and `.venv`; the smoke replaced it with the real shape:

```yaml
specs_dir: specs/product
scope: [app/, tests/, pyproject.toml]
gates: [.venv/bin/python -m pytest -q]
python:
  venv: .venv
runs_dir: .hq/runs
```

## 2. First gate

```console
$ .venv/bin/python -m pytest -q
.                                                                        [100%]
1 passed in 0.00s
```

The gate was green **before** the queue. This is the baseline the guide asks
for: a red gate is not a gate.

## 3. First spec and oracle

Created `specs/product/001-first-slice/` with `spec.md`, `plan.md`,
`tasks.md` and `acceptance.toml` (AC-1 → `tests/test_health.py`). The task line:

```markdown
- [ ] T1 (AC-1): Implement `health()` in `app/__init__.py` and cover it in `tests/test_health.py`; it returns exactly `{"status": "ok"}`.
```

## 4. Readiness

```console
$ hq spec-check --strict
spec-check: 0 error(s), 0 warning(s) — ready
```

An AC with no oracle fails this check; `covered_by`/`check`/`live`/
`not_applicable` are the only ways to satisfy it.

## 5. Preflight

```console
$ hq preflight
SWARM_PLANNER_MODEL      <missing>                                                  -
SWARM_CODER_MODEL        <missing>                                                  -
…
database: not configured (swarm.yaml db.script)
preflight OK
```

Two findings from the dry-run:

1. **A green preflight with an empty `.env` is not a model guarantee.** The
   smoke had no keys and no model ids; preflight still returned OK because the
   contract parsed and nothing was configured to validate. The readiness
   checklist therefore requires a real `.env`, not just a green command.
2. **The v0.9.5 `hq` CLI does not forward flags to `preflight`.**
   `hq preflight --probe-tools` exits with `unrecognized arguments`. The
   deeper probe works through the module and the harness interpreter:

   ```console
   $ python -m swarm.preflight --probe-tools
   …
   preflight OK
   ```

   The guide uses `hq preflight` plus the module form for the probe.

## 6. Ledger

```console
$ hq report
runs: 0   green: 0
cost/green: mean $0.0000  median $0.0000  total $0.0000
fix-round rate: 0%   duration p50 0s  p90 0s
```

A new repo has no ledger; a green task adds one. This is the expected empty
state before the first run.

## 7. Link check

A relative-link check over `README.md`, `docs/adopting.md`, `docs/install.md`
and `templates/AGENTS.product.md` reported one missing link before this file
existed (`adoption-dry-run.md`). After creating it: **0 broken links**.

## What this dry-run did not prove

- A paid model call or a green queue task. That is deliberate; the first real
  task needs the user's own keys and product skeleton.
- Browser/e2e or live acceptance (the smoke has no UI or deployment).
- Multi-product operation (covered as a pattern in the guide, not executed
  here).

The guide's queue/evidence claims come from the factory's own tests and the
comfort-walking-router run history, not from this transcript.
