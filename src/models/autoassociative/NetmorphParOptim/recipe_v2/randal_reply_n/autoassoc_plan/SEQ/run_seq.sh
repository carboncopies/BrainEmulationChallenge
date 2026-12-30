#!/bin/bash
# Sequential-growth repeatability check (a4_stack/growth_order.py standard, 2026-12-30): own instance (P/CPUS from ../R1A4/ports.env,
# w3:p8: 8740-8744, cores 48-55), fresh NES -> seq_repeat.py (one recipe grown twice, one after another) -> stop -> seq_compare.py (R1A4 comparer)
# Usage: run_seq.sh [recipe.netmorph] [n]   (default R1A4/s1/models/Hp1.netmorph, 2 copies; compared also with R1A4 round s1)
ARGS=("$@"); NARGS=$#   # saved first (the 2026-12-30 07:2x run lost them to a set -- in the sha loop, now read -r)
set -u; D=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/SEQ; cd $D
A4=/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack; WT=/home/johnjose/BrainGenix/wt
source ../R1A4/ports.env; export P CPUS; source $A4/env.sh
export BGX_NES_BIN=$WT/nes-master-a4/Binaries BGX_API_BIN=$WT/api-master-a4/Binaries BGX_PYCLIENT=$A4/src/pyclient-1989c65 BGX_STACK=a4 BGX_STACK_DIR=$A4 BGX_GROWTH_ORDER=sequential
unset BRAINGENIX_USER BRAINGENIX_PASSWORD
for x in "nes-master-a4 eef6f1819" "api-master-a4 7f0133a44"; do read -r wt want <<< "$x"; h=$(git -C $WT/$wt rev-parse HEAD); case $h in $want*) echo "sha ok $wt $h";; *) echo "sha MISMATCH $wt $h"; exit 3;; esac; done
echo "growth_order.py $(sha256sum $A4/growth_order.py | cut -c1-16) bgx_meta.py $(sha256sum $A4/bgx_meta.py | cut -c1-16) P=$P CPUS=$CPUS"
PY=$BGX_PY; trap "$D/inst_seq.sh stop" EXIT; mkdir -p logs; date +%s > logs/t_start
[ -d inst/nes ] || ./inst_seq.sh make || exit 2
./inst_seq.sh start || exit 2
taskset -c $CPUS nice -n 10 $PY -I seq_repeat.py $P "${ARGS[@]}" > logs/seq_repeat.log 2>&1; rc=$?; tail -5 logs/seq_repeat.log
./inst_seq.sh status; ./inst_seq.sh stop; trap - EXIT; date +%s > logs/t_grow_end
run=$(ls -t runs/seq_*_[0-9]*-[0-9]*.json 2>/dev/null | grep -v _compare | head -1); echo "run ${run:-none} rc $rc"
ref=""; [ $NARGS -eq 0 ] && ref="--ref s1"
if [ -n "$run" ]; then taskset -c $CPUS nice -n 10 $PY -I seq_compare.py $run $ref; rcc=$?; else echo "compare skipped: no seq run file (growth step failed)"; rcc=0; fi; date +%s > logs/t_end
echo "rc_grow $rc rc_compare $rcc"; exit $(( rc != 0 ? rc : rcc ))
