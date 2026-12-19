#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/o2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NWORK=8
exec nice -n 10 taskset -c 16-23 python3 run_o2_gneeded.py
