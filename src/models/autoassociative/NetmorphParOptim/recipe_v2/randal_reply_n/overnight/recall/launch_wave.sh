#!/bin/bash
# launch_wave.sh NET DESIGN:INSTANCE ...  (key ON26t1-, tuning protocol, counted); e.g. launch_wave.sh G300W t1:0 t2:1
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/recall; PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python; net=$1; shift
for x in "$@"; do d=${x%%:*}; k=${x##*:}; case $k in 3) P=9405;; 4) P=9415;; 5) P=9425;; *) P=$((9400+10*k));; esac
  nohup $PY rc_run.py spec_$net.json designs_$net.json $d ${KEY:-ON26t1-} ${PROTO:-tuning} $P counted > logs/${net}_$d.log 2>&1 &
  echo "$d on k$k port $P at $(date +%T)"; done
