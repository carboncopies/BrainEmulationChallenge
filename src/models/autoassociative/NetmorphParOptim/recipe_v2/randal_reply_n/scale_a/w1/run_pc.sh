#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1
PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python
while pgrep -f "prog_run.py regrow" >/dev/null; do sleep 5; done
for K in 8 6; do W1_CAPMODE=progcap taskset -c 2,3,4,6,8,10,11,12 $PY prog_run.py e4ctrl_s45679 $K >> logs_pc.txt 2>&1; done; echo PCDONE >> logs_pc.txt
