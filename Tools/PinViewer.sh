#!/usr/bin/env bash
# Pin the network viewer submodule (BrainGenix-NetworkViewer, at
# src/components/netmorph_viewer) to a release tag: see Tools/PinSubmodule.sh.
#   ./Tools/PinViewer.sh <tag> | --check | --list
exec "$(dirname "${BASH_SOURCE[0]}")/PinSubmodule.sh" src/components/netmorph_viewer "$@"
