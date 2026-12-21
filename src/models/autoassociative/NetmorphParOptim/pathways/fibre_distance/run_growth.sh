#!/bin/bash
# Fibre-distance check: grow the Pyr-Pyr Phase 2 set 2 network (as in ../smoke_dsynmax, same seed)
# with every D_synmax at 3.0 um. Run with the BEC venv python.
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
mkdir -p dsyn3.0all && cd dsyn3.0all && "$PYTHON" ../../../../gen_autonm_labels.py -excel ../set2.xlsx -modelfile ../nesvbp-autoassociative-dsyn3.0all -ExpsDB ./ExpsDB.json -randomseed 20261211 -deleteresident -PATTERNSIZE 8 -CUESIZE 4 -PATTERNMAXSIZE 12 -CUEFRACTION 0.5 -batch fibre-distance-3.0all -tags pathways,fibredistance -keep "Fibre-distance check: all D_synmax 3.0 um (lab notebook Node 20260912140655.1)" > run.log 2>&1
