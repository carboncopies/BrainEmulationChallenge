"""stage 1 screening sweeps. usage: sweep.py FAMILY  (writes res_FAMILY.json). <=16 processes."""
import sys, json, itertools, time, numpy as np
from multiprocessing import Pool
from nclib import *
DES = [('BASE', 1.0), ('CASC', 1.0), ('E20', 0.8), ('E20', 0.9), ('E20', 1.0)]; RS = (0.56, 1.0); SEEDS = (66666, 77777)
SAHP0 = rn.SAHP0
def grid(fam):
    L = []
    if fam == 'M1':
        for U, tr, nm in itertools.product((.2, .3, .4, .5, .6), (100, 200, 400, 800), (False, True)): L.append(dict(std=(U, tr, nm)))
    if fam == 'M2':
        for (g, gm), dc, rs_ in itertools.product(((2, 4), (3, 6), (4, 8)), (300, 600, 1000, 1500), ('TOVM', 'AFTER')): L.append(dict(sahp=(30., float(dc), float(g), float(gm)), reset=rs_))
    if fam == 'M3':
        for k, d, dc in itertools.product((.05, .1, .2, .4), (20, 40, 60), (100, 200, 300)): L.append(dict(gabab=(k, float(d), 30., float(dc), 6.)))
    if fam == 'M4':
        for a, t in itertools.product((1, 2, 4, 6), (50, 100, 200, 400)): L.append(dict(tha=(float(a), float(t))))
    if fam == 'M0': L.append({})
    if fam == 'M5':
        rs = np.random.RandomState(5); 
        while len(L) < 1500:
            kw = {}; on = rs.rand(4) < 0.5
            if on.sum() < 2: continue
            if on[0]: kw['std'] = (float(rs.choice((.2, .3, .4, .5, .6))), float(rs.choice((100, 200, 400, 800))), bool(rs.rand() < .5))
            if on[1]: g, gm = ((2, 4), (3, 6), (4, 8))[rs.randint(3)]; kw['sahp'] = (30., float(rs.choice((300, 600, 1000, 1500))), float(g), float(gm)); kw['reset'] = str(rs.choice(('TOVM', 'AFTER')))
            if on[2]: kw['gabab'] = (float(rs.choice((.05, .1, .2, .4))), float(rs.choice((20, 40, 60))), 30., float(rs.choice((100, 200, 300))), 6.)
            if on[3]: kw['tha'] = (float(rs.choice((1, 2, 4, 6))), float(rs.choice((50, 100, 200, 400))))
            L.append(kw)
    return L
def job(a):
    fam, i, kw, dn, f, r = a; row = dict(fam=fam, i=i, kw=kw, des=dn, f=f, r=r)
    for sd in SEEDS:
        cl, meta = cues(sd, 8, 101); row[str(sd)] = evaluate(sd, dn, f, kw, cl, meta, r=r)
    return row
def ok(a):  # screening pass (8 per class)
    return a['p75']['comp_end'] >= 7 and a['p50']['comp_end'] >= 4 and a['p25']['anyunc'] == 0 and a['p1']['anyunc'] == 0
if __name__ == '__main__':
    fam = sys.argv[1]; G = grid(fam); jobs = [(fam, i, kw, dn, f, r) for i, kw in enumerate(G) for dn, f in DES for r in RS]
    t = time.time(); print(fam, len(jobs), 'jobs', flush=True)
    with Pool(16) as p: res = p.map(job, jobs, chunksize=4)
    json.dump(res, open('res_%s.json' % fam, 'w'))
    npass = sum(ok(r[str(66666)]) and ok(r[str(77777)]) for r in res); print(fam, 'done %.0fs' % (time.time() - t), 'screen-pass both:', npass, flush=True)
