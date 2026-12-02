"""nc_study harness: designs, cue sets, metrics, one-config evaluator (reduced model rn_nc.py; no NES)."""
import os, sys, json, numpy as np
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, R + 'nc_study'); sys.path.insert(0, R + 'math_tests'); sys.path.insert(0, R + 'loopedwsp_scout/stability')
import rn_nc as rn, design_p2 as D
KINDS = (('p75', 13), ('p50', 9), ('p25', 4), ('p1', 1))
_cache = {}
def setup(seed):
    if seed not in _cache:
        key, A, net, pos, G, lo, hi, LH = D.setup(seed); M = R + 'math_tests/'
        des = {'BASE': np.load(M + 'p2_BASEmodel_s%d.npy' % seed), 'CASC': np.load(M + 'p2_CASC_s%d.npy' % seed), 'E20': np.load(M + 'p2_E20_s%d.npy' % seed), 'W13': np.load(M + 'p2_W13_s%d.npy' % seed)}
        _cache[seed] = dict(pos=pos, G=G, lo=lo, hi=hi, des=des)
    return _cache[seed]
def design(seed, name, f=1.0):
    s = setup(seed); Y = s['des'][name]
    return np.where(s['pos'], s['lo'] + f * (Y - s['lo']), 0.), s['G'], s['pos']
def cues(seed, per, rs_seed):
    """per cue-class count; cue times 1.0-2.5 ms (as c11). returns cue list and meta"""
    rs = np.random.RandomState(rs_seed); cl = []; meta = []
    for kind, q in KINDS:
        for t in range(per):
            c = rs.choice(17, q, replace=False); cl.append([(1.0 + 1.5 * rs.rand(), int(i)) for i in c]); meta.append((kind, set(int(i) for i in c)))
    return cl, meta
def measure(Rs, meta, dt):
    t = np.arange(Rs.shape[0]) * dt; out = []
    for e, (kind, cued) in enumerate(meta):
        sp = Rs[:, e, :17] > 0; unc = [i for i in range(17) if i not in cued]
        fired = sp[t <= 31].any(0); comp = all(fired[i] for i in unc); anyunc = bool(sp[:, unc].any()) if unc else False
        last = float(t[np.where(sp.any(1))[0].max()]) if sp.any() else 0.
        out.append(dict(kind=kind, comp=bool(comp), anyunc=anyunc, end=last <= 100., last=last, n=int(sp.sum())))
    return out
def agg(rows):
    a = {k: dict(n=0, comp=0, comp_end=0, anyunc=0, end=0) for k, _ in KINDS}
    for r in rows:
        d = a[r['kind']]; d['n'] += 1; d['comp'] += r['comp']; d['comp_end'] += int(r['comp'] and r['end']); d['anyunc'] += r['anyunc']; d['end'] += r['end']
    return a
def passes(a, n75=5, n50=3, per=6):
    """preregistered pass: 75% >= 5/6 and 50% >= 3/6 completing with end <= 100 ms; 25% and single silent (no uncued member fires)"""
    sc = lambda x: x * per / a['p75']['n']
    return (a['p75']['comp_end'] >= n75 * a['p75']['n'] / per and a['p50']['comp_end'] >= n50 * a['p50']['n'] / per and a['p25']['anyunc'] == 0 and a['p1']['anyunc'] == 0)
def evaluate(seed, dname, f, kw, cl, meta, r=1.0, T=300., dt=0.1):
    Y, G, pos = design(seed, dname, f); XN = np.minimum(r * Y, rn.NMDA_CAP * np.where(pos, G, 0.))
    Rs = rn.sim(Y, XN, cl, T=T, dt=dt, **kw); return agg(measure(Rs, meta, dt))
