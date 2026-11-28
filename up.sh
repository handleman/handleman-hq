#!/bin/sh
# Start a pilot in the background and attach the dashboard to it.
#   ./up.sh <spec> <task>
# Layout fixed with run.sh (065): repo root, .venv, runs/.
cd "$(dirname "$0")" || exit 1
mkdir -p runs

BEFORE="$(cat runs/latest 2>/dev/null)"
./run.sh "$@" > runs/up.log 2>&1 &

i=0
while [ "$i" -lt 40 ]; do
  LATEST="$(cat runs/latest 2>/dev/null)"
  if [ -n "$LATEST" ] && [ "$LATEST" != "$BEFORE" ] && [ -d "runs/$LATEST" ]; then
    break
  fi
  sleep 1
  i=$((i + 1))
done

if [ -z "$LATEST" ] || [ ! -d "runs/$LATEST" ]; then
  echo "pilot failed to start; see runs/up.log"
  tail -n 20 runs/up.log 2>/dev/null
  exit 1
fi

exec ./dash.sh
