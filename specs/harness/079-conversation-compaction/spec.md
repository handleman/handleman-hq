# 079 Conversation Compaction — Spec

Status: approved (2026-12-06); control-plane. The factory queue skips harness
specs, so this is implemented directly in the factory, not queued as a product
task.

## What / Why

The v2 implementer is one long tool loop. 071 bounds **reads** and 020 compacts
**step outputs/gate tails**, but the conversation itself is re-sent every round:
old file reads, search results, shell output and failed attempts grow until the
context is expensive or the model loses the thread. The cap then stops the run
after the spend, instead of keeping the conversation bounded.

Competitor patterns (researched 2026-12-06):

- **SWE-agent** uses history processors: `last_n_observations` keeps the last N
  observations and replaces older ones with `Old environment output: (n lines
  omitted)`; `SummarizeEveryNTurns` optionally summarizes older turns. It has a
  `polling` knob so masking changes in blocks and does not break prompt caching.
- **JetBrains Research, “The Complexity Trap” (2025)** measured observation
  masking against LLM summarization on SWE-bench: masking cut cost by roughly
  half with no solve-rate loss in most setups, and avoided the summary-induced
  trajectory elongation. Recent observations were usually sufficient.
- **OpenHands** uses a condenser: keep the first `keep_first` events + the last
  M, summarize the middle with a cheaper LLM, store a `Condensation` event with
  `forgotten_event_ids`, and trigger on tokens/events/request. Reported ~2×
  lower per-turn cost with equal or better solve rate.
- **Claude Code / Cursor** auto-compact near the window, replace the
  conversation with a structured summary, preserve project rules/memory/plan,
  re-read a few recently modified files, and isolate verbose work in subagents.
  Both warn that compaction is lossy; Cursor keeps the full history as a file
  the agent can search after summarization.

The harness should therefore do the **deterministic** thing first (mask old
observations, keep the stable prefix and recent evidence), and only then use a
structured handoff or an optional model summary.

## Scope

- New `swarm/context_compact.py` (or an extension of `compaction.py`) for the
  v2 implementer/coder loop.
- `SWARM_COMPACT_V2=off|mask|handoff` (default **mask**):
  - `mask`: keep the stable task prefix, the last N tool observations, and a
    one-line digest (tool, path/command, exit, key `file:line` lines, full-output
    path) for older observations. Never mask gate/holdout evidence, the current
    failing command/test, or the task/AC text.
  - `handoff`: when the masked context is still over budget, end the loop and
    start a fresh implementer with a structured `WORK STATE` (goal/ACs, files
    changed, checks and real results, failing evidence, decisions, next step) +
    recent observations. Write `<run>/context/handoff-N.md`; no author transcript
    goes to the critic.
  - `off`: today's behavior.
- Trigger before a tool round at `SWARM_COMPACT_AT_TOKENS` (default: 60% of the
  model input window when known) or `SWARM_COMPACT_AT_CHARS`; prefer a phase
  boundary when one is available.
- Cache-aware masking: apply in blocks (`SWARM_COMPACT_POLLING`, default 1
  observation) so the prefix does not churn every round.
- `SWARM_COMPACT_SUMMARY=0|1` (default 0): an optional structured summary from a
  cheap/local model **after** masking; never the default.
- Telemetry: `run.json.compaction_v2` records mode, trigger, before/after chars,
  kept/masked counts, handoff path and whether a summary ran; `run.json.rounds`
  keeps the existing read/tool counts.
- 071's `SWARM_ROUND_READ_CHARS` remains the hard backstop; auditor/verifier
  reads are never compacted by this path.
- A/B `off|mask|handoff` on one real app task: tokens, cost per green, green
  rate, wall time.

## Non-goals

- Replacing 071, the gate/holdout evidence, or the auditor/verifier context.
- Vector/latent memory or model training (Cursor's self-summarization).
- Summarizing the whole conversation by default; a lossy summary is opt-in.
- Changing the task/spec/AC text or the stable prompt prefix.

## Acceptance Criteria

- [x] AC-1: `mask` triggers at the configured budget, keeps the stable prefix +
  last N observations, and replaces older observations with a digest + path.
  Gate/holdout evidence and the current failing command/test are never masked.
- [x] AC-2: `handoff` starts a fresh implementer with the structured work state
  and recent observations; `context/handoff-N.md` is written and a critic gets
  no author transcript.
- [x] AC-3: `run.json.compaction_v2` records mode/trigger/before/after/kept/
  masked/handoff/summary; masking is deterministic and cache-aware (polling).
- [x] AC-4: Tests cover mask/handoff/off, the trigger, evidence retention, the
  no-transcript rule, deterministic output and a missing/empty context.
- [ ] AC-5: Full factory suite/ruff/audit, an A/B on one app task with
  tokens/cost/green, release and app pin.
