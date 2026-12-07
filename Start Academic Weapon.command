#!/bin/bash
# Double-click to start the Academic Weapon dashboard on this Mac.
# Stops an older copy of the dashboard on the same port first.
cd "$(dirname "$0")" || exit 1
PORT=8765
old=$(lsof -ti tcp:$PORT -sTCP:LISTEN 2>/dev/null)
if [ -n "$old" ]; then
  if ps -o command= -p $old | grep -q "academic_assistant.web"; then
    echo "Stopping the older dashboard..."
    kill $old
    sleep 1
  else
    echo "Port $PORT is used by another program. Starting on 8766 instead."
    PORT=8766
  fi
fi
if [ -x ".venv/bin/python" ]; then
  exec .venv/bin/python -m academic_assistant.web --port "$PORT"
fi
exec python3 -m academic_assistant.web --port "$PORT"

