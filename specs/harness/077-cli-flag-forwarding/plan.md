# 077 CLI Flag Forwarding — Plan

1. **Reproduce.** In a throwaway repo, run `hq preflight --offline`,
   `--probe` and `--probe-tools`; record the parent `unrecognized arguments`
   error. Confirm `python -m swarm.preflight --probe-tools` reaches the child.
2. **Dispatch before argparse.** In `src/swarm/cli.py`, detect the forwarding
   verbs from `argv[0]` and call `_forward("<module>", argv[1:], target=cwd)`
   before `parser.parse_args` — the same pattern already used for `run`,
   `accept` and `verify-flake`. Keep `init`, `up`, `stop`, `dash`, `--version`
   and the top-level help in the parser.
3. **Help routing.** `hq <verb> --help` must reach the child (the child prints
   its own usage); `hq --help` must stay the command list. Add a test for both.
4. **Unknown flags.** A flag the child rejects must produce the child's error
   and exit code, not the parent's. Add a test with a fake/real child flag.
5. **Tests.** Extend `tests/test_cli.py` (or the existing CLI test module) with
   a subprocess/monkeypatched `_forward`: preflight flags, run/bench
   forwarding, help paths, unknown flag. No provider call.
6. **Docs.** After release, replace the adoption guide's
   `python -m swarm.preflight --probe-tools` workaround with
   `hq preflight --probe-tools`; keep the dry-run finding as historical.

## Risks

- Moving dispatch before argparse can break `hq --version` or top-level help if
  the verb detection is too broad; test those paths first.
- `hq run --help` is already special-cased; preserve its child help.
- A child module that exits without printing usage would hide a typo; assert
  the child's error text, not just a non-zero exit.
