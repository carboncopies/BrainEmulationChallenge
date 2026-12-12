#!/bin/bash
# c03 runs: start own NES/API, run [smoke | vm | full seeds], score, and ALWAYS stop the instance on exit (c02 lesson F11).
# usage: run_all.sh smoke | vm | full
cd /home/johnjose/cos/netmorph_work/atlas_circuits/c03_barlow_levick
PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
trap './inst_c03.sh stop; echo "instance stopped (trap) $(date -u +%FT%TZ)"' EXIT
[ -d inst/nes ] || ./inst_c03.sh make
./inst_c03.sh start || exit 1
cpu() { ps -o times= -p $(cat inst/nes.pid); }
run() {  # name, args...
  local name=$1; shift; local c0=$(cpu) t0=$(date +%s)
  nice -n 10 $PY run_nes.py "$@" || { echo "$name FAILED"; exit 1; }
  echo "$name wall_s $(( $(date +%s)-t0 )) nes_cpu_s_before $c0 after $(cpu)" | tee -a runs/cpu_log.txt
}
case $1 in
smoke) run smoke_s1 1 runs/smoke_s1 --ntrials 60
       python3 compare_standin.py runs/smoke_s1 offline/pred 1 ;;
vm)    run vm_s1 1 runs/vm_s1 --vm
       nice -n 10 python3 analysis/vm_nes.py runs/vm_s1 analysis/vm_nes.json ;;
full)  for s in 1 2 3; do run full_s$s $s runs/full_s$s; python3 compare_standin.py runs/full_s$s offline/pred $s | head -4; done
       python3 -c "import json; json.dump([dict(trials='runs/full_s%d/trials.json'%s,spikes='runs/full_s%d/spikes.json'%s) for s in (1,2,3)],open('runs/pairs.json','w'))"
       python3 ../c00_shared/fscore_curve.py runs/pairs.json - criteria.json runs/score_pooled > /dev/null
       for s in 1 2 3; do python3 ../c00_shared/fscore_curve.py runs/full_s$s/trials.json runs/full_s$s/spikes.json criteria.json runs/score_s$s > /dev/null; done
       python3 analysis/speed.py runs/score_pooled/score.json runs/speed.json > /dev/null ;;
esac
echo ALL DONE
