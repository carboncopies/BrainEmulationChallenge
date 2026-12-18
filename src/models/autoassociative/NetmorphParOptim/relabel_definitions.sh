#!/bin/bash
# Label Phase 0 and the seed replicates with recall_patterns under several
# definitions, for the requirement explorer (src/components/paroptim/explorer).
# Each definition: largest pattern size (8 or 12) x fraction of 4-cell cues that
# must recall (0.25 .. 1). Uses the Netmorph output on the server; ~8 min each
# on 24 workers. Existing outputs are skipped.
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
W=${WORKERS:-24}
P0=Phase0_700_samples_nm2026.11.0-labeled-20261207-RS20240628
R=seed_replicates_nm2026.11.0
for MAX in 8 12; do
  for CF in 0.25 0.5 0.75 1.0; do
    TAG=max${MAX}-cf$(printf '%.0f' "$(echo "$CF*100" | bc)")
    OUT=definitions/$TAG
    mkdir -p $OUT/replicates
    [ -f $OUT/phase0.xlsx ] || $PY ../relabel_patterns.py ../ExpsDB_phase0_nm2026.11.0.json $P0-patterns.xlsx $OUT/phase0.xlsx \
        -recall -max_size $MAX -cue_fraction $CF -workers $W | tail -1
    cp $R/replicates_rows.csv $R/replicates.json $OUT/replicates/
    for S in 20240628 20261201 20261202; do
      [ -f $OUT/replicates/replicates-labeled-20261218-RS$S.xlsx ] || $PY ../relabel_patterns.py $R/seed$S/ExpsDB.json \
          $R/replicates-labeled-20261218-RS$S.xlsx $OUT/replicates/replicates-labeled-20261218-RS$S.xlsx \
          -recall -max_size $MAX -cue_fraction $CF -workers 12 | tail -1
    done
  done
done
