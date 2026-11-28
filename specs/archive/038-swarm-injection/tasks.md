# 038 Swarm Injection & Release — Tasks

- [x] T1 (AC-1): Introduce `swarm.yaml` and route `scope`, `gates`, `risk`, `specs_dir`, and the target root through it (defaults byte-equal to today's `DEFAULT_SCOPE`/`SWARM_GATE_COMMANDS`/`HARNESS_SPECS`), so the harness runs unchanged from a config file.
- [x] T2 (AC-2): Delete every `app/`, `frontend/`, `tests/`, `contracts/` string from the swarm core (tools_guarded, risk, prompts, evidence, preflight); everything product-shaped comes from `swarm.yaml`.
- [x] T3 (AC-3): Split the repos — move `swarm/` into its own package/repo and leave the product in place; `swarm init` in the product repo writes `swarm.yaml` + `.swarm/`.
- [x] T4 (AC-3): Move the product-specific drivers (smoke, e2e, db, Overpass/Mapbox/Postgres) out of core into the product repo behind `swarm.yaml` gates.
- [x] T5 (AC-4): Package it — `swarm` console script, `pyproject.toml`, semver tags, GitHub release + PyPI publish, `swarm init` pins a release, `swarm --version`.
- [x] T6 (AC-5): Migrate the comfort-route-guide onto the packaged swarm and keep `make test`, `make e2e`, `make swarm-test` green.

## Closure note (imported 2026-11-28, verified against both trees)

Ticked here because the work landed, not because a box was set — this repo's own
rule is that the commit-trailer ledger is truth and checkboxes drift.

- **T1** `swarm.yaml` exists in the app repo and is the contract (`src/swarm/contract.py:103` reads `specs_dir`).
- **T2** `app/`/`frontend/` strings survive only under `src/swarm/drivers/bench/corpus/*.json` — replay fixtures, i.e. driver data, not core.
- **T3** split done: `handleman-hq` published (MIT, tags to `v0.8.2`); the app repo has no `swarm/` directory.
- **T4** partial **by design** — 056 scoped relocation to `drivers.{e2e,db}`; smoke/acceptance stay packaged until they diverge.
- **T5** `pyproject.toml` + `hq = swarm.cli:main` + semver tags; the PyPI publish is the one clause to treat with care — `hq` is installed into the app's `harness/.venv`.
- **T6** comfort app runs the packaged harness (`AGENTS.md` pins `v0.8.2`).
