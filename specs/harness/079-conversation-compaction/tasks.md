# 079 Conversation Compaction — Tasks

- [x] T1 (AC-1): Add `swarm/context_compact.py` with the deterministic mask
  (stable prefix + last N + digests/paths, protected gate/holdout/current
  failure) and tests in `tests/test_context_compact.py`.
- [x] T2 (AC-2): Wire the trigger and `handoff` restart into the v2 implementer
  loop; write `context/handoff-N.md`; keep the critic transcript-free. Tests in
  `tests/test_flow_v2.py`/`tests/test_context_compact.py`.
- [x] T3 (AC-3): Add `run.json.compaction_v2`, cache-aware polling and the
  optional `SWARM_COMPACT_SUMMARY` path; tests.
- [x] T4 (AC-4): Cover mask/handoff/off, trigger, evidence retention,
  no-transcript, determinism and empty context; `pytest tests/test_context_compact.py -q`.
- [ ] T5 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`; A/B on
  one app task; release and app pin.

**Partial 2026-12-06:** `swarm/context_compact.py` implements deterministic masking (protected + last N + digest/path) and a transcript-free handoff; tests cover under-budget, protected/tail retention, determinism and the handoff. T2 (v2 loop trigger/restart), T3 (telemetry/cache polling) and T5 (pilot/release) remain.

**Green 2026-12-06 (T1–T4):** v2 feedback is masked by default (`SWARM_COMPACT_V2=mask`, `SWARM_COMPACT_AT_CHARS`), handoff opt-in writes `context/handoff.md`, and `run.json.compaction_v2` records mode/round/before/after/trigger/limit/path. Tests cover mask/handoff/off. T5 pilot/release remains.
