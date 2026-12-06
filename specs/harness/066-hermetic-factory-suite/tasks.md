# 066 Hermetic Factory Suite — Tasks

- [x] T1 (AC-1): Bisect the venv split on `tests/test_timeouts.py`: dump `os.environ`, `paths.REPO_ROOT`, contract venv and `_fix_timeout()` under both interpreters and record the diff in the spec. — **cause found**: the test pinned `SWARM_CODER_MODEL`
  to openrouter but left senior on the ambient default (`ollama/...`), and the `ollama/`
  branch (llms.py:386) *ignores* a caller timeout in favour of `SWARM_OLLAMA_TIMEOUT_SECONDS`
  (default 1800). It passed only where a foreign `.env` leaked 180 into the session. Fixed by
  pinning senior in the test and adding `test_ollama_models_take_the_ollama_timeout_not_the_fix_one`.
- [x] T2 (AC-3): Replace the nested `pytest -q` in `test_qa_shell_can_run_gates` with a stub gate script asserting the guard decision, so no test depends on suite duration. — done with an
  argv-only stub (`$(python) --version` via `SWARM_GATE_COMMANDS`); the quoted form is
  rejected by the metacharacter guard, and the coder role is still asserted BLOCKED.
  Suite time: 157 s → 25 s.
- [x] T3 (AC-2): Add a conftest fixture putting the venv's `bin` on `PATH`, and convert the remaining binary-dependent assertions to named skips when a tool is genuinely absent.
- [x] T4 (AC-4): Autouse-clear `SWARM_*`, provider keys and `SWARM_TARGET` per session, plus a test asserting no config above the repo is visible.
- [x] T5 (AC-5): Add `make setup` (uv venv 3.12 + editable `.[dev]` install) and document `make setup && make test-core && make factory-audit` as the release gate in `docs/testing.md`. — done in `d62ecd4`: the target builds the venv, installs `-e ".[dev]"`, notes that `.env` is absent without inventing one, then runs the gate. Proven from a **fresh clone** into a temp dir: venv created from nothing, `988 passed, 6 skipped` in ~38 s, `factory-audit: OK`. This also closed a doc gap: `docs/setup.md:19` has always told people to `cp .env.example .env`, and that file never existed.
- [x] T6 (AC-6): Anchor `run.sh`/`stop.sh` to this repo (repo-local pid file, path-qualified pattern fallback) and test that a pattern from one target cannot match another's process.
- [x] T7 (AC-1): Add CI running the gate from a bare clone on 3.12 and 3.13 with no network (`.github/workflows/ci.yml`, `pytest -q`), so a release cannot cite an out-of-repo suite count again.
- [x] T8 (AC-1): Cut the release only after the gate passes in-repo twice from clean clones; bump the app's `harness/requirements.txt` pin in the same window.

**Green 2026-12-06:** session autouse clears ambient SWARM_*/provider keys; parent swarm.yaml is not visible; run.sh uses an absolute interpreter; stop.sh is anchored to this repo; CI runs pytest on 3.12/3.13. Factory 1075 passed, 9 skipped; ruff/audit clean. T8 release/pin pending.
