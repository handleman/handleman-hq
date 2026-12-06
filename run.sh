#!/bin/sh
# Swarm pilot run, against this repo (the factory dogfoods itself).
#   ./run.sh <spec> <task> [extra args]   no args = resume the checkpoint
# The run dir is recorded in runs/latest.
#
# 065 found this file still carrying the vendored layout: it `cd`'d to its own
# parent and exec'd `swarm/.venv/bin/python`, neither of which exists here, so
# `make up` / `make swarm-run` could never start a run in the factory repo.
cd "$(dirname "$0")" || exit 1

PY="$PWD/.venv/bin/python"
if [ ! -x "$PY" ]; then
  echo "missing $PY — create it: uv venv --python 3.12 .venv && uv pip install -e '.[dev]'"
  exit 2
fi

case "${1:-}" in
  -*)
    # Flag-first invocation (e.g. `./run.sh --approve`): pass through as-is.
    exec "$PY" -m swarm.flow "$@"
    ;;
esac

if [ $# -eq 0 ]; then
  exec "$PY" -m swarm.flow --resume
fi

SPEC="$1"
TASK="${2:-T1}"
if [ $# -ge 2 ]; then shift 2; else shift $#; fi
exec "$PY" -m swarm.flow --spec "$SPEC" --task "$TASK" "$@"
