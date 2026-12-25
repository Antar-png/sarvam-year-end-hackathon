#!/bin/bash
# Builds (or repairs) the Python environment. Safe to run again at any time.
# It never changes an existing .env file.
set -euo pipefail
cd "$(dirname "$0")"

PY=$(command -v python3.13 || command -v python3 || true)
[ -n "$PY" ] || { echo "Python 3 is not installed. Get it from https://www.python.org/downloads/"; exit 1; }

"$PY" -m venv --clear .venv
.venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements.txt

if [ ! -e .env ]; then
  (umask 077; cp .env.example .env)
  echo "Created .env. Open it and add your Sarvam key."
fi
.venv/bin/python -c "import sarvamai, dotenv"
echo "Setup finished."
