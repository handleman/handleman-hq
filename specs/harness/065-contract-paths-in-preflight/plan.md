# 065 Contract Paths in Preflight and Make — Plan

## Approach

Two small fixes with one shared lesson: a gate must resolve its subject through the
contract, or say clearly that it did not run.

1. **`database_note()`** already lives in a module that imports the contract in three
   places (`preflight.py:539,585,663`). Load it the same way and use `db.script`;
   drop the `REPO_ROOT / "swarm"` literal. Absent script → name the configured path.
2. **`Makefile:5` is `PY ?= python`**, which is 2.7 in a non-login shell here. Point
   the default at an interpreter that exists (`python3`), and have the audit target
   prove it can import `swarm` before pretending to have run.
3. **A grep guard** so the class of bug cannot come back: extend the 048 T10
   core-agnostic check to fail on target-shaped path literals in `src/swarm/`
   outside the driver fixtures that legitimately carry corpus data.

## Risks / Open questions

- **Users with no contract.** `contract.load()` has defaults; keep the informational
  line non-fatal exactly as today — 063's rule is that this line never fails a run.
- **`PY ?=` is overridable.** Targets that export `PY` keep working; the change is a
  default, not a requirement.
- **Which interpreter is correct?** The factory has no venv of its own (the app keeps
  `harness/.venv`). Decide: document `make factory-audit PY=<venv>/bin/python` as the
  supported form, or auto-prefer `.venv/bin/python` when it exists.
