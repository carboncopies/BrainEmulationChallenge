#!/bin/bash
# R1R arm B stack: NES origin/master 8d24c16a3, API origin/master 8c0cd092c, in new worktrees wt/nes-master-r1r, wt/api-master-r1r.
# Leaves wt/*-a2 (arm A's stack) untouched; submodules cloned with --reference to the a2 checkouts (read only). Cores 48-63, nice 10.
set -o pipefail; export VCPKG_MAX_CONCURRENCY=16; rc=0; W=/home/johnjose/BrainGenix/wt; H=$(dirname $(readlink -f $0))
echo "== NES $(date)"; cd $W/nes-master-r1r && git rev-parse HEAD
for s in vcpkg NetmorphCMake; do git submodule update --init --reference $W/nes-master-a2/ThirdParty/$s ThirdParty/$s || rc=1; done
git submodule status
cd Tools && nice -n 10 taskset -c 48-63 bash Build.sh 16 Release || rc=1
ls -la ../Binaries/BrainGenix-NES || rc=1
echo "== API $(date)"; cd $W/api-master-r1r && git rev-parse HEAD
git submodule update --init --reference $W/api-master-a2/ThirdParty/vcpkg ThirdParty/vcpkg || rc=1
[ -d venv ] || { python3 -m venv venv && venv/bin/pip install -q -r $H/api_venv_requirements.txt; } || rc=1
cd Tools && nice -n 10 taskset -c 48-63 bash Build.sh Release -j 16 || rc=1
ls -la ../Binaries/BrainGenix-API || rc=1
echo "== done rc=$rc $(date)"; exit $rc
