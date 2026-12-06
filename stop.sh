#!/bin/sh
# Stop the currently running pilot (if any): ./stop.sh
# Prefers the repo-local PID file; the pattern fallback is anchored to THIS
# repo's interpreter path so one target cannot stop another's run.
# Ollama, Postgres and dashboards are untouched.
cd "$(dirname "$0")" || exit 1
REPO="$(pwd -P)"
PIDFILE=runs/swarm.pid
PATTERN="$REPO/.venv/bin/python -m swarm.flow"

if [ -f "$PIDFILE" ]; then
  PID="$(cat "$PIDFILE" 2>/dev/null)"
  if [ -n "$PID" ] && kill "$PID" 2>/dev/null; then
    sleep 3
    if kill -0 "$PID" 2>/dev/null; then
      kill -9 "$PID" 2>/dev/null
      sleep 2
    fi
    if kill -0 "$PID" 2>/dev/null; then
      echo "failed to stop pilot pid $PID (still running)"
      exit 1
    fi
    rm -f "$PIDFILE"
    echo "pilot stopped (pid $PID)"
    exit 0
  fi
fi

if ! pgrep -f "$PATTERN" > /dev/null; then
  echo "no pilot running"
  exit 0
fi

pkill -f "$PATTERN"
sleep 3
if pgrep -f "$PATTERN" > /dev/null; then
  pkill -9 -f "$PATTERN"
  sleep 2
fi
if pgrep -f "$PATTERN" > /dev/null; then
  echo "failed to stop pilot (still running)"
  exit 1
fi
echo "pilot stopped"
