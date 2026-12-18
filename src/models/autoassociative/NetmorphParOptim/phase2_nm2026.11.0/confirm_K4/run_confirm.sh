#!/bin/bash
# Phase 2 for pyrpyr_recall: grow the parameter sets in confirm.xlsx with each seed.
# Written by confirm.py select. Run it where NES runs.
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
mkdir -p seed20261211 && (cd seed20261211 && "$PYTHON" ../../../../gen_autonm_labels.py -excel ../confirm.xlsx -modelfile ../../../../nesvbp-autoassociative -ExpsDB ./ExpsDB.json -randomseed 20261211 -deleteresident -PATTERNSIZE 8 -CUESIZE 4 -PATTERNMAXSIZE 12 -CUEFRACTION 0.5 > run.log 2>&1) &
mkdir -p seed20261212 && (cd seed20261212 && "$PYTHON" ../../../../gen_autonm_labels.py -excel ../confirm.xlsx -modelfile ../../../../nesvbp-autoassociative -ExpsDB ./ExpsDB.json -randomseed 20261212 -deleteresident -PATTERNSIZE 8 -CUESIZE 4 -PATTERNMAXSIZE 12 -CUEFRACTION 0.5 > run.log 2>&1) &
mkdir -p seed20261213 && (cd seed20261213 && "$PYTHON" ../../../../gen_autonm_labels.py -excel ../confirm.xlsx -modelfile ../../../../nesvbp-autoassociative -ExpsDB ./ExpsDB.json -randomseed 20261213 -deleteresident -PATTERNSIZE 8 -CUESIZE 4 -PATTERNMAXSIZE 12 -CUEFRACTION 0.5 > run.log 2>&1) &
wait
ls -l confirm-labeled-*RS*.xlsx
