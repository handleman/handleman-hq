# 063 Harness History Relocation — Plan

**Approach.** Operator-executed git surgery across two repos. The factory queue
cannot run this: its scope is `src/` + `tests/`, and the work spans another
repository. Per 059, every manual tick below carries its reason.

## Steps

1. Extract from the app repo with
   `git filter-repo --path specs/harness --path-rename specs/harness:specs/archive`
   on a `--no-local` clone, so the app repo's own history is never rewritten. → AC-1
2. Merge the extracted repo in on a branch with `--allow-unrelated-histories`,
   proven first in a scratch clone. → AC-1, AC-2
3. Fold the source roadmap's build order into `specs/harness/ROADMAP.md` with the
   factory's status winning, then remove `specs/archive/ROADMAP.md`. → AC-3
4. Reconcile the 038/048 boxes against both trees with evidence notes, leaving the
   two genuinely open items open. → AC-4
5. App repo: `git rm -r specs/harness`, rewrite the six pointers to it, empty
   `swarm.yaml: harness_specs`. → AC-5
6. App repo: `harness/requirements.txt` as the pin + a version check inside
   `make swarm-test`. → AC-6

## Risks / Open Questions

- **Concurrent writer.** The app repo's own queue is live (spec 045 landed during
  this work). Only one commit touches it, no rebase, nothing pushed.
- **Archive is inert by placement, not by flag.** Nothing marks `specs/archive/`
  read-only; the guarantee is that `specs_dir` points elsewhere. A future change to
  `specs_dir` would expose it — that is AC-2's whole purpose.
- **Imported `kind` sidecars.** Archived specs keep the app repo's 032/034 `kind`
  files. Left as-is: rewriting archived text would falsify the record.
- **No test covers this.** Relocated prose is outside the factory suite; the only
  verification is the grep gate in `tasks.md`.
