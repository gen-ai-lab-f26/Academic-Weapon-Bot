#!/bin/bash
# Explicit one-time setup; installs software only, never reads course data or keys.
set -e
cd "$(dirname "$0")" || exit 1
echo "Setting up the local Brightspace browser (no API key required)."
echo "This downloads Playwright, Chromium and the PDF reader into this Mac's app environment."
if [ ! -x .venv/bin/python ]; then
  python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else "Python 3.10 or newer is required for the course browser.")'
  python3 -m venv .venv
fi
.venv/bin/python -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else "This .venv uses an older Python; create an environment with Python 3.10 or newer.")'
.venv/bin/python -m pip install playwright pypdf
.venv/bin/python -m playwright install chromium
.venv/bin/python -c 'from pathlib import Path; from playwright.sync_api import sync_playwright; p=sync_playwright().start(); found=Path(p.chromium.executable_path).is_file(); p.stop(); assert found, "Chromium download was not found; rerun the installer."'
echo "Browser tools installed. Stop the app with Control+C and restart it using .venv/bin/python."
echo "Normal app: .venv/bin/python -m academic_assistant.web"
echo "Then choose Open NYU sign-in. Course access still depends on your NYU account."
