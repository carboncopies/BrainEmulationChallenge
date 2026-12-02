#!/usr/bin/env python3
"""W3 step 2: selected-set d_min, d uncapped. usage: pred.py WORKER NWORKERS. Writes pred_<w>.json. Offline, 1 thread."""
import os, sys, json, itertools, time
os.environ['OMP_NUM_THREADS'] = '1'; os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
from gen import *   # lib: best_set (uncapped: score = min input + 0.05 sum), gen, pooled
F5 = pooled(['regrow_s12345', 'regrow_s23456', 'regrow_s34567']); F10 = pooled(['final_s12345', 'final_s23456', 'final_s34567', 'c1f_r1', 'c1f_r2', 'c1f_r3'])
RESTARTS = int(os.environ.get('RESTARTS', 10))
def geom(N): return (183., 38.) if N <= 128 else (200., 50.)
def run_sim(N, p, K, rep):
    rs = np.random.RandomState(abs(hash(('w3', N, int(p * 100), K, rep))) % 2 ** 31)
    R, T = geom(N); G = gen(N, rs, F10 if p >= 0.08 else F5, p=p, R=R, T=T); A = (G > 0).astype(float)
    r = best_set(A, K, rs, RESTARTS); S = r['P']; d = A[np.ix_(S, S)].sum(0)
    return dict(N=N, p=p, K=K, rep=rep, p_real=float(A.sum() / (N * (N - 1))), dmin=int(d.min()), dmean=float(d.mean()), p5=float(np.percentile(d, 5)))
def run_real(name, K):
    d = json.load(open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/farm/k40/jobs/%s/viz/sample_0000.json' % name))
    ty = np.array([n['soma_type'] for n in d['neurons']]); PYR = [int(i) for i in np.where(ty == 1)[0]]; ix = {c: i for i, c in enumerate(PYR)}; n = len(PYR)
    A = np.zeros((n, n))
    for c in d['connections']:
        if c['type'] == 1 and c['pre'] in ix and c['post'] in ix: A[ix[c['pre']], ix[c['post']]] = 1
    rs = np.random.RandomState(7); r = best_set(A, K, rs, RESTARTS); S = r['P']; dd = A[np.ix_(S, S)].sum(0)
    return dict(real=name, N=n, p=float(A.sum() / (n * (n - 1))), K=K, dmin=int(dd.min()), dmean=float(dd.mean()), p5=float(np.percentile(dd, 5)))
if __name__ == '__main__':
    w, nw = int(sys.argv[1]), int(sys.argv[2]); jobs = []
    for K in (30, 40, 50, 60, 80, 100):
        for nm in ('K128_1', 'K128_2', 'K128_3'): jobs.append(('real', nm, K))
    for N in (128, 300, 500):
        for p in (0.06, 0.08, 0.10, 0.13, 0.15):
            for K in (30, 40, 50, 60, 80, 100):
                for rep in range(5): jobs.append(('sim', N, p, K, rep))
    out = []; t0 = time.time()
    for i, j in enumerate(jobs):
        if i % nw != w: continue
        out.append(run_real(j[1], j[2]) if j[0] == 'real' else run_sim(*j[1:]))
        json.dump(out, open('pred_%d.json' % w, 'w'))
        print(i, len(jobs), round(time.time() - t0), out[-1], flush=True)
