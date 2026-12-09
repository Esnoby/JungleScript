#!/usr/bin/env bash
# JungleScript IDE - one-step setup and launcher (Linux / macOS)
#   usage:  bash setup_linux.sh [port]      (default port: 8000)

set -e

# Always work from the folder that contains this script (works with spaces / non-ASCII paths)
cd "$(dirname "${BASH_SOURCE[0]}")"
ROOT="$(pwd)"
PORT="${1:-8000}"
HOST="127.0.0.1"
MIN_MAJOR=3
MIN_MINOR=12   # required by Django 6.x

echo "=== JungleScript IDE setup ==="

# 1. Find a suitable Python
PY=""
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1 && \
     "$cand" -c "import sys; sys.exit(0 if sys.version_info >= ($MIN_MAJOR, $MIN_MINOR) else 1)" 2>/dev/null; then
    PY="$cand"
    break
  fi
done
if [ -z "$PY" ]; then
  echo "ERROR: Python $MIN_MAJOR.$MIN_MINOR or newer was not found."
  echo "Install it first, e.g. on Ubuntu/Debian:  sudo apt install python3 python3-venv python3-pip"
  exit 1
fi
echo "Using $($PY --version)"

# 2. Create the virtual environment (only if it does not exist yet)
if [ ! -x "venv/bin/python" ]; then
  echo "Creating virtual environment in ./venv ..."
  rm -rf venv
  if ! "$PY" -m venv venv; then
    echo "ERROR: could not create the virtual environment."
    echo "On Ubuntu/Debian install the venv module:  sudo apt install python3-venv"
    exit 1
  fi
else
  echo "Virtual environment already exists, reusing it."
fi

VENV_PY="$ROOT/venv/bin/python"

# 3. Install requirements
echo "Installing requirements ..."
"$VENV_PY" -m pip install --upgrade pip >/dev/null
"$VENV_PY" -m pip install -r requirements.txt

# 4. Prepare the Django project
cd JungleScriptsGUI
"$VENV_PY" manage.py migrate --noinput >/dev/null
"$VENV_PY" manage.py check

# 5. Start the server (and try to open the browser)
URL="http://$HOST:$PORT/"
echo
echo "------------------------------------------------------------"
echo " IDE is starting. Open this address in your browser:"
echo "   $URL"
echo " Press Ctrl+C in this window to stop the server."
echo "------------------------------------------------------------"
echo

if command -v xdg-open >/dev/null 2>&1; then
  ( sleep 2; xdg-open "$URL" >/dev/null 2>&1 || true ) &
elif command -v open >/dev/null 2>&1; then
  ( sleep 2; open "$URL" >/dev/null 2>&1 || true ) &
fi

exec "$VENV_PY" manage.py runserver "$HOST:$PORT"
