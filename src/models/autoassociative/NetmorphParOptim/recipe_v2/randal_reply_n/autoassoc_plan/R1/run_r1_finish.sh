#!/bin/bash
# R1 finish (no regrowth): own instance 8730-8734 cores 40-47 -> r1_verify.py (reload saved models, live GABA route, w1 readback) -> stop -> r1_score.py.
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R1; cd $D
PY=${BGX_PY:-/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/venv/bin/python}; RUN=runs/r1_20261215-161104.json
trap "$D/inst_r1.sh stop" EXIT
( cd ../.. && sha256sum -c autoassoc_plan/FROZEN_R1.sha256 ) || exit 3
# Login: John's saved login (~/.config/braingenix/credentials.json, PythonClient/setup-credentials.sh); was the shared Admonishing login
$D/inst_r1.sh start || exit 2
date +%s > logs/finish_t_start
nice -n 10 taskset -c 40-47 $PY -I $D/r1_verify.py 8730 $RUN; rc=$?
date +%s > logs/finish_t_verify_end; $D/inst_r1.sh status; $D/inst_r1.sh stop; trap - EXIT
nice -n 10 taskset -c 40-47 $PY -I $D/r1_score.py runs/r1_20261215-161104_fixed.json; rc2=$?
date +%s > logs/finish_t_end; echo "rc_verify $rc rc_score $rc2"; exit $(( rc != 0 ? rc : rc2 ))
