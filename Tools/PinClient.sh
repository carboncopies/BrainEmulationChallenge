#!/usr/bin/env bash
# Pin the PythonClient submodule to a release tag: see Tools/PinSubmodule.sh.
#   ./Tools/PinClient.sh <tag> | --check | --list
exec "$(dirname "${BASH_SOURCE[0]}")/PinSubmodule.sh" PythonClient "$@"
