# handleman-hq — the factory's own entry points.
# The target repo keeps its own Makefile; `hq` runs against the directory it is
# invoked in (SWARM_TARGET), so nothing here is app-specific.

# 065 AC-4: bare `python` is not portable. On macOS a non-login shell resolves it to
# 2.7, and `python3` here is 3.15 — outside pyproject's `requires-python`. Preference
# order is an explicit `PY=…`, a project `.venv`, then a supported interpreter on PATH.
PY ?= $(firstword $(wildcard .venv/bin/python) $(foreach v,python3.13 python3.12,$(shell command -v $(v) 2>/dev/null)))
ARGS ?= ""
CASE ?= ""

.PHONY: py-check

# Every python entry point resolves through this first, so an interpreter that cannot
# import the package fails with a reason instead of producing a gate result that looks
# like a real check (065: `make factory-audit` died on "No module named swarm" under
# Python 2.7, which reads exactly like a failed audit).
py-check:
	@test -n "$(PY)" || { echo "no interpreter: pass PY=<path> — Python >=3.12,<3.14 with the harness installed"; exit 2; }; \
	"$(PY)" -c 'import sys; sys.exit(0 if (3, 12) <= sys.version_info[:2] < (3, 14) else 1)' 2>/dev/null \
		|| { echo "$(PY) is outside requires-python (>=3.12,<3.14)"; exit 2; }; \
	"$(PY)" -c 'import swarm' 2>/dev/null \
		|| { echo "$(PY) cannot import swarm — use the venv that has the harness installed"; exit 2; }

test: py-check ## Core + driver unit tests (driver tests skip without an app tree)
	$(PY) -m pytest tests/ -q

setup: ## 066: build the venv this repo's contract already declares, then prove the gate
	@command -v uv >/dev/null 2>&1 || { echo "setup needs uv (see docs/setup.md Prereqs)"; exit 2; }
	@[ -d .venv ] || uv venv --python 3.12 .venv
	@VIRTUAL_ENV=.venv uv pip install -p .venv/bin/python -e ".[dev]" >/dev/null
	@echo "installed .venv as $$(.venv/bin/python -V)"
	@test -f .env || { echo "no .env here — the factory needs its own to run its queue:"; \
		echo "  cp .env.example .env      (a consumer repo keeps .env beside its own swarm.yaml)"; }
	@echo "--- gate ---"; $(MAKE) -s test-core; $(MAKE) -s factory-audit

test-core: py-check ## Core tests only (no app/driver tree required)
	$(PY) -m pytest tests/ -q -m "not driver"

swarm-health: py-check ## App tests + the e2e suite; non-zero when the stand is broken
	$(PY) -m swarm.drivers.health

swarm-accept: py-check ## Spec acceptance pass (ARGS="--no-queue --selftest")
	$(PY) -m swarm.drivers.acceptance $(ARGS)

swarm-accept-live: py-check ## Release gate: declared live checks must have PASS reports
	$(PY) -m swarm.drivers.acceptance --live $(ARGS)

provider-audit: py-check ## Key-free reachability probe for every provider in the registry
	$(PY) -m swarm.provider_audit $(ARGS)

proxy: ## Local LiteLLM proxy for subscription plans (Claude/ChatGPT/Copilot)
	@test -f examples/litellm-proxy/compose.yaml || { echo "missing examples/litellm-proxy"; exit 2; }
	docker compose -f examples/litellm-proxy/compose.yaml up -d
	@echo "proxy: http://localhost:4000 (dashboard /ui); point SWARM_*_MODEL at openai_compatible/<alias>"

proxy-down: ## Stop the subscription proxy
	docker compose -f examples/litellm-proxy/compose.yaml down

factory-audit: py-check ## Block a push that would publish caches, secrets or large blobs
	$(PY) -m swarm.factory_audit

swarm-preflight: py-check ## Validate models/keys/venvs/gates before a run
	$(PY) -m swarm.preflight

swarm-replay: py-check ## Outcome replay suite (models required; compares to replay_baseline.json)
	$(PY) -m swarm.drivers.bench.replay $(ARGS)

swarm-replay-off: py-check ## Same suite with every 021 knob at its 020 value (A/B side)
	$(PY) -m swarm.drivers.bench.replay --off

swarm-bench: py-check ## Bench cases: make swarm-bench ARGS=--list
	$(PY) -m swarm.drivers.bench $(ARGS)

swarm-bench-live: py-check ## Live replay of one case in a throwaway worktree: make swarm-bench-live CASE=<id>
	@test -n "$(CASE)" || { echo "CASE=<corpus id> is required (see: make swarm-bench ARGS=--list)"; exit 2; }
	$(PY) -m swarm.drivers.bench --live $(CASE)

swarm-report: py-check ## Ledger dashboard
	$(PY) -m swarm.report $(ARGS)

swarm-record: py-check ## Record a manually completed task: make swarm-record SPEC=<dir> TASK=<T3>
	@test -n "$(SPEC)" -a -n "$(TASK)" || { echo "SPEC=<spec dir> TASK=<T3> are required"; exit 2; }
	$(PY) -m swarm.record $(SPEC) $(TASK)

up: ## Start the queue and attach the dashboard
	./up.sh

stop: ## Stop the running queue
	./stop.sh

dash: ## Dashboard for the current run
	./dash.sh
