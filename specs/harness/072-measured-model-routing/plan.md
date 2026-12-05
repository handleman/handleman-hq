# 072 Measured Model Routing — Plan

1. **Collect.** Read every `run.json` under the contract's `runs_dir`; key by
   `budget.profile` (or `task_profile(brief, spec)`) and the model recorded in
   `usage.by_model`/`by_role`. Treat `green` as success; count cost and wall.
2. **Score.** `green_rate = greens / attempts`,
   `cost_per_green = total_cost / max(1, greens)`. Require at least
   `SWARM_ROUTE_MIN_SAMPLES` (default 5) and a green rate above
   `SWARM_ROUTE_MIN_GREEN` (default 0.5).
3. **Choose.** Sort eligible models by `(cost_per_green, -green_rate, p50)`;
   epsilon (default 0.1) explores the next candidate. Fall back to the
   configured implementer when cold or when the chosen id lacks a price row.
4. **Wire.** Add an optional model override to
   `crew.build_implementer_crew`/`llms.implementer_llm`; `SwarmFlow` sets it
   from `routing.choose(...)` and records `state.routing`.
5. **Expose.** `hq route --explain` and `--json`; preflight validates every
   routed id and price. Tests use synthetic run directories.

## Risks

- Small samples and task-mix confounding. Start in `observe`, require samples,
  and keep the configured fallback.
- A cheap model can look good on easy tasks; the profile split and a minimum
  green rate reduce that.
- Prices change; the router must never choose a model without a price row.
