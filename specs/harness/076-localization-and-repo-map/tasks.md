# 076 Deterministic Localization and Repo Map — Tasks

- [x] T1 (AC-1): Add `src/swarm/localize.py` for pytest/stack/tsc diagnostics;
  tests in `tests/test_localize.py`.
- [x] T2 (AC-2): Add `src/swarm/repomap.py` for Python/TS symbols and ranking;
  tests in `tests/test_repomap.py`.
- [x] T3 (AC-3): Inject the localization/map block into the implementer prompt
  and record `run.json.localization`; tests in `tests/test_prompts.py`.
- [x] T4 (AC-4): Cover stack/tsc/empty cases; `pytest tests/test_localize.py -q`.
- [x] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit` and a cost/latency comparison.

**Green 2026-12-06:** `swarm/localize.py` parses pytest/stack/tsc evidence; `swarm/repomap.py` builds a bounded Python/TS symbol/import map ranked by the brief; the implementer prompt always adds localized failure evidence and adds the repo map behind `SWARM_REPOMAP=1`; `hq localize`/`hq repomap` expose them. Factory 1114 passed, 9 skipped; ruff/audit clean. Release v0.9.13.
