# 063 Harness History Relocation — Tasks

Operator-executed (cross-repo git surgery); each tick carries its reason per 059.

- [x] T1 (AC-1): `git filter-repo --path specs/harness --path-rename specs/harness:specs/archive` on a `--no-local` clone of the app repo — 148 tracked files, 68 commits on the moved paths, app-repo history untouched.
- [x] T2 (AC-2): merged into this repo on branch `harness-history` with `--allow-unrelated-histories`, proven in a scratch clone first; 38 entries land under `specs/archive/`, outside `specs_dir`.
- [x] T3 (AC-3): build order folded into `specs/harness/ROADMAP.md` as § History 009–054; `specs/archive/ROADMAP.md` deleted; factory status won the three rows where the sources disagreed (042 T3/T4, 048 Phase 2–3, v0.4 items 8–10).
- [x] T4 (AC-4): 038 T1–T6 and 048 T9b/T11/T13/T16 ticked with evidence notes in each `tasks.md`; 048 T1 and T14 left unchecked because they are not true.
- [ ] T5 (AC-5): app repo — delete `specs/harness/`, rewrite `AGENTS.md`, `docs/reference.md`, `.specify/templates/spec-template.md`, `.opencode/agents/architect.md`, and empty `swarm.yaml: harness_specs`.
- [ ] T6 (AC-6): app repo — add `harness/requirements.txt` (`handleman-hq==<version>`) and assert it in `make swarm-test`.

## Verification gate

```bash
grep -rc '^- \[ \]' specs/harness/*/tasks.md | grep -v ':0$'   # only 063
git log --oneline -1 -- specs/archive/048-multi-repo-split      # history carried
git -C ../spec-driven-learn ls-files specs/harness | wc -l       # 0
```
