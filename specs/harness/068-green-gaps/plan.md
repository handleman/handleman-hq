# 068 Green Gaps — Plan

1. **CLI end-to-end.** Add `tests/test_cli_e2e.py`: run
   `python -m swarm.cli` as a subprocess with `PYTHONPATH=src` and a temp
   `SWARM_TARGET`. Cover `run --help`, `preflight --help`, `accept --help`,
   `spec-check --spec <tmp-spec>`, and `verify-flake --run "true"`. The point is
   the verb/option contract, not a paid model call.
2. **Live freshness.** Extend `drivers/acceptance.live_report_problems`:
   parse `Generated:`/`Commit:`; fail when the age exceeds the env cap; when a
   commit is recorded, require `git merge-base --is-ancestor` and an empty
   `git diff --name-only <commit>..HEAD -- <contract scope>`. Add
   `Commit: <sha>` to the app's `harness/live_acceptance.py` report.
3. **Rescue rate.** In `report.py`, print
   `operator-rescue: <manual>/<total> (<pct>%)` next to the existing reason
   groups. Keep `--fail-on-manual` semantics.
4. **Path-aware delta guard.** Canonicalise brief e2e paths against the
   contract (`e2e_root` + `e2e_dir`) in `guards.delta_record`, including replay
   `expected` paths; add the 007 T9 false-red as a regression test.
5. **Verify/release.** Factory suite, ruff and `factory-audit`; bump/pin after
   the 007 pilot finishes, not while it is running.

## Risks

- Age alone cannot see a source change; the optional `Commit:` line closes
  that, but old reports without it fall back to age.
- The CLI subprocess tests must import the working tree (`PYTHONPATH=src`), or
  they would test the installed wheel — the same trap 065 fixed for pytest.
