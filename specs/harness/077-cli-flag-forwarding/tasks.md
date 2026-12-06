# 077 CLI Flag Forwarding — Tasks

- [ ] T1 (AC-1, AC-3): Dispatch the forwarding verbs before the parent
  argparse in `src/swarm/cli.py`; cover `preflight --offline/--probe/
  --probe-tools`, `run` and `bench`. Tests in `tests/test_cli.py`.
- [ ] T2 (AC-2): Preserve `hq --version`, `hq --help` and `hq <verb> --help`;
  add the help-path tests in `tests/test_cli.py`.
- [ ] T3 (AC-3, AC-4): Make an unknown flag fail in the child with the child's
  usage; add the no-provider test in `tests/test_cli.py`.
- [ ] T4 (AC-5): Run `pytest -q`, `ruff check .`, `make factory-audit`; update
  the adoption guide/dry-run workaround and release.
