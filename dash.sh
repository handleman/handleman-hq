#!/bin/sh
# Dashboard attached to the current pilot: ./dash.sh
# Follows runs/latest (events.jsonl + run.json) live, even mid-run; falls back to the
# newest run dir when the pointer is missing.
cd "$(dirname "$0")" || exit 1

LATEST="$(cat runs/latest 2>/dev/null)"
if [ -z "$LATEST" ] || [ ! -d "runs/$LATEST" ]; then
  LATEST="$(ls -1 runs 2>/dev/null | grep -E '^[0-9]{8}-[0-9]{6}' | sort | tail -n 1)"
fi
if [ -z "$LATEST" ] || [ ! -d "runs/$LATEST" ]; then
  echo "no pilot run yet. Start one: ./run.sh <spec> <task> (or make up)"
  exit 1
fi

exec .venv/bin/python -m swarm.tui --tail "runs/$LATEST"
