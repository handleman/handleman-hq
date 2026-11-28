# 066 Hermetic Factory Suite — Plan

## Approach

Make the suite stateless before making it faster. The 23 s vs 157 s split is the
symptom; the cause is that tests read the world around them.

1. **Bisect the split verdict first.** Same source, same dep versions, different
   result on `tests/test_timeouts.py`. Dump `os.environ`, `paths.REPO_ROOT`,
   `contract.current().python_venv` and `llms._fix_timeout()` inside both venvs and
   diff. Until that is understood, any "fix" to the two named tests is a guess.
2. **Kill the nested-suite test.** `test_qa_shell_can_run_gates` should assert the
   guard's *decision* on a stub command (a script that records argv and exits), not
   that a real `pytest -q` finishes inside 120 s.
3. **Make PATH explicit.** `ruff` ships in the `dev` extra, so a conftest fixture
   prepends `Path(sys.executable).parent` to `PATH` for the session. Anything still
   missing skips with a named reason instead of failing.
4. **Seal the environment.** A session autouse fixture clears `SWARM_*`, provider keys
   and `SWARM_TARGET` from `os.environ`, then the repo's own defaults apply. Add a test
   that asserts the suite cannot see a `.env` above the repo.
5. **One reproducible gate.** `make setup` creates the `.venv` the contract already
   names; the release note format gains "gate run in-repo: yes/no".
6. **Repo-scoped process control.** Anchor the pilot pid file and the pattern fallback to
   the repo path so `make stop` in one repo cannot kill another's run.
7. **Prove it in CI.** A workflow running `make setup && make test-core &&
   make factory-audit` on 3.12 and 3.13 from a bare clone is the only thing that stops
   "833 passed in /tmp/hq-src3" from ever being a release argument again.

## Risks / Open questions

- AC-1 may expose a **real bug** in `llms` timeout resolution rather than a test
  problem. That would be the useful outcome, and it should be split into its own spec.
- 157 s for the core suite suggests something else is spawning work (the nested run).
  Expected to fall once AC-3 lands.
- CI needs no secrets: the suite must stay offline (055 AC-7 already requires that).
