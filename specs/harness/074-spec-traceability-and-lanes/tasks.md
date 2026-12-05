# 074 Spec Traceability and Work-Package Lanes — Tasks

- [ ] T1 (AC-1): Add D/REQ parsing and trace validation to
  `src/swarm/spec_loader.py`/`readiness.py`; tests in
  `tests/test_readiness.py`/`tests/test_spec_loader.py`.
- [ ] T2 (AC-2): Add citation validation and `spec_citation_missing`; tests in
  `tests/test_readiness.py`.
- [ ] T3 (AC-3): Add `src/swarm/lanes.py`, `run.json.lane`, `hq status --lanes`
  and `hq trace`; tests in `tests/test_lanes.py`/`tests/test_cli.py`.
- [ ] T4 (AC-4): Add `src/swarm/retro.py` and `hq retrospect`; tests in
  `tests/test_retro.py`.
- [ ] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`, release/pin and pilot on a product spec.
