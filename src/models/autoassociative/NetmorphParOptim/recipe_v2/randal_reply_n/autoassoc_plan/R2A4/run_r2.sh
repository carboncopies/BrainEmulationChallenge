#!/bin/bash
# R2A4 (PREREG_R1A4 s6 = PREREG_R2 + R2-1 + R2-1b on the a4 r1 networks): own instance 8740-8744, NES on cores 48-55; John's saved login (no login in the environment).
# pilots (3 sims in parallel) -> DYN-04 spacing -> main sims (up to 7 in parallel, each reloads the R1 weight-1 model) -> stop -> analysis.
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R2A4; cd $D; source ../R1A4/ports.env; export P CPUS
PY=${BGX_PY:-/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/venv/bin/python}; PAR=${PAR:-7}
A4=/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack; WT=/home/johnjose/BrainGenix/wt   # R2A4: stack a4 pinned as in PREREG_R1A4 s2
source $A4/env.sh; export BGX_NES_BIN=$WT/nes-master-a4/Binaries BGX_API_BIN=$WT/api-master-a4/Binaries BGX_PYCLIENT=$A4/src/pyclient-1989c65 BGX_STACK=a4 BGX_STACK_DIR=$A4 BGX_PY=$A4/venv/bin/python
for x in "nes-master-a4 eef6f1819" "api-master-a4 7f0133a44" "bec-main-a4 0a70345c"; do set -- $x; h=$(git -C $WT/$1 rev-parse HEAD); case $h in $2*) echo "sha ok $1 $h";; *) echo "sha MISMATCH $1 $h (prereg $2)"; exit 3;; esac; done
echo "P=$P CPUS=$CPUS"
unset BRAINGENIX_USER BRAINGENIX_PASSWORD
trap "$D/inst_r2.sh stop" EXIT
( cd ../.. && sha256sum -c autoassoc_plan/R2A4/FROZEN_R2A4.sha256 ) || { echo "FROZEN_R2A4 hash mismatch"; exit 3; }
[ -d $D/inst/nes ] || $D/inst_r2.sh make || exit 2
$D/inst_r2.sh start || exit 2
date +%s > logs/t_start
run1() { n=$(basename $1 .json); out=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['out'])" $1); [ -f $out ] && { echo "skip $n (done)"; return 0; }
         taskset -c $CPUS nice -n 10 $PY -I $D/r2_sim.py $P $1 > logs/$n.log 2>&1; echo "$n rc $?"; }
export -f run1; export D PY P CPUS
$PY -I $D/r2_plan.py pilot; rc=$?; [ $rc -ne 0 ] && { echo "pilot planner rc $rc"; exit $rc; }   # R2 ran this step by hand before its job
ls specs/pilot_*.json | xargs -P 3 -I{} bash -c 'run1 {}'
date +%s > logs/t_pilot_end
$PY -I $D/r2_plan.py main; rc=$?; [ $rc -ne 0 ] && { echo "planner rc $rc: stopping before main"; exit $rc; }
cat specs/main_list.txt | xargs -P $PAR -I{} bash -c 'run1 {}'
date +%s > logs/t_main_end; $D/inst_r2.sh status; $D/inst_r2.sh stop; trap - EXIT
$PY -I $D/r2_analyze.py; rc2=$?
date +%s > logs/t_end; nfail=$(grep -L '"spikes"' runs/*.json 2>/dev/null | wc -l); echo "analysis rc $rc2; runs without spikes: $nfail"; exit $rc2
