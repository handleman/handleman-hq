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

- [x] AC-1: `specs/archive/` holds all 37 imported specs and each keeps the
      commits that created it — `git log --oneline -- specs/archive/<dir>` is
      non-empty for every one.
- [x] AC-2: The queue cannot reach the archive: `specs_dir` still resolves to
      `specs/harness`, every spec there is `055`+, and no imported file appears in
      the todo list.
- [x] AC-3: `specs/harness/ROADMAP.md` carries exactly one history section for
      009–054, no second roadmap file survives anywhere, and where the two sources
      disagreed the factory's newer status won.
- [x] AC-4: No imported spec carries an unchecked box that is actually satisfied,
      and none carries a ticked box without recorded evidence.
- [x] AC-5: The app repo has no `specs/harness/`, and no file in it instructs an
      agent to write harness specs to that path.
- [x] AC-6: The app repo states its harness pin as data, not prose, and a command
      proves the installed version matches it.

## Not queued

- **048 T1 — `git tag pre-split` was never created.** Verified: no such tag exists
  in the app repo. Tagging anything now would assert a tree state that no longer
  exists, so it is recorded as unrecoverable rather than faked.
- **048 T11 residual** — `smoke`, `acceptance`, `visual` and the bench corpus stay
  packaged. That is the decision 056 recorded, tracked in `ROADMAP.md` § v0.4.
- **AC-6** — the app repo's version pin. Owned by the app repo; T6 records it.

## The source roadmap's four open items — checked, not carried

The imported roadmap listed four "open follow-ups". Each was checked against the
current trees at import time, and **all four are closed**, so none was carried
into 063 or into a follow-up doc. Rescuing them would have written stale claims
into a living file — which is exactly the failure the source roadmap warns about
("tasks.md checkboxes are intentionally stale; the commit-trailer ledger is the
source of truth").

| Claim in the old roadmap | Evidence it is done |
| --- | --- |
| 040 T25 modal recovery open | `be4894e fix(frontend): choosing a suggestion in StartLocationModal now closes it (040 T25)`; `f57f800` ticked it; the case runs as `geolocation.spec.ts:52` ("a denied permission recovers via a manual suggestion") |
| Acceptance coverage missing for 001/004/005/006/007/008/010/011/014/029/035/036 | 19 of 20 product specs now carry `acceptance.toml`; the only gap is `045-local-saved-routes`, which postdates the roadmap |
| 042 T3/T4 `_visual_phase` is a stub | implemented at `src/swarm/flow.py:2728`, wired at `:4869` |
| QA can report PASS without running the e2e command | 054 T2: a PASS with a required e2e execution missing is `review_unsupported` |
