# 076 Deterministic Localization and Repo Map — Tasks

- [ ] T1 (AC-1): Add `src/swarm/localize.py` for pytest/stack/tsc diagnostics;
  tests in `tests/test_localize.py`.
- [ ] T2 (AC-2): Add `src/swarm/repomap.py` for Python/TS symbols and ranking;
  tests in `tests/test_repomap.py`.
- [ ] T3 (AC-3): Inject the localization/map block into the implementer prompt
  and record `run.json.localization`; tests in `tests/test_prompts.py`.
- [ ] T4 (AC-4): Cover stack/tsc/empty cases; `pytest tests/test_localize.py -q`.
- [ ] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit` and a cost/latency comparison.
