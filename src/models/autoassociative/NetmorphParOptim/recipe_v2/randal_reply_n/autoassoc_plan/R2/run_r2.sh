#!/bin/bash
# R2 (PREREG_R2): own instance 8730-8734, NES on cores 40-47; John's saved login (no login in the environment).
# pilots (3 sims in parallel) -> DYN-04 spacing -> main sims (up to 7 in parallel, each reloads the R1 weight-1 model) -> stop -> analysis.
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R2; cd $D
PY=${BGX_PY:-/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/venv/bin/python}; PAR=${PAR:-7}
unset BRAINGENIX_USER BRAINGENIX_PASSWORD
trap "$D/inst_r2.sh stop" EXIT
( cd ../.. && sha256sum -c autoassoc_plan/FROZEN_R2.sha256 ) || { echo "FROZEN_R2 hash mismatch"; exit 3; }
[ -d $D/inst/nes ] || $D/inst_r2.sh make || exit 2
$D/inst_r2.sh start || exit 2
date +%s > logs/t_start
run1() { n=$(basename $1 .json); out=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['out'])" $1); [ -f $out ] && { echo "skip $n (done)"; return 0; }
         taskset -c 40-47 nice -n 10 $PY -I $D/r2_sim.py 8730 $1 > logs/$n.log 2>&1; echo "$n rc $?"; }
export -f run1; export D PY
ls specs/pilot_*.json | xargs -P 3 -I{} bash -c 'run1 {}'
date +%s > logs/t_pilot_end
$PY -I $D/r2_plan.py main; rc=$?; [ $rc -ne 0 ] && { echo "planner rc $rc: stopping before main"; exit $rc; }
cat specs/main_list.txt | xargs -P $PAR -I{} bash -c 'run1 {}'
date +%s > logs/t_main_end; $D/inst_r2.sh status; $D/inst_r2.sh stop; trap - EXIT
$PY -I $D/r2_analyze.py; rc2=$?
date +%s > logs/t_end; nfail=$(grep -L '"spikes"' runs/*.json 2>/dev/null | wc -l); echo "analysis rc $rc2; runs without spikes: $nfail"; exit $rc2
