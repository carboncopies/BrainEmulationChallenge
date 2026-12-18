#!/bin/bash
# Smoke test: Pyr-Pyr Phase 2 set 2 (48 pyramidal, 16 interneurons, radius 100, thickness 40, 20 days,
# dm.weight 0.2) grown with D_synmax for the interneuron pathways at 0.1 (Netmorph default), 0.4, 0.7, 1.0 um.
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
for d in 0.1 0.4 0.7 1.0; do
  mkdir -p dsyn$d && (cd dsyn$d && "$PYTHON" ../../../../gen_autonm_labels.py -excel ../set2.xlsx -modelfile ../nesvbp-autoassociative-dsyn$d -ExpsDB ./ExpsDB.json -randomseed 20261211 -deleteresident -PATTERNSIZE 8 -CUESIZE 4 -PATTERNMAXSIZE 12 -CUEFRACTION 0.5 -batch smoke-dsynmax-$d -tags pathways,smoke -keep "Interneuron pathways smoke test: D_synmax $d um (lab notebook Node 20260912140655.1)" > run.log 2>&1) &
done
wait
