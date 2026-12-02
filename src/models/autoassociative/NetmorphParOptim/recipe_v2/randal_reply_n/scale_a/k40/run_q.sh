#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/k40
PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python; PORT=$1; shift
for kk in "$@"; do n=${kk%:*}; K=${kk#*:}; [ -f raw/raw_${n}_K$K.json ] || taskset -c 0-15 $PY k40_run.py $n $K $PORT >> logs_run_$PORT.txt 2>&1; done; echo QDONE >> logs_run_$PORT.txt
