# 072 Measured Model Routing — Tasks

- [ ] T1 (AC-1): Add `swarm/routing.py` with deterministic history parsing and
  the profile × model table; tests in `tests/test_routing.py`.
- [ ] T2 (AC-2): Implement cold-start/epsilon/price guards and wire the chosen
  implementer model through `crew.py`/`flow.py`; tests in
  `tests/test_routing.py`/`tests/test_flow_v2.py`.
- [ ] T3 (AC-3): Add `hq route --explain` and `run.json.routing`; tests in
  `tests/test_cli.py`/`tests/test_routing.py`.
- [ ] T4 (AC-4): Cover zero-green, missing price, cold start and exploration;
  run `pytest tests/test_routing.py -q`.
- [ ] T5 (AC-5): Run `pytest -q`, `ruff check .` and `make factory-audit`, then release/pin.
