# 064 Operator Edits Are Not Attributed to the Run — Spec

Status: approved (2026-11-28); discovered while relocating the app repo's harness
history, when a live run undid an operator's uncommitted work.

## What / Why

`_revert_out_of_scope()` (`src/swarm/flow.py:3061`, from 015 AC-10 + 053 AC-3)
runs at save time. It takes `changed` — the **whole dirty tree** from
`git status` — classifies anything outside the contract `scope` or outside the
task's allowlist as a violation, and reverts it, archiving the content into
`<run>/reverted/`.

This is known and intended. The code says so at `flow.py:3079`:

> `# An operator editing the tree during a run is attributed to the run;`
> `# keep their content before reverting it instead of deleting it.`

So the design decision is "if the tree is dirty at save time, the run owns it."
The consequence is what bit us on 2026-11-28: app-repo run
`20261128-180412-39066-335f` (`045-local-saved-routes T7`) reverted seven files the
crew never wrote — `AGENTS.md`, `swarm.yaml`, `Makefile`, `docs/reference.md`,
`.specify/templates/spec-template.md`, `.opencode/agents/architect.md`,
`harness/requirements.txt` — **and** reset the index, undoing a staged
`git rm -r specs/harness`. Recovery was possible only because the archive kept a
copy, in a gitignored directory under `harness/runs/` that nothing tells an
operator to look in. That run then died without writing `run.json`, so
`out_of_scope_reverted` — the field that exists to record this — was never
persisted. The only trace was `reverted/`.

Two things are wrong: **attribution** (a change that predates the run, or belongs to
a human working alongside it, is treated as crew output) and **documentation**
(`docs/run-guards.md` says the pass "reverts only that step's new paths", which the
code does not do). The rule itself — never commit out-of-scope writes — is correct
and stays.

## Scope
- In scope: attributing dirty paths to writer, protecting pre-existing operator
  changes and the index, making the record survive an abnormal stop, and telling
  the truth in the docs.
- Non-goals: disabling the guard, changing what `scope` means, or making the queue
  tolerant of out-of-scope **commits**.

## Acceptance Criteria

- [ ] AC-1: At run start the harness snapshots the dirty tree (paths + staged
      state). A path already dirty before the run began is **never** reverted, and
      is recorded as `run.json.preexisting_dirty`.
- [ ] AC-2: The revert set comes from paths the crew actually wrote (the recorded
      step delta), not from a live `git status` sweep.
- [ ] AC-3: The guard never resets the index. A staged operator change keeps its
      staged state through a run.
- [ ] AC-4: `out_of_scope_reverted` and the archive path are persisted even when the
      run stops abnormally — a killed run must not leave an operator's work
      discoverable only by browsing `harness/runs/*/reverted/`.
- [ ] AC-5: `docs/run-guards.md` describes the real behaviour and names the escape
      hatch `SWARM_REVERT_OUT_OF_SCOPE=0`; `docs/lessons.md` records 2026-11-28 so
      this is not "fixed" back into a tree reset.
- [ ] AC-6: A regression test reproduces the incident — pre-dirty an out-of-scope
      file and stage a deletion, run a step that trips the guard, assert the
      operator's file is untouched, the staged deletion stays staged, and the crew's
      own file is reverted into the archive.
