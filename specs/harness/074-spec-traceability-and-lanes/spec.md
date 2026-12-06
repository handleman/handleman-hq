# 074 Spec Traceability and Work-Package Lanes — Spec

Status: approved (2026-12-06); grill complete.

Approved 2026-12-06. Grill: strict D→REQ→task→check for new specs; old specs stay warnings until their next edit.

## What / Why

The queue has spec → plan → tasks → ACs, but not a durable trace from a
decision to a requirement to a task to the check that proves it. Competitors
make this first-class: specflo traces `D-NN → REQ-NN → T-NN → verify`;
spec-first validates every file/line a spec cites; Spec Kitty uses work-package
lanes and a retrospective per mission.

This is how “why is this task green?” and “what decision did this implement?”
stay answerable after the run. It also gives the rescue-rate metric a lifecycle
to report on instead of a flat done list.

## Scope

- `spec.md` may declare `D-NN` decisions and `REQ-NN` requirements; `tasks.md`
  tasks reference the requirement IDs; `acceptance.toml` maps ACs to checks.
- `hq spec-check` validates the trace: every decision has a requirement, every
  requirement has a task and a check, every cited file/line exists.
- `hq trace <spec>` writes a deterministic trace table.
- Work-package lanes derived from the done ledger/run state:
  `planned`, `in_progress`, `for_review`, `approved`, `done`.
- `hq status --lanes [--json]` shows the lanes; `run.json.lane` records the
  task’s lane.
- `hq retrospect [--spec]` reads run traces/lessons and writes a deduped,
  ranked recommendation report; it never changes code.

## Non-goals

- Forcing old specs to rewrite history; they are grandfathered with warnings
  until their next edit.
- A new database; the repo and run traces remain the source of truth.
- Changing the done-ledger hash.

## Acceptance Criteria

- [x] AC-1: The parser reads D/REQ IDs and citations; `hq spec-check` rejects a
  new spec with a broken decision→requirement→task→check chain.
- [x] AC-2: Citation validation reports `spec_citation_missing` for a file or
  line that does not exist; it does not guess.
- [x] AC-3: `hq trace` renders the chain; `hq status --lanes` reports every
  open task in exactly one lane, with JSON output.
- [x] AC-4: `hq retrospect` produces a deduped report from run traces and
  lessons, and is read-only.
- [x] AC-5: Tests for each check, lane and report; old specs remain warnings.
