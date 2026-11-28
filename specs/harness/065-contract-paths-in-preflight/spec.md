# 065 Contract Paths in Preflight and Make — Spec

Status: approved (2026-11-28); both found while verifying 063 against the app repo.

## What / Why

This repo's first rule is: *never hardcode a target path in the core; drivers may,
and only through the contract.* Two places break it, and each one makes a gate that
looks like it ran into one that silently did not.

**`preflight.database_note()`** (`src/swarm/preflight.py:727`) does:

```python
script = REPO_ROOT / "swarm" / "db.sh"
if not script.is_file():
    return "database: no swarm/db.sh"
```

The app repo declares `db.script: harness/db.sh` in `swarm.yaml`, and that file
exists. Preflight never looks at it, so every `hq preflight` on the app prints
`database: no swarm/db.sh` — an informational line that has been false for the whole
time the harness has been packaged. An operator reading "no swarm/db.sh" concludes
there is no db script, when the guard the line exists to report on was simply never
run.

**`make factory-audit`** (`Makefile:42`) runs a bare `python -m swarm.factory_audit`.
In a non-login shell `python` is 2.7 on this machine, so the documented pre-push
gate dies with `No module named swarm`. The only reason 063's import got audited is
that the venv interpreter was invoked by hand. A gate that silently never runs is
worse than no gate: it teaches people to trust a green they did not earn.

## Scope
- In scope: reading the contract for the db script path; a non-ambiguous interpreter
  for the make surface; a test each so neither regresses.
- Non-goals: changing what the db check does, or restructuring the Makefile.

## Acceptance Criteria

- [x] AC-1: `database_note()` resolves the script from the loaded contract
      (`db.script`), with no literal `swarm/` path in `src/swarm/preflight.py`.
- [x] AC-2: On a target whose contract declares `harness/db.sh`, preflight reports
      that script's real status; a missing script names the **configured** path, not
      a hardcoded one.
- [x] AC-3: A unit test covers both: contract-declared present, and
      contract-declared absent — with the app-shaped default no longer reachable.
- [x] AC-4: `make factory-audit` and every python-calling target resolve one
      interpreter variable that works in a non-login shell, and fail with a clear
      message when that interpreter cannot import `swarm`.
- [x] AC-5: `make factory-audit` passes from a bare `/bin/sh -c 'cd repo && make
      factory-audit'` — i.e. proven without a login shell's PATH. (Was blocked on a
      missing `.venv`, which `swarm.yaml: python.venv` already declared; created on
      3.12 — 3.13 fails to build because `lancedb` needs a Rust target this machine
      lacks.)
- [ ] AC-6: A grep test forbids the literals `app/`, `frontend/`, `swarm/`,
      `harness/` as paths in `src/swarm/` outside `swarm.drivers` fixtures, extending
      048 T10's core-agnostic check so this class of bug cannot return.
