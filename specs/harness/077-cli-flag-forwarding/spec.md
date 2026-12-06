# 077 CLI Flag Forwarding — Spec

Status: proposed (2026-12-06); grill before queueing.

## What / Why

The 0.9.6 adoption dry-run found that `hq preflight --probe-tools` exits 2 with
`unrecognized arguments`, while the same flag works as
`python -m swarm.preflight --probe-tools`. The CLI's forwarding verbs declare
`rest = argparse.REMAINDER`, but the parent `parse_args` rejects optionals
after the subcommand before the child ever sees them. The result is a
CLI-contract bug: for a forwarding verb, `hq <verb> --flag` must be equivalent
to `<module> --flag`.

The docs currently work around it by documenting the module form. That
workaround should disappear once the CLI forwards flags.

## Scope

- Dispatch every forwarding verb **before** the parent argparse runs, or use a
  safe `parse_known_args`/append that cannot swallow top-level help:
  `run`, `preflight`, `accept`, `verify-flake`, `bench`, `design`, `figma`.
- Preserve:
  - `hq --version` and `hq` with no arguments;
  - `hq --help` (top-level command list);
  - `hq <verb> --help` (the child module's help);
  - unknown flags fail with the **child's** usage, not a parent
    `unrecognized arguments`.
- Add CLI tests that do not call a provider or run a queue.

## Non-goals

- Changing preflight's checks, budget semantics or model probes.
- A general argparse/plugin framework; only the existing forwarding verbs.
- Removing the guide's module-form note before the fix is released.

## Acceptance Criteria

- [ ] AC-1: `hq preflight --offline`, `--probe` and `--probe-tools` reach
  `swarm.preflight` and the flags take effect; no parent
  `unrecognized arguments`.
- [ ] AC-2: `hq preflight --help` prints the preflight module's help;
  `hq --help` and `hq --version` are unchanged.
- [ ] AC-3: At least `run` and `bench` forward options the same way; an unknown
  flag fails in the child with the child's usage, not in the parent.
- [ ] AC-4: Tests cover the preflight flags, both help paths and an unknown
  flag, without a model call.
- [ ] AC-5: Verification/release: pytest/ruff/audit green; the adoption guide
  and dry-run drop the module-form workaround (or mark it historical).
