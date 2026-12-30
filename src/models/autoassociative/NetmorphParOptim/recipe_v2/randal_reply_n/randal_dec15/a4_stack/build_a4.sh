#!/bin/bash
# a4 stack build: NES eef6f1819 (wt/nes-master-a4), API 7f0133a44 (wt/api-master-a4).
# Leaves a3/r1r builds (p8) untouched; submodules cloned --reference to r1r checkouts (read only). Cores 32-39, nice 10, -j 8.
set -o pipefail; export VCPKG_MAX_CONCURRENCY=8; rc=0; W=/home/johnjose/BrainGenix/wt
R1R=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R1R/B
echo "== NES $(date)"; cd $W/nes-master-a4 && git rev-parse HEAD
for s in vcpkg NetmorphCMake; do git submodule update --init --reference $W/nes-master-r1r/ThirdParty/$s ThirdParty/$s || rc=1; done
git submodule status
cd Tools && nice -n 10 taskset -c 32-39 bash Build.sh 8 Release || rc=1
ls -la ../Binaries/BrainGenix-NES || rc=1
echo "== API $(date)"; cd $W/api-master-a4 && git rev-parse HEAD
git submodule update --init --reference $W/api-master-r1r/ThirdParty/vcpkg ThirdParty/vcpkg || rc=1
[ -d venv ] || { python3 -m venv venv && venv/bin/pip install -q -r $R1R/api_venv_requirements.txt; } || rc=1
cd Tools && nice -n 10 taskset -c 32-39 bash Build.sh Release -j 8 || rc=1
ls -la ../Binaries/BrainGenix-API || rc=1
echo "== done rc=$rc $(date)"; exit $rc
