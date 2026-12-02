#!/usr/bin/env python3
"""bestset.py NAME [--seed S] [--restarts 200]: ADDENDUM 5 search. Pyr->Pyr contact graph of the saved NES model (viz dump, type 1 AMPA connections),
lib.best_set objective = max member min in-degree (d_min), tie-break mean d (0.05 x sum), d UNCAPPED, K in {30,40,50,60,80,100}.
Writes memories_bestset/<NAME>_K<K>.json and appends a line to BESTSET.md."""
import os, sys, json, glob, time
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
from lib import best_set
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; GR = RN + 'overnight/grow/'; H = RN + 'overnight/check/'
name = sys.argv[1]; seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 20261127
R = int(sys.argv[sys.argv.index('--restarts') + 1]) if '--restarts' in sys.argv else 200
vd = None
card = GR + 'cards/%s.json' % name
if os.path.exists(card): vd = json.load(open(card)).get('viz')
if not vd or not os.path.exists(vd): vd = (glob.glob(GR + 'farm/*/jobs/%s/viz/sample_0000.json' % name) or [None])[0]
assert vd, 'no viz dump for ' + name
d = json.load(open(vd)); ty = np.array([n['soma_type'] for n in d['neurons']]); PYR = [int(i) for i in np.where(ty == 1)[0]]; ix = {c: i for i, c in enumerate(PYR)}; n = len(PYR)
A = np.zeros((n, n))
for c in d['connections']:
    if c['type'] == 1 and c['pre'] in ix and c['post'] in ix: A[ix[c['pre']], ix[c['post']]] = 1
p = float(A.sum() / (n * (n - 1))); line = []
Af = A.astype(np.int16)
def smooth(K, rs, restarts, iters=400):
    f = lambda x: -4.0 ** (-x.astype(float)); best = None
    for r in range(restarts):
        S = list(rs.choice(n, K, replace=False)); obj = lambda S: f(Af[np.ix_(S, S)].sum(0)).sum(); cur = obj(S)
        for it in range(iters):
            Sa = np.array(S); dd = Af[np.ix_(S, S)].sum(0); order = np.argsort(dd)[:8]; imp = False
            for wi in order:
                keep = np.delete(Sa, wi); dk = dd[np.arange(K) != wi] - Af[Sa[wi], keep]
                sc = f(dk[None, :] + Af[:, keep]).sum(1) + f(Af[keep, :].sum(0)); sc[keep] = -1e9; sc[Sa[wi]] = -1e9; c = int(np.argmax(sc))
                if sc[c] > cur + 1e-12: S[wi] = c; cur = sc[c]; imp = True; break
            if not imp: break
        d2 = Af[np.ix_(S, S)].sum(0); key = (int(d2.min()), float(d2.mean()))
        if best is None or key > best[0]: best = (key, sorted(S))
    return best[1]
for K in (30, 40, 50, 60, 80, 100):
    if K >= n: continue
    rs = np.random.RandomState(seed + K); t = time.time(); r = best_set(A, K, rs, R); S = r['P']; dd = A[np.ix_(S, S)].sum(0)
    S2 = smooth(K, np.random.RandomState(seed + 7 * K), R); d2 = A[np.ix_(S2, S2)].sum(0)
    lit = (int(dd.min()), float(dd.mean()), S, dd, 'lib.best_set literal'); sm = (int(d2.min()), float(d2.mean()), S2, d2, 'smooth -4^-d local search (same ranking)')
    both = {'literal': (int(dd.min()), float(dd.mean())), 'smooth': (int(d2.min()), float(d2.mean()))}
    if (sm[0], sm[1]) > (lit[0], lit[1]): S, dd, used = S2, d2, 'smooth'
    else: used = 'literal'
    rec = dict(name=name, K=K, members_nes_ids=[int(PYR[i]) for i in S], members_pyr_index=[int(i) for i in S], d_per_member=[int(x) for x in dd], d_min=int(dd.min()), d_mean=float(dd.mean()),
               d_p20=float(np.percentile(dd, 20)), p=p, n_pyr=n, search_seed=seed + K, base_seed=seed, restarts=R, objective='best of: lib.best_set (literal) and smooth -4^-d local search; ranking d_min then mean d; binary Pyr->Pyr, uncapped', used=used, both_d_min_mean=both,
               viz=vd, wall_s=round(time.time() - t, 1))
    json.dump(rec, open(H + 'memories_bestset/%s_K%d.json' % (name, K), 'w'), indent=1, default=int)
    line.append('K%d d_min %d mean %.1f p20 %.1f [lit %d, smooth %d]' % (K, rec['d_min'], rec['d_mean'], rec['d_p20'], both['literal'][0], both['smooth'][0])); print(name, line[-1], flush=True)
open(H + 'BESTSET.md', 'a').write('- %s (p %.3f, %d pyr, seed %d, %d restarts): %s\n' % (name, p, n, seed, R, '; '.join(line)))
