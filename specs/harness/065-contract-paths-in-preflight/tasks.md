# 065 Contract Paths — Tasks

- [ ] T1 (AC-1): `database_note()` resolves the script from `contract.load().db.script`; delete the `REPO_ROOT / "swarm" / "db.sh"` literal at `preflight.py:729`.
- [ ] T2 (AC-2): Report the configured script's real status, and on a missing file print the configured path so the operator can see what was looked for.
- [ ] T3 (AC-3): Unit tests for contract-declared-present and contract-declared-absent, with the app-shaped default unreachable.
- [ ] T4 (AC-4): Point `Makefile:5` `PY` at an interpreter that exists in a non-login shell and have `factory-audit` fail loudly if it cannot import `swarm`.
- [ ] T5 (AC-5): Prove it from `/bin/sh -c 'cd <repo> && make factory-audit'` and add that invocation to the docs so the gate is reproducible.
- [ ] T6 (AC-6): Extend the 048 T10 core-agnostic grep test to forbid target path literals in `src/swarm/` outside `swarm.drivers` fixtures.
- [ ] T7 (AC-1): Release the version and bump the app's `harness/requirements.txt` pin.
