#!/usr/bin/env python3
"""bestset_p20.py NAME [--seed S] [--restarts 200]: ADDENDUM 6 selection. Pyr->Pyr contact graph of the saved NES model (viz dump, type-1 connections), d uncapped.
Objective: maximise p20-d = the member in-degree at rank ceil(0.2K) from the bottom, tie-break mean d. Local search surrogate: (sum of the ceil(0.2K) smallest d) + 0.05 x sum d,
swap search over all candidates, >= 200 restarts, final sets ranked by (p20-d, mean d). K in {30,40,50,60,80,100}; K* = largest K with p20-d >= 8, else highest p20-d (floor 6).
Writes memories_p20/<name>_K<K>.json, <name>_Kstar.json and a line in BESTSET.md."""
import os, sys, json, glob, time, math
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; GR = RN + 'overnight/grow/'; H = RN + 'overnight/check/'
name = sys.argv[1]; seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 20261127
R = int(sys.argv[sys.argv.index('--restarts') + 1]) if '--restarts' in sys.argv else 200
vd = None; card = GR + 'cards/%s.json' % name
if os.path.exists(card): vd = json.load(open(card)).get('viz')
if not vd or not os.path.exists(vd): vd = (glob.glob(GR + 'farm/*/jobs/%s/viz/sample_0000.json' % name) or [None])[0]
assert vd, 'no viz dump for ' + name
d = json.load(open(vd)); ty = np.array([n['soma_type'] for n in d['neurons']]); PYR = [int(i) for i in np.where(ty == 1)[0]]; ix = {c: i for i, c in enumerate(PYR)}; n = len(PYR)
A = np.zeros((n, n), dtype=np.int16)
for c in d['connections']:
    if c['type'] == 1 and c['pre'] in ix and c['post'] in ix: A[ix[c['pre']], ix[c['post']]] = 1
p = float(A.sum() / (n * (n - 1)))
def p20(dd, r): return int(np.sort(dd)[r - 1])
def search(K, rs):
    r = math.ceil(0.2 * K); best = None
    def J(M):                                    # M (..., K) member d vectors -> surrogate
        return np.partition(M, r - 1, axis=-1)[..., :r].sum(-1) + 0.05 * M.sum(-1)
    for rep in range(R):
        S = list(rs.choice(n, K, replace=False)); cur = float(J(A[np.ix_(S, S)].sum(0)))
        for it in range(400):
            Sa = np.array(S); dd = A[np.ix_(S, S)].sum(0); order = np.argsort(dd)[:10]; imp = False
            for wi in order:
                keep = np.delete(Sa, wi); dk = dd[np.arange(K) != wi] - A[Sa[wi], keep]
                M = np.concatenate([dk[None, :] + A[:, keep], A[keep, :].sum(0)[:, None]], axis=1)     # (n, K)
                sc = J(M); sc[keep] = -1e9; sc[Sa[wi]] = -1e9; c = int(np.argmax(sc))
                if sc[c] > cur + 1e-9: S[wi] = c; cur = float(sc[c]); imp = True; break
            if not imp: break
        d2 = A[np.ix_(S, S)].sum(0); key = (p20(d2, r), float(d2.mean()))
        if best is None or key > best[0]: best = (key, sorted(S))
    return best[1], r
line = []; rows = {}
for K in (30, 40, 50, 60, 80, 100):
    if K >= n: continue
    t = time.time(); S, r = search(K, np.random.RandomState(seed + K)); dd = A[np.ix_(S, S)].sum(0)
    rec = dict(name=name, K=K, members_nes_ids=[int(PYR[i]) for i in S], members_pyr_index=[int(i) for i in S], d_per_member=[int(x) for x in dd], d_min=int(dd.min()),
               n_members_d_lt6=int((dd < 6).sum()), d_mean=float(dd.mean()), p20_rank=r, p20_d=p20(dd, r), p=p, n_pyr=n, search_seed=seed + K, base_seed=seed, restarts=R,
               objective='ADDENDUM 6: max d at rank ceil(0.2K) from bottom, tie-break mean d; surrogate = sum of r smallest d + 0.05 sum d; d uncapped', viz=vd, wall_s=round(time.time() - t, 1))
    json.dump(rec, open(H + 'memories_p20/%s_K%d.json' % (name, K), 'w'), indent=1); rows[K] = rec
    line.append('K%d p20-d %d (d_min %d, %d<6, mean %.1f)' % (K, rec['p20_d'], rec['d_min'], rec['n_members_d_lt6'], rec['d_mean'])); print(name, line[-1], flush=True)
ok = [K for K in rows if rows[K]['p20_d'] >= 8]
Ks = max(ok) if ok else max(rows, key=lambda K: (rows[K]['p20_d'], rows[K]['d_mean'], K))
floor = rows[Ks]['p20_d'] >= 6
json.dump(dict(name=name, Kstar=Ks, p20_d=rows[Ks]['p20_d'], rule='largest K with p20-d>=8 else highest p20-d; floor 6', floor_met=floor, p=p, d_min=rows[Ks]['d_min'], n_d_lt6=rows[Ks]['n_members_d_lt6']), open(H + 'memories_p20/%s_Kstar.json' % name, 'w'), indent=1)
open(H + 'BESTSET.md', 'a').write('- ADDENDUM 6 p20: %s (p %.3f, %d pyr, seed %d, %d restarts): %s => **K* %d, p20-d %d, floor 6 %s**\n' % (name, p, n, seed, R, '; '.join(line), Ks, rows[Ks]['p20_d'], 'MET' if floor else 'NOT met'))
