# 066 Hermetic Factory Suite — Tasks

- [ ] T1 (AC-1): Bisect the venv split on `tests/test_timeouts.py`: dump `os.environ`, `paths.REPO_ROOT`, contract venv and `_fix_timeout()` under both interpreters and record the diff in the spec.
- [ ] T2 (AC-3): Replace the nested `pytest -q` in `test_qa_shell_can_run_gates` with a stub gate script asserting the guard decision, so no test depends on suite duration.
- [ ] T3 (AC-2): Add a conftest fixture putting the venv's `bin` on `PATH`, and convert the remaining binary-dependent assertions to named skips when a tool is genuinely absent.
- [ ] T4 (AC-4): Autouse-clear `SWARM_*`, provider keys and `SWARM_TARGET` per session, plus a test asserting no config above the repo is visible.
- [ ] T5 (AC-5): Add `make setup` (uv venv 3.12 + editable `.[dev]` install) and document `make setup && make test-core && make factory-audit` as the release gate in `docs/testing.md`.
- [ ] T6 (AC-6): Anchor `run.sh`/`stop.sh` to this repo (repo-local pid file, path-qualified pattern fallback) and test that a pattern from one target cannot match another's process.
- [ ] T7 (AC-1): Add CI running the gate from a bare clone on 3.12 and 3.13 with no network, so a release cannot cite an out-of-repo suite count again.
- [ ] T8 (AC-1): Cut the release only after the gate passes in-repo twice from clean clones; bump the app's `harness/requirements.txt` pin in the same window.
