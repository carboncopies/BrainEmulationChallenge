#!/bin/bash
# Task E follow-up: incremental rebuild of mr/coverage and mr/integration-check after the test-update commit, then ctest (cores 16-23).
LOG=/home/johnjose/cos/netmorph_work/randal_dec15/mr_e/logs; export VCPKG_MAX_CONCURRENCY=8
for b in coverage integration; do W=/home/johnjose/BrainGenix/wt/mr/$b; cd $W; t0=$(date +%s)
  echo "== $b $(git rev-parse --short HEAD) $(date)"
  (cd Tools && nice -n 10 taskset -c 16-23 bash Build.sh 8 Release) > $LOG/build2_$b.log 2>&1
  [ -x Binaries/BrainGenix-NES ] && echo "BUILD OK $b $(( $(date +%s)-t0 )) s" || { echo "BUILD FAIL $b"; grep -n 'error' $LOG/build2_$b.log | head; continue; }
  (cd Build && nice -n 10 taskset -c 16-23 ctest -j 8 --output-on-failure) > $LOG/ctest2_$b.log 2>&1; echo "CTEST $b rc=$?"
  (cd Build && nice -n 10 taskset -c 16-23 ctest -j 8 -LE known_bug) > $LOG/ctest2_$b.gate.log 2>&1; echo "CTEST -LE known_bug $b rc=$?"
  grep -E 'tests passed' $LOG/ctest2_$b.log $LOG/ctest2_$b.gate.log
  sed -n '/The following tests FAILED/,$p' $LOG/ctest2_$b.log | grep -E '^\s+[0-9]+ - ' | grep -v KnownBug
done; echo "== ALL DONE $(date)"
