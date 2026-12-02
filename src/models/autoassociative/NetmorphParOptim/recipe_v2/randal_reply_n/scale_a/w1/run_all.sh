#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1
for k in e4ctrl_s45679 final_s12345 c1f_r1 regrow_s12345 final_s23456 c1f_r2 regrow_s23456 final_s34567 c1f_r3 regrow_s34567; do for K in 8 6; do
  [ -f raw/raw_${k}_K$K.json ] || taskset -c 2,3,4,6,8,10,11,12 /home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python prog_run.py $k $K >> logs_run.txt 2>&1; done; done; echo ALLDONE >> logs_run.txt
