"""stage 2: fixed finalist list from Stage-1 (training) results only -> held-out evaluation (6/class seed 901 = PASS test; 30/class seed 902). usage: stage2.py"""
import json, glob, time, numpy as np
from multiprocessing import Pool
from nclib import *
from sweep import ok, SEEDS
def score(r):
    s = 0.
    for sd in SEEDS:
        a = r[str(sd)]; s += min(a['p75']['comp_end'] / 8, 1) + min(a['p50']['comp_end'] / 4, 1) - a['p25']['anyunc'] / 4 - a['p1']['anyunc'] / 4
    return s
def job(r):
    out = dict(fam=r['fam'], kw=r['kw'], des=r['des'], f=r['f'], r=r['r'], train=dict((str(s), r[str(s)]) for s in SEEDS))
    for tag, per, cs in (('h6', 6, 901), ('h30', 30, 902)):
        out[tag] = {}
        for sd in SEEDS:
            cl, meta = cues(sd, per, cs); out[tag][str(sd)] = evaluate(sd, r['des'], r['f'], r['kw'], cl, meta, r=r['r'])
    return out
if __name__ == '__main__':
    fin = []
    for fam in ('M0', 'M1', 'M2', 'M3', 'M4', 'M5'):
        res = json.load(open('res_%s.json' % fam)); res.sort(key=lambda r: -score(r)); fin += res[:30]
        fin += [r for r in res[30:] if ok(r['66666']) and ok(r['77777'])][:200]
    json.dump([dict(fam=r['fam'], kw=r['kw'], des=r['des'], f=r['f'], r=r['r'], train_score=score(r)) for r in fin], open('finalists.json', 'w'))
    t = time.time(); print(len(fin), 'finalists', flush=True)
    with Pool(16) as p: out = p.map(job, fin, chunksize=2)
    json.dump(out, open('stage2.json', 'w')); print('done %.0fs' % (time.time() - t))
