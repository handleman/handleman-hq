# 063 Harness History Relocation — Spec

Status: approved (2026-11-28); closes 048 T13 and carries the two items it left open.

## What / Why

The app repo kept 37 harness specs plus a roadmap under `specs/harness/` after the
harness itself was published. That directory name is **the factory's live queue
input** (`swarm.yaml: specs_dir: specs/harness`, `harness_specs: []`), so the same
path means two opposite things in the two repos: a graveyard there, a todo list
here. An operator following the app repo's own instructions would have been
writing harness specs into the wrong repository — and anything with an unchecked
`T<n>` line landing in `specs/harness/` becomes real queue work.

Move the record to where the work happened, with the commits that produced it, so
the `009 → 054` sequence stays auditable instead of becoming a folder of files.

## Scope
- In scope: import `009`–`054` into `specs/archive/` preserving history; fold the
  source roadmap's build order into `specs/harness/ROADMAP.md` as a history
  section; reconcile 038/048 task boxes against the two trees with evidence;
  delete the folder from the app repo and rewrite every pointer to it; make the
  app repo declare the harness version it actually runs.
- Non-goals: renumbering; rewriting app-repo history; any change to harness
  behaviour; importing run traces or design caches.

## Acceptance Criteria

- [ ] AC-1: `specs/archive/` holds all 37 imported specs and each keeps the
      commits that created it — `git log --oneline -- specs/archive/<dir>` is
      non-empty for every one.
- [ ] AC-2: The queue cannot reach the archive: `specs_dir` still resolves to
      `specs/harness`, every spec there is `055`+, and no imported file appears in
      the todo list.
- [ ] AC-3: `specs/harness/ROADMAP.md` carries exactly one history section for
      009–054, no second roadmap file survives anywhere, and where the two sources
      disagreed the factory's newer status won.
- [ ] AC-4: No imported spec carries an unchecked box that is actually satisfied,
      and none carries a ticked box without recorded evidence.
- [ ] AC-5: The app repo has no `specs/harness/`, and no file in it instructs an
      agent to write harness specs to that path.
- [ ] AC-6: The app repo states its harness pin as data, not prose, and a command
      proves the installed version matches it.

## Not queued (app-repo work the factory crew cannot do)

- **048 T1 — `git tag pre-split` was never created.** Verified: no such tag exists
  in the app repo. Tagging anything now would assert a tree state that no longer
  exists, so it is recorded as unrecoverable rather than faked.
- **048 T11 residual** — `smoke`, `acceptance`, `visual` and the bench corpus stay
  packaged. That is the decision 056 recorded, tracked in `ROADMAP.md` § v0.4.
