#!/bin/bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
VENV_DIR="$REPO_ROOT/venv"

run_cmd() {
    echo "Running: $*"
    "$@"
}

echo "Entering repository root: $REPO_ROOT"
cd "$REPO_ROOT"

# Bring this branch up to date with its upstream, if it has one.
if git rev-parse --abbrev-ref --symbolic-full-name '@{u}' >/dev/null 2>&1; then
    echo "Pulling this branch..."
    run_cmd git pull --ff-only
else
    echo "This branch has no upstream; not pulling."
fi

# Check out the submodule commits this branch pins (PythonClient and the
# network viewer are pinned to release tags; see Tools/PinSubmodule.sh).
echo "Synchronizing and checking out the pinned submodules..."
run_cmd git submodule sync --recursive
run_cmd git submodule update --init --recursive

if [ ! -x "$VENV_DIR/bin/python" ]; then
    echo "Virtual environment not found at $VENV_DIR; not updating Python dependencies."
    echo "Run Tools/Setup.sh to make it."
    exit 0
fi

echo "Updating Python dependencies..."
run_cmd "$VENV_DIR/bin/python" -m pip install --upgrade pip
run_cmd "$VENV_DIR/bin/python" -m pip install -r "$REPO_ROOT/requirements.txt" --upgrade

echo "Done. Your checkout, submodules and dependencies are up to date."
