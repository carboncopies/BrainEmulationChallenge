#!/bin/bash
# a4 smoke: make+start the a4 instance (8760-8764, cores 32-39), grow (a) compat and (b) new, stop the instance. Login: saved johnjose file.
A4=/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack; source $A4/env.sh; cd $A4; rc=0
[ -d inst/nes ] || bash inst_a4.sh make || exit 1
bash inst_a4.sh start || exit 1; sleep 5
for v in compat new; do echo "== $v $(date)"; timeout 3600 $BGX_PY smoke/grow.py $BGX_API_PORT $v > logs/grow_$v.log 2>&1; e=$?; echo "$v exit $e"; tail -3 logs/grow_$v.log; [ $e = 0 ] || rc=1; done
bash inst_a4.sh stop; echo "== done rc=$rc $(date)"; exit $rc
