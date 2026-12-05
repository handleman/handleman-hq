# 074 Spec Traceability and Work-Package Lanes — Plan

1. Extend `spec_loader` with `Decision`/`Requirement` dataclasses and a
   citation parser (file/path and optional line).
2. `readiness`: add `trace_missing`, `trace_cycle`, `spec_citation_missing`;
   new specs are errors, old specs are warnings (like the current task-oracle
   grandfather).
3. `swarm/lanes.py`: derive each open task’s lane from `done`, `run.json`,
   `retry_later` and approval state; deterministic and idempotent.
4. `swarm/retro.py`: read run.json/human_log/lessons, extract findings, dedupe
   by a normalized signature, rank by frequency/severity; write a report.
5. CLI `hq trace`, `hq status --lanes`, `hq retrospect`; tests and a product
   spec pilot.

## Risks

- Spec churn; grandfather old specs and only enforce on touched specs.
- ID instability; never renumber, only append.
- Retrospective noise; dedupe and cap the report.
