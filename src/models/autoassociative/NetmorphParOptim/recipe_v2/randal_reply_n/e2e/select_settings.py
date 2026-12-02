#!/usr/bin/env python3
"""Stage 4 selection (C1f + final network). Uses ONLY training growths (i % 5 != 4); holdout and later growths never enter.
1. Full target set (preregistered): report its feasible fraction under the training GPs (expected 0).
2. Reachable compromise region: the strictest of the ladder below whose feasible fraction under the training GPs is >= 1%
   (rule fixed here, before the C1f growths).
3. Pick 6 settings by max P(in region) (GP posterior), greedy with min distance 0.15 in scaled input space.
   The top 3 are grown with new seeds (C1f); the top 1 is the final-network setting (seeds 12345, 23456, 34567).
Writes selection.json. usage: select_settings.py"""
import json, os, sys, numpy as np
from scipy.stats import norm
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import surrogate as S   # loads C_samples GP code
CA = S.CA
E4LEN = 19960
FULL = {'p_PP': (0.009, 0.10), 'spp_IP': (4.0, 1e9), 'reach_I': (390, 870), 'logball': (np.log10(0.5), np.log10(2.0)),
        'len_ax_P': (0.5 * E4LEN, 2 * E4LEN), 'len_ax_I': (21000, 59000)}
LADDER = []   # E3: growth-side targets only (reach, ball, lengths); p_PP and spp_IP are set afterwards by the D_synmax scan (C2)
for rmin in (390, 370, 350, 330, 300, 270):
    for bmax in (2, 5, 10, 20, 50, 100):
        LADDER.append((None, rmin, bmax, None))
LADDER.sort(key=lambda t: (390 - t[1]) / 90.0 + np.log10(t[2] / 2.0) / np.log10(25.0))


def region(t):
    p, rmin, bmax, smin = t
    return {'reach_I': (rmin, 870), 'logball': (np.log10(0.5), np.log10(bmax)), 'len_ax_P': FULL['len_ax_P'], 'len_ax_I': FULL['len_ax_I']}


if __name__ == '__main__':
    ids, X, Y = S.load(); idx = np.array([int(s[1:]) for s in ids]); tr = idx % 5 != 4
    gps = {k: CA.GP(X[tr], Y[k][tr], restarts=3) for k in FULL}
    rng = np.random.default_rng(7); G = rng.uniform(size=(60000, X.shape[1]))
    M = {k: gps[k].predict(G, return_sd=True) for k in FULL}
    def frac(reg): return float(np.mean(np.all([(M[k][0] >= lo) & (M[k][0] <= hi) for k, (lo, hi) in reg.items()], 0)))
    out = dict(n_train=int(tr.sum()), full_target_fraction=frac(FULL),
               per_target_fraction={k: frac({k: v}) for k, v in FULL.items()})
    chosen = None
    for t in LADDER:
        f = frac(region(t))
        if f >= 0.01:
            chosen = t; out['region_rule'] = dict(reach_min=t[1], ball_max=t[2], lengths='plausible', fraction=f, note='E3: p_PP and spp_IP left to the D_synmax scan'); break
    reg = region(chosen)
    pf = np.ones(len(G))
    for k, (lo, hi) in reg.items():
        m, sd = M[k]; pf *= norm.cdf((hi - m) / sd) - norm.cdf((lo - m) / sd)
    order = np.argsort(-pf); picks = []
    for i in order:
        if all(np.linalg.norm(G[i] - G[j]) >= 0.15 for j in picks):
            picks.append(i)
        if len(picks) == 6: break
    def unscale(z):
        v = {}
        for (name, lo, hi, lg), zz in zip(S.INPUTS, z):
            x = np.exp(np.log(lo) + zz * (np.log(hi) - np.log(lo))) if lg else lo + zz * (hi - lo)
            v[name] = int(round(x)) if name in ('shape.radius', 'shape.thickness', 'days', 'minneuronseparation') else round(float(x), 4)
        return v
    out['picks'] = [dict(rank=r + 1, p_in_region=float(pf[i]), setting=unscale(G[i]),
                         predicted={k: float(M[k][0][i]) for k in FULL}) for r, i in enumerate(picks)]
    json.dump(out, open(os.path.join(H, 'selection.json'), 'w'), indent=1)
    print(json.dumps(dict(full=out['full_target_fraction'], per=out['per_target_fraction'], rule=out['region_rule']), indent=1))
    for p in out['picks']: print(p['rank'], round(p['p_in_region'], 3), p['setting'], {k: round(v, 3) for k, v in p['predicted'].items()})
