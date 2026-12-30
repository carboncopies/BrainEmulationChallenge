#!/bin/bash
# HCAP run (PREREG_HCAP.md): hash check, unit tests, then run_hcap.py on cores 56-63, 8 workers. Offline only; no NES.
set -e
cd "$(dirname "$0")"
PY=/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/venv/bin/python
sha256sum -c FROZEN_HCAP.sha256
nice -n 10 taskset -c 56-63 $PY -I test_hcaplib.py
NWORK=8 nice -n 10 taskset -c 56-63 $PY -I run_hcap.py results_hcap.json
echo "HCAP DONE rc $?"
