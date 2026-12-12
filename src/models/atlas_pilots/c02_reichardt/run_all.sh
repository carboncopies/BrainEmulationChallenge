#!/bin/bash
# c02 full runs: seeds 1-3 sequentially (one sim at a time), then score. Logs NES CPU seconds per run.
cd /home/johnjose/cos/netmorph_work/atlas_circuits/c02_reichardt
PY=/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for s in 1 2 3; do
  c0=$(ps -o times= -p $(cat inst/nes.pid)); t0=$(date +%s)
  nice -n 10 $PY run_nes.py $s runs/full_s$s || { echo "seed $s FAILED"; exit 1; }
  c1=$(ps -o times= -p $(cat inst/nes.pid)); echo "seed $s wall_s $(( $(date +%s)-t0 )) nes_cpu_s_before $c0 after $c1" | tee -a runs/cpu_log.txt
  python3 compare_standin.py runs/full_s$s offline/pred $s | head -3
done
python3 -c "import json; json.dump([dict(trials='runs/full_s%d/trials.json'%s,spikes='runs/full_s%d/spikes.json'%s) for s in (1,2,3)],open('runs/pairs.json','w'))"
python3 ../c00_shared/fscore_curve.py runs/pairs.json - criteria.json runs/score_pooled > /dev/null
for s in 1 2 3; do python3 ../c00_shared/fscore_curve.py runs/full_s$s/trials.json runs/full_s$s/spikes.json criteria.json runs/score_s$s > /dev/null; done
echo ALL DONE
