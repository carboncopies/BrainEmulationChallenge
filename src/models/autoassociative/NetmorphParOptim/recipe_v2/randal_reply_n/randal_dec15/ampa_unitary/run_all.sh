#!/bin/bash
# ampa-unitary-I: start own instance (8730-8734, cores 40-47), run the unitary-EPSP sim, stop the instance on exit (own pids only).
set -u; D=/home/johnjose/cos/netmorph_work/randal_dec15/ampa_unitary; cd $D
PY=${BGX_PY:-/home/johnjose/cos/netmorph_work/randal_dec15/a3_stack/venv/bin/python}
trap "$D/inst_au.sh stop" EXIT
sha256sum -c PREREG.sha256 || { echo "PREREG hash mismatch"; exit 3; }
# Login: John's saved login (~/.config/braingenix/credentials.json, PythonClient/setup-credentials.sh); was the shared Admonishing login
$D/inst_au.sh start || exit 2
date +%s > run/t_start
nice -n 10 taskset -c 40-47 $PY -I $D/run_au.py 8730 $D/run; rc=$?
date +%s > run/t_end; $D/inst_au.sh status; echo "rc $rc"; exit $rc
