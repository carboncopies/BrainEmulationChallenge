#!/bin/bash
# Rerun the samples in replicates.xlsx with each seed, one subdirectory per seed.
# Written by seed_replicates.py select. Run it where NES runs.
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
mkdir -p seed20261201 && (cd seed20261201 && "$PYTHON" ../../../gen_autonm_labels.py -excel ../replicates.xlsx -modelfile ../../../nesvbp-autoassociative -ExpsDB ./ExpsDB.json -randomseed 20261201 -deleteresident > run.log 2>&1) &
mkdir -p seed20261202 && (cd seed20261202 && "$PYTHON" ../../../gen_autonm_labels.py -excel ../replicates.xlsx -modelfile ../../../nesvbp-autoassociative -ExpsDB ./ExpsDB.json -randomseed 20261202 -deleteresident > run.log 2>&1) &
mkdir -p seed20240628 && (cd seed20240628 && "$PYTHON" ../../../gen_autonm_labels.py -excel ../replicates.xlsx -modelfile ../../../nesvbp-autoassociative -ExpsDB ./ExpsDB.json -randomseed 20240628 -deleteresident > run.log 2>&1) &
wait
ls -l replicates-labeled-*RS*.xlsx
