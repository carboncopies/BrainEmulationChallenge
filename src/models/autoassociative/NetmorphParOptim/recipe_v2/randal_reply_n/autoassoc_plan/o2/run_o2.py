"""O-2 runner (PREREG_O2.md). Usage: python run_o2.py [smoke]. Writes results_o2.json (or smoke.json)."""
import numpy as np, json, sys, time, os
from multiprocessing import Pool
import o2lib

BG = o2lib.base_graphs()
CONDS = [(0.75, 19), (0.5, 19), (0.75, 16), (0.75, 23)]   # main, cue 50 %, G 16 (M median), G 23 (E, +20 %)


def job(a):
    h, base, emax, draw, c, Gn = a
    G0 = BG[(h, base)]; G, rem = o2lib.trim(G0, emax, draw, h)
    t = time.time(); r = o2lib.capacity(G, h, c, Gn)
    inn0 = G0.sum(0); inn = G.sum(0)
    r.update(h=h, base=base, emax=emax, draw=draw, c=c, G=Gn, n_removed=len(rem), nS_removed=float(sum(x[2] for x in rem)),
             frac_E_removed=float(sum(x[2] for x in rem) / G0.sum()), cells_trimmed=int((inn0 > (emax or 1e9) + 1e-9).sum()),
             in_max=float(inn.max()), p=float((G > 0).sum() / (128 * 127)), secs=time.time() - t)
    return r


if __name__ == '__main__':
    smoke = len(sys.argv) > 1 and sys.argv[1] == 'smoke'
    if smoke:
        jobs = [('H2', 'a_m2', None, 0, 0.75, 19)]
    else:
        jobs = []
        for (c, Gn) in CONDS:
            for h in o2lib.NETS:
                for base in o2lib.BASE:
                    for emax in o2lib.EMAX:
                        for draw in (o2lib.DRAWS if emax else [0]):
                            jobs.append((h, base, emax, draw, c, Gn))
    NW = int(os.environ.get('NWORK', '16')); t = time.time()
    print('jobs', len(jobs), 'workers', NW, flush=True)
    out = []
    with Pool(NW) as P:
        for k, r in enumerate(P.imap_unordered(job, jobs)):
            out.append(r)
            if k % 20 == 0: print('done', k + 1, '/', len(jobs), '%.0f s' % (time.time() - t), flush=True)
    json.dump(out, open('smoke.json' if smoke else 'results_o2.json', 'w'))
    print('ALL DONE', len(out), '%.0f s' % (time.time() - t), flush=True)
