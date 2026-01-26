#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found. Please install Python 3.11+."
  exit 1
fi

echo "Creating virtual environment in .venv..."
python3 -m venv .venv

echo "Activating venv..."
# shellcheck disable=SC1091
source .venv/bin/activate

echo "Upgrading pip..."
python -m pip install --upgrade pip

echo "Installing requirements..."
pip install -r requirements.txt

echo "Done."
echo "Next steps:"
echo "1) Create client/credentials.yaml (see README) and keep it private"
echo "2) Run your project under projects/ (follow its README or notebook)"
