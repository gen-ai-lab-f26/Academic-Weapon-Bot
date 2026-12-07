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
PY=python3
PIP_USER="--user"
if [ -x ".venv/bin/python" ]; then
  PY=.venv/bin/python
  PIP_USER=""
fi
# One-time: the PDF reader. Word, PowerPoint and Excel files need no install.
if ! "$PY" -c "import pypdf" 2>/dev/null; then
  echo "Installing the PDF reader (one time only)..."
  "$PY" -m pip install $PIP_USER --quiet pypdf 2>/dev/null \
    || echo "Could not install the PDF reader. PDFs will not import; Word, PowerPoint and Excel still work."
fi
exec "$PY" -m academic_assistant.web --port "$PORT"

