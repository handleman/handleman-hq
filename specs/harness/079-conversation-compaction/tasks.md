# 079 Conversation Compaction — Tasks

- [ ] T1 (AC-1): Add `swarm/context_compact.py` with the deterministic mask
  (stable prefix + last N + digests/paths, protected gate/holdout/current
  failure) and tests in `tests/test_context_compact.py`.
- [ ] T2 (AC-2): Wire the trigger and `handoff` restart into the v2 implementer
  loop; write `context/handoff-N.md`; keep the critic transcript-free. Tests in
  `tests/test_flow_v2.py`/`tests/test_context_compact.py`.
- [ ] T3 (AC-3): Add `run.json.compaction_v2`, cache-aware polling and the
  optional `SWARM_COMPACT_SUMMARY` path; tests.
- [ ] T4 (AC-4): Cover mask/handoff/off, trigger, evidence retention,
  no-transcript, determinism and empty context; `pytest tests/test_context_compact.py -q`.
- [ ] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`; A/B on
  one app task; release and app pin.
