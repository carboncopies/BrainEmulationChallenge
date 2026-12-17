#!/bin/bash
# Task E: run tests_mr.py on master and on each MR build, one at a time, on our own instance (ports 8750-8754, NES cores 16-23,
# default storage). Each instance is stopped by trap/explicit stop. Waits for build pid $1 first.
H=/home/johnjose/cos/netmorph_work/randal_dec15/mr_e; I=$H/inst_mr.sh; PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python
while [ -n "$1" ] && [ -d /proc/$1 ]; do sleep 20; done
cur=""; stopcur() { [ -n "$cur" ] && LABEL=$cur NB=x bash $I stop; cur=""; }; trap stopcur EXIT
declare -A NBS=([master]=/home/johnjose/BrainGenix/wt/nes-master-a2/Binaries)
for b in neurite-fix modelsave-weights windowed-getspiketimes gnorm-lookback; do NBS[$b]=/home/johnjose/BrainGenix/wt/mr/$b/Binaries; done
login_mode=""
for L in master neurite-fix modelsave-weights windowed-getspiketimes gnorm-lookback; do
  NB=${NBS[$L]}; [ -x $NB/BrainGenix-NES ] || { echo "SKIP $L: no binary"; continue; }
  echo "== $L $(date) NB=$NB"
  [ -d $H/inst/$L ] || LABEL=$L NB=$NB bash $I make > /dev/null || { echo "make failed $L"; continue; }
  LABEL=$L NB=$NB bash $I start || { echo "start failed $L"; continue; }; cur=$L
  if [ -z "$login_mode" ]; then
    if $PY -c "import sys; sys.path.insert(0,'/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/smoke'); import nes_lib; nes_lib.connect(8750)" >/dev/null 2>&1; then login_mode=own
    else login_mode=shared; fi
    echo "login: $login_mode (own = ~/.config/braingenix/credentials.json)"
  fi
  if [ $login_mode = shared ]; then
    export BRAINGENIX_USER=$(grep -o 'BRAINGENIX_USER=[^ ]*' /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R0/run_r0.sh | cut -d= -f2)
    export BRAINGENIX_PASSWORD=$(grep -o 'BRAINGENIX_PASS=[^ ]*' /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R0/run_r0.sh | cut -d= -f2-)
  fi
  t0=$(date +%s); $PY $H/tests_mr.py 8750 $L; echo "== $L rc=$? wall_s=$(( $(date +%s)-t0 ))"
  stopcur
done
# T4 again without the concurrent unit-test builds (wait for build_tests pid $2), for a clean wall-time comparison
while [ -n "$2" ] && [ -d /proc/$2 ]; do sleep 20; done
for rep in 1 2; do for L in master gnorm-lookback; do
  NB=${NBS[$L]}; [ -x $NB/BrainGenix-NES ] || continue
  LABEL=$L NB=$NB bash $I start || continue; cur=$L
  t0=$(date +%s); $PY $H/tests_mr.py 8750 $L-T4quiet$rep T4; echo "== $L T4quiet$rep rc=$? wall_s=$(( $(date +%s)-t0 ))"
  stopcur
done; done
echo "== ALL DONE $(date)"
