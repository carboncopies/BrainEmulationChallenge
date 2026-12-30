#!/bin/bash
# R1: own instance (8730-8734, cores 40-47) -> r1.py (3 growths, save, GABA w1, patch+readback) -> stop instance -> r1_score.py (tester on main + offline).
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R1; cd $D
PY=${BGX_PY:-/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/venv/bin/python}
trap "$D/inst_r1.sh stop" EXIT
( cd .. && cd .. && sha256sum -c autoassoc_plan/FROZEN_R1.sha256 ) || { echo "FROZEN_R1 hash mismatch"; exit 3; }
# Login: John's saved login (~/.config/braingenix/credentials.json, PythonClient/setup-credentials.sh); was the shared Admonishing login
[ -d $D/inst/nes ] || $D/inst_r1.sh make || exit 2
$D/inst_r1.sh start || exit 2
date +%s > logs/t_start
nice -n 10 taskset -c 40-47 $PY -I $D/r1.py 8730; rc=$?
date +%s > logs/t_grow_end; $D/inst_r1.sh status; $D/inst_r1.sh stop; trap - EXIT
RUN=$(ls -t runs/r1_*.json | head -1); echo "RUN $RUN rc $rc"
nice -n 10 taskset -c 40-47 $PY -I $D/r1_score.py $RUN; rc2=$?
date +%s > logs/t_end; echo "rc_grow $rc rc_score $rc2"; exit $(( rc != 0 ? rc : rc2 ))
