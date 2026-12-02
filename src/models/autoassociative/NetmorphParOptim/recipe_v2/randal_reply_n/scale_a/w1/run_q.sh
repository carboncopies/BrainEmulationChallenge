#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1
PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python
for kk in "$@"; do k=${kk%:*}; K=${kk#*:}; [ -f raw/raw_${k}_K$K.json ] || taskset -c 2,3,4,6,8,10,11,12 $PY prog_run.py $k $K >> logs_run_$$.txt 2>&1; done; echo QDONE >> logs_run_$$.txt
