#!/bin/bash
# R1A4 job (PREREG_R1A4.md): stack a4 + netmorph_compat=2026.11, John's login, own instance (ports/cores from ports.env, assigned by p4).
# r1 (3 concurrent growths, fresh NES) -> r2 (same, fresh NES) -> score r1, r2 (tester BEC 0a70345c) -> det r1 r2
# -> s1, s2 (one growth at a time, fresh NES each; unconditional since DEVIATIONS R1A4-1) and det s1 s2, det r1 s1 -> final compare vs a3 (R1RB arm B).
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R1A4; cd $D
A4=/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack; WT=/home/johnjose/BrainGenix/wt
sha256sum -c FROZEN_R1A4.sha256 || { echo "FROZEN_R1A4 hash mismatch"; exit 3; }
[ -f ports.env ] || { echo "no ports.env (ports/cores from p4)"; exit 2; }; source ports.env; export P CPUS
source $A4/env.sh   # BGX_STACK=a4, BGX_PY, BGX_PYCLIENT, BGX_NES_BIN, BGX_API_BIN, REALISM_TESTER_DIR, BGX_STACK_DIR
export REALISM_TESTER_DIR=$WT/bec-main-a4/src/components/realism_tester BGX_NES_BIN=$WT/nes-master-a4/Binaries BGX_API_BIN=$WT/api-master-a4/Binaries BGX_PYCLIENT=$A4/src/pyclient-1989c65 BGX_STACK=a4 BGX_STACK_DIR=$A4
unset BRAINGENIX_USER BRAINGENIX_PASSWORD
for x in "nes-master-a4 eef6f1819" "api-master-a4 7f0133a44" "bec-main-a4 0a70345c"; do set -- $x; h=$(git -C $WT/$1 rev-parse HEAD); case $h in $2*) echo "sha ok $1 $h";; *) echo "sha MISMATCH $1 $h (prereg $2)"; exit 3;; esac; done
echo "env.sh sha256 $(sha256sum $A4/env.sh | cut -c1-16) bgx_meta.py $(sha256sum $A4/bgx_meta.py | cut -c1-16) P=$P CPUS=$CPUS"
PY=$BGX_PY; trap "$D/inst_r1a4.sh stop" EXIT
round() { r=$1; mode=$2; date +%s > logs/t_${r}_start
  [ -d $D/inst/nes ] || $D/inst_r1a4.sh make || return 2
  $D/inst_r1a4.sh start || return 2
  taskset -c $CPUS nice -n 10 $PY -I $D/r1a4.py $r $P $mode > logs/$r.log 2>&1; rc=$?
  $D/inst_r1a4.sh status > logs/$r.status; $D/inst_r1a4.sh stop; date +%s > logs/t_${r}_end; echo "round $r ($mode) rc $rc"; tail -4 logs/$r.log; return $rc; }
score() { taskset -c $CPUS nice -n 10 $PY -I $D/../R1R/r1r_score.py $1 $(ls $D/$1/runs/r1a4_$1_*.json | tail -1) $D > logs/score_$1.log 2>&1; echo "score $1 rc $?"; tail -4 logs/score_$1.log; }
round r1 concurrent; rc1=$?
round r2 concurrent; rc2=$?
score r1; score r2
$PY -I $D/r1a4_compare.py det r1 r2; rcd=$?; echo "det r1 r2 rc $rcd"
round s1 sequential; round s2 sequential   # DEVIATIONS R1A4-1: both determinism tests always (p5 audit: Netmorph 1cedafd, NES not checked upstream)
$PY -I $D/r1a4_compare.py det s1 s2; rcs=$?; echo "det s1 s2 rc $rcs"
$PY -I $D/r1a4_compare.py det r1 s1; echo "det r1 s1 rc $?"
$PY -I $D/r1a4_compare.py final; rcf=$?
date +%s > logs/t_end; trap - EXIT
echo "rc_r1 $rc1 rc_r2 $rc2 rc_det_conc $rcd rc_det_seq $rcs rc_final $rcf"
