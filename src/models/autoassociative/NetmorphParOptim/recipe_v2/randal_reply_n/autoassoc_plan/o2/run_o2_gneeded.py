"""POST HOC, exploratory (E), PROTOCOL v2: O-2 capacity sweep rerun at the measured G_needed from R2 (J1, John approved 2026-12-18).
Same method, arms, trims, draws and verdict rule as the frozen PREREG_O2 (run_o2.job / o2lib unchanged); only the G_needed values differ:
13.72 nS (R2 H'1 median G90) and 14.7 nS (sensitivity: R2 upper bound on H'2/H'3), cue 0.75. Writes results_o2_gneeded.json."""
import json, sys, time, os
from multiprocessing import Pool
import o2lib
from run_o2 import job   # identical job function as the frozen run (trim + capacity)

CONDS = [(0.75, 13.72), (0.75, 14.7)]

if __name__ == '__main__':
    jobs = [(h, base, emax, draw, c, Gn) for (c, Gn) in CONDS for h in o2lib.NETS for base in o2lib.BASE
            for emax in o2lib.EMAX for draw in (o2lib.DRAWS if emax else [0])]
    NW = int(os.environ.get('NWORK', '8')); t = time.time()
    print('jobs', len(jobs), 'workers', NW, flush=True)
    out = []
    with Pool(NW) as P:
        for k, r in enumerate(P.imap_unordered(job, jobs)):
            out.append(r)
            if k % 20 == 0: print('done', k + 1, '/', len(jobs), '%.0f s' % (time.time() - t), flush=True)
    json.dump(out, open('results_o2_gneeded.json', 'w'))
    print('ALL DONE', len(out), '%.0f s' % (time.time() - t), flush=True)
