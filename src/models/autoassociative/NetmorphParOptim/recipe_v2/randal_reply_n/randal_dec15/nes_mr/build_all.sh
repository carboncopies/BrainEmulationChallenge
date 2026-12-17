#!/bin/bash
# Task E: build the four MR branches (each in its own worktree off NES master ba758ff6a), cores 16-23, 8 jobs.
# Submodules are cloned locally from wt/nes-master-a2 (same commits), no network.
M=/home/johnjose/BrainGenix/wt/nes-master-a2
export VCPKG_MAX_CONCURRENCY=8
rc=0
for b in neurite-fix modelsave-weights windowed-getspiketimes gnorm-lookback; do
  W=/home/johnjose/BrainGenix/wt/mr/$b; t0=$(date +%s)
  echo "== $b $(date) $(git -C $W rev-parse --short HEAD)"
  cd $W || { rc=1; continue; }
  for sm in ThirdParty/NetmorphCMake ThirdParty/vcpkg; do
    sha=$(git ls-tree HEAD $sm | awk '{print $3}')
    if [ ! -e $sm/.git ]; then rmdir $sm 2>/dev/null; git clone -q --shared $M/$sm $sm && git -C $sm checkout -q $sha || { echo "SUBMODULE FAIL $b $sm"; rc=1; continue 2; }; fi
    echo "$sm at $(git -C $sm rev-parse --short HEAD) (gitlink $sha)"
  done
  cd Tools && nice -n 10 taskset -c 16-23 bash Build.sh 8 Release > /home/johnjose/cos/netmorph_work/randal_dec15/mr_e/logs/build_$b.log 2>&1
  if [ -x ../Binaries/BrainGenix-NES ]; then echo "BUILD OK $b $(( $(date +%s)-t0 )) s"; else echo "BUILD FAIL $b (see logs/build_$b.log)"; tail -20 /home/johnjose/cos/netmorph_work/randal_dec15/mr_e/logs/build_$b.log; rc=1; fi
done
echo "== ALL DONE rc=$rc $(date)"; exit $rc
