#!/bin/bash
# R1R job (PREREG_R1R.md): 1 rescore of the original R1 models with the NEW tester -> 2 arm A (regrow on NES ba758ff6a, John's login; ports 8730-8734, cores 40-47)
# -> score A -> gate (A matches R1 on 3/3?) -> 3 arm B only if A matches (latest stack NES 8d24c16a3 + PythonClient 55dd018 + API 8c0cd092c; ports 8740-8744, cores 48-55)
# -> score B -> final comparison. Own instances only, stopped on exit. Login: John's saved file; never printed.
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R1R; cd $D
PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python; W=/home/johnjose/BrainGenix/wt
export REALISM_TESTER_DIR=$W/bec-rt-main-r1r/src/components/realism_tester
unset BRAINGENIX_USER BRAINGENIX_PASSWORD
sha256sum -c FROZEN_R1R.sha256 || { echo "FROZEN_R1R hash mismatch"; exit 3; }
trap "$D/A/inst_A.sh stop; $D/B/inst_B.sh stop" EXIT
echo "tester $(git -C $W/bec-rt-main-r1r rev-parse HEAD)"; date +%s > logs/t_start
echo "== 1 rescore $(date)"
nice -n 10 taskset -c 40-47 $PY -I r1r_score.py rescore $D/../R1/runs/r1_20261215-161104_fixed.json $D/rescore; rc1=$?; echo "rc_rescore $rc1"; date +%s > logs/t_rescore_end
echo "== 2 arm A $(date) NES $(git -C $W/nes-master-a2 rev-parse HEAD) API $(git -C $W/api-master-a2 rev-parse HEAD) client $(git -C $W/pyclient-main-a2 rev-parse HEAD)"
[ -d A/inst/nes ] || A/inst_A.sh make || exit 2
A/inst_A.sh start || exit 2
R1R_PYCLIENT=$W/pyclient-main-a2 nice -n 10 taskset -c 40-47 $PY -I r1r.py A 8730; rcA=$?
A/inst_A.sh status; A/inst_A.sh stop; date +%s > logs/t_A_grow_end
RA=$(ls -t A/runs/r1r_A_*.json | head -1); nice -n 10 taskset -c 40-47 $PY -I r1r_score.py A $RA; rcAs=$?; date +%s > logs/t_A_end
echo "rc_A_grow $rcA rc_A_score $rcAs"
$PY -I r1r_compare.py gateA; g=$?
rcB=-; rcBs=-
if [ $g = 0 ]; then
  echo "== 3 arm B $(date) NES $(git -C $W/nes-master-r1r rev-parse HEAD) API $(git -C $W/api-master-r1r rev-parse HEAD) client $(git -C $W/pyclient-main-r1r rev-parse HEAD)"
  [ -x $W/nes-master-r1r/Binaries/BrainGenix-NES ] && [ -x $W/api-master-r1r/Binaries/BrainGenix-API ] || { echo "arm B binaries missing"; exit 6; }
  [ -d B/inst/nes ] || B/inst_B.sh make || exit 2
  B/inst_B.sh start || exit 2
  R1R_PYCLIENT=$W/pyclient-main-r1r nice -n 10 taskset -c 48-55 $PY -I r1r.py B 8740; rcB=$?
  B/inst_B.sh status; B/inst_B.sh stop; date +%s > logs/t_B_grow_end
  RB=$(ls -t B/runs/r1r_B_*.json | head -1); nice -n 10 taskset -c 48-55 $PY -I r1r_score.py B $RB; rcBs=$?; date +%s > logs/t_B_end
else echo "arm A does not match R1 (gate rc $g): arm B not run (PREREG_R1R section 5)"; fi
trap - EXIT
$PY -I r1r_compare.py final; rcC=$?
date +%s > logs/t_end; echo "rc_rescore $rc1 rc_A $rcA/$rcAs gate $g rc_B $rcB/$rcBs rc_compare $rcC"
[ $rc1 = 0 ] && [ $rcA = 0 ] && [ $rcAs = 0 ] && [ $rcC = 0 ]
