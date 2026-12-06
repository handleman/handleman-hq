# 078 E2E Oracle Evidence — Tasks

- [x] T1 (AC-1): Append the current e2e execution (argv, exit, current,
  bounded tail) to `_v2_audit_context` in `src/swarm/flow.py`; tests in
  `tests/test_flow_v2.py`.
- [x] T2 (AC-2, AC-3): Teach `oracle.unsupported_reason` to accept a current
  green e2e record for a `covered_by` browser spec and still block stale/
  missing; keep unit-test paths unchanged. Tests in `tests/test_oracle.py`.
- [x] T3 (AC-4): Add the prompt wording and the current/stale/missing/unit-test
  fixtures; run `pytest tests/test_flow_v2.py tests/test_oracle.py -q`.
- [x] T4 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`; tag and
  release; update the app pin; re-run `047 T1 --verify-only`. Evidence:
  v0.9.7 (`3334dc3`); factory 1065 passed, 9 skipped; ruff clean;
  factory-audit OK; app pin 0.9.7; `/047 T1 --verify-only` green — e2e 40/40,
  auditor PASS, acceptance PASS (commit `4397bf7`).
