# 066 Hermetic Factory Test Suite — Spec

Status: approved (2026-11-28); discovered while implementing 065, when the factory's
own gate was run for what appears to be the first time in this repo.

## What / Why

`handleman-hq` had **no `.venv`** until 2026-11-28, even though its contract declares
`python: venv: .venv`. Combined with `Makefile:5` (`PY ?= python`, which resolves to
Python 2.7 in a non-login shell), `make test`, `make test-core`, `make factory-audit`
and `make swarm-preflight` could not run in this repo at all. Every release note since
v0.2.x reports suite numbers produced elsewhere — the changelog says *"833 passed, 8
skipped in `/tmp/hq-src3`"*. The gate that ships the package has never been the gate in
the package's own repo.

Once a real `.venv` existed, the same tests started disagreeing with themselves:

| | app `harness/.venv` | factory `.venv` |
| --- | --- | --- |
| source imported | `src/swarm/llms.py` | `src/swarm/llms.py` |
| litellm / crewai / pytest | 1.105.3 / 1.15.45 / 9.2.0 | identical |
| `tests/test_timeouts.py` | **4 passed** | **1 failed** |
| full core suite duration | 23 s | 157 s |

Identical code, identical dependency versions, two verdicts. Two mechanisms showed up:

- `test_qa_shell_can_run_gates` spawns a **nested `pytest -q`** and asserts it returns
  inside the guard's 120 s wall clock. It is a throughput benchmark wearing a test's
  clothes: it passes at 23 s and fails at 157 s.
- `test_shell_allows_extended_readonly` shells out to `ruff`, so it needs the venv's
  `bin` on `PATH`. Without it the assertion fails for an environmental reason.

Also found while fixing the scripts: `stop.sh` falls back to
`pkill -f "swarm\.flow"` — a **machine-wide** pattern. `make stop` in one repo can kill
another repo's pilot. The pilot is per-target, so the stop must be too.

A release whose test gate depends on which venv invoked it, what `PATH` contained, and
how fast the rest of the suite ran is not a gate. This spec makes it one.

## Scope
- In scope: determinism of the factory suite across clean environments; the two named
  tests; a documented, reproducible release gate; repo-scoped process control.
- Non-goals: changing harness behaviour, coverage targets, or making the suite faster
  for its own sake.

## Acceptance Criteria

- [x] AC-1: `make test-core` produces the **same** pass/fail set in two independently
      created venvs from the same commit, with no `PATH` additions and no ambient
      `SWARM_*` variables. Measured 2026-11-28: `988 passed, 6 skipped` in ~25 s in
      both `.venv` and the app's `harness/.venv`, from the same shell, no `PATH` edits.
- [x] AC-2: No test depends on a binary that is not guaranteed present. Either the
      dependency is satisfied through the venv, or the test skips with a named reason —
      never a silent pass/fail flip.
- [x] AC-3: No test runs the suite under a wall-clock guard. The shell-guard
      behaviour is asserted on the allowlist decision, not on real nested-pytest timing.
- [x] AC-4: The suite is hermetic w.r.t. configuration: it cannot read a `.env` or
      model vars from outside the repo under test, and a test asserts that invariant.
- [x] AC-5: A `make setup` target creates the `.venv` the contract already declares, and
      the documented release gate (`make setup && make test-core && make factory-audit`)
      succeeds from a bare clone.
- [x] AC-6: `run.sh` / `stop.sh` act on this repo's pilot only: the pid file is
      repo-local and any pattern fallback is anchored to the repo path, so one target
      repo cannot stop another's run.
