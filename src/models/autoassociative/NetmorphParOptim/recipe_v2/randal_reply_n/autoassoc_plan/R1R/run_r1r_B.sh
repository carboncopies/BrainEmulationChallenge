#!/bin/bash
# R1R arm B after the arm-A identity gate failed (DEVIATIONS R1R-1): latest stack = a3 (NES 8d24c16a3 + API 8c0cd092c in wt/*-r1r, PythonClient 55dd018,
# tester BEC main dd5b9179); ports 8740-8744, cores 48-55; John's saved login (never printed). Same frozen r1r.py / r1r_score.py / r1r_compare.py.
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R1R; cd $D
PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python; W=/home/johnjose/BrainGenix/wt
export REALISM_TESTER_DIR=$W/bec-rt-main-r1r/src/components/realism_tester
unset BRAINGENIX_USER BRAINGENIX_PASSWORD
sha256sum -c FROZEN_R1R.sha256 || { echo "FROZEN_R1R hash mismatch"; exit 3; }
trap "$D/B/inst_B.sh stop" EXIT
echo "== 3 arm B $(date) NES $(git -C $W/nes-master-r1r rev-parse HEAD) API $(git -C $W/api-master-r1r rev-parse HEAD) client $(git -C $W/pyclient-main-r1r rev-parse HEAD) tester $(git -C $W/bec-rt-main-r1r rev-parse HEAD)"
date +%s > logs/t_B_start
[ -x $W/nes-master-r1r/Binaries/BrainGenix-NES ] && [ -x $W/api-master-r1r/Binaries/BrainGenix-API ] || { echo "arm B binaries missing"; exit 6; }
[ -d B/inst/nes ] || B/inst_B.sh make || exit 2
B/inst_B.sh start || exit 2
R1R_PYCLIENT=$W/pyclient-main-r1r nice -n 10 taskset -c 48-55 $PY -I r1r.py B 8740; rcB=$?
B/inst_B.sh status; B/inst_B.sh stop; trap - EXIT; date +%s > logs/t_B_grow_end
RB=$(ls -t B/runs/r1r_B_*.json | head -1); nice -n 10 taskset -c 48-55 $PY -I r1r_score.py B $RB; rcBs=$?; date +%s > logs/t_B_end
$PY -I r1r_compare.py final; rcC=$?
date +%s > logs/t_B_end_all; echo "rc_B $rcB/$rcBs rc_compare $rcC"
[ $rcB = 0 ] && [ $rcBs = 0 ] && [ $rcC = 0 ]
