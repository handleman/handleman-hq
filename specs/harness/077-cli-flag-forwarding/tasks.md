# 077 CLI Flag Forwarding — Tasks

- [x] T1 (AC-1, AC-3): Dispatch the forwarding verbs before the parent
  argparse in `src/swarm/cli.py`; cover `preflight --offline/--probe/
  --probe-tools`, `run` and `bench`. Tests in `tests/test_cli.py`.
- [x] T2 (AC-2): Preserve `hq --version`, `hq --help` and `hq <verb> --help`;
  add the help-path tests in `tests/test_cli.py`.
- [x] T3 (AC-3, AC-4): Make an unknown flag fail in the child with the child's
  usage; add the no-provider test in `tests/test_cli.py`.
- [x] T4 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`; update
  the adoption guide/dry-run workaround and release.

**Green 2026-12-06:** forwarding verbs dispatch before argparse; `hq preflight --offline/--probe/--probe-tools`, `run`, `bench`, `spec-check`, `report`, `accept` and `figma/design` reach the child; child help and unknown flags stay in the child. v0.9.8; factory 1069 passed; ruff/audit clean.
