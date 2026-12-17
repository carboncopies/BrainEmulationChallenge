#!/bin/bash
# Task E: after build_all.sh (pid $1) exits, build mr/coverage and mr/integration-check (coverage + the 4 MR changes)
# with the unit-test target enabled, then run ctest in each. Cores 16-23, 8 jobs.
M=/home/johnjose/BrainGenix/wt/nes-master-a2; LOG=/home/johnjose/cos/netmorph_work/randal_dec15/mr_e/logs
export VCPKG_MAX_CONCURRENCY=8
while [ -n "$1" ] && [ -d /proc/$1 ]; do sleep 20; done
rc=0
for b in coverage integration; do
  W=/home/johnjose/BrainGenix/wt/mr/$b; t0=$(date +%s); cd $W || { rc=1; continue; }
  echo "== $b $(date) $(git rev-parse --short HEAD)"
  for sm in ThirdParty/NetmorphCMake ThirdParty/vcpkg; do
    sha=$(git ls-tree HEAD $sm | awk '{print $3}')
    [ -e $sm/.git ] || { rmdir $sm 2>/dev/null; git clone -q --shared $M/$sm $sm 2>/dev/null && git -C $sm -c advice.detachedHead=false checkout -q $sha; }
    echo "$sm at $(git -C $sm rev-parse --short HEAD)"
  done
  (cd Tools && nice -n 10 taskset -c 16-23 bash Build.sh 8 Release) > $LOG/build_$b.log 2>&1
  if [ -x Binaries/BrainGenix-NES ]; then echo "BUILD OK $b $(( $(date +%s)-t0 )) s"; else echo "BUILD FAIL $b"; grep -n 'error' $LOG/build_$b.log | head -20; rc=1; fi
  if [ -d Build ]; then
    ls -la Build/Source/Core/BrainGenix-NES.test Build/BrainGenix-NES.test 2>/dev/null
    (cd Build && nice -n 10 taskset -c 16-23 ctest -j 8 --output-on-failure) > $LOG/ctest_$b.log 2>&1; echo "CTEST $b rc=$?"
    grep -E 'tests passed|tests failed|Total Test' $LOG/ctest_$b.log
    grep -E '^\s+[0-9]+ - ' $LOG/ctest_$b.log | head -40
  fi
done
echo "== ALL DONE rc=$rc $(date)"; exit $rc
