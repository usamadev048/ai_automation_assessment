#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 not found. Install Python 3.11+ from https://www.python.org/downloads/ or: brew install python"
  exit 1
fi

echo "Using: $(python3 --version)"

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
fi

python seed.py

echo ""
echo "Setup complete. Start the server with:"
echo "  source .venv/bin/activate"
echo "  python run.py"
echo ""
echo "Then open http://127.0.0.1:5001"
