#!/usr/bin/env bash
# Serve the app locally. It must be served over HTTP, not opened as a file://
# URL, because the problem bank is fetched as JSON.
set -e
cd "$(dirname "$0")"
PORT="${PORT:-8731}"

if [ ! -f data/problems.json ]; then
  echo "Problem bank missing — building it…"
  python3 tools/build_bank.py
fi

echo "CodeDrill running at http://localhost:$PORT"
echo "Press Ctrl-C to stop."
( sleep 1; open "http://localhost:$PORT" 2>/dev/null || true ) &
exec python3 -m http.server "$PORT"
