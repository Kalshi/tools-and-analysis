#!/usr/bin/env bash
set -euo pipefail

# Small helper script to launch Jupyter Lab for the tools-and-analysis repository.
#
# Usage:
#   ./scripts/launch_notebook.sh
#
# The script creates a virtual environment in .venv (if it does not exist),
# installs the basic dependencies for working with notebooks, and then
# starts Jupyter Lab bound to localhost.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${ROOT_DIR}/.venv"

if [ ! -d "${VENV_DIR}" ]; then
  echo "[notebook] Creating virtual environment at ${VENV_DIR}"
  python -m venv "${VENV_DIR}"
fi

# shellcheck source=/dev/null
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
  # Windows (Git Bash / MSYS) activation
  # Users may choose to activate manually if this does not work in their shell.
  source "${VENV_DIR}/Scripts/activate"
else
  source "${VENV_DIR}/bin/activate"
fi

python -m pip install --upgrade pip
python -m pip install jupyterlab pandas matplotlib

echo "[notebook] Starting Jupyter Lab at http://localhost:8888"
cd "${ROOT_DIR}"
jupyter lab
