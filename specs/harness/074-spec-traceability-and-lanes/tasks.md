# 074 Spec Traceability and Work-Package Lanes — Tasks

- [x] T1 (AC-1): Add D/REQ parsing and trace validation to
  `src/swarm/spec_loader.py`/`readiness.py`; tests in
  `tests/test_readiness.py`/`tests/test_spec_loader.py`.
- [x] T2 (AC-2): Add citation validation and `spec_citation_missing`; tests in
  `tests/test_readiness.py`.
- [x] T3 (AC-3): Add `src/swarm/lanes.py`, `run.json.lane`, `hq status --lanes`
  and `hq trace`; tests in `tests/test_lanes.py`/`tests/test_cli.py`.
- [x] T4 (AC-4): Add `src/swarm/retro.py` and `hq retrospect`; tests in
  `tests/test_retro.py`.
- [x] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`, release/pin and pilot on a product spec.

**Green 2026-12-06:** `swarm/trace.py` parses D/REQ/task/check and citations; `hq trace` renders the chain; `spec-check` enforces it for new (traced) specs and grandfathers old ones. Tests cover valid/broken chains and missing citations. T3–T5 remain.

**Green 2026-12-06:** trace + citations + `hq trace`; lanes + `hq status --lanes` + `run.json.lane`; read-only `hq retrospect`. Factory 1105 passed, 9 skipped; ruff/audit clean. Release v0.9.12.
