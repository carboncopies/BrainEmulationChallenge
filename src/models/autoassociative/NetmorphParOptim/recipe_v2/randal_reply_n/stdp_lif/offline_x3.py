#!/usr/bin/env python3
"""Offline only: same pattern allocation + threshold-model predictions as offline_patterns.py on morph_tests2 x3 (288 Pyr + 60 Int) s66666
dumps (batch_i0_b0 viz: sample_0000 = x3_dm09, sample_0001 = x3_dm01). Their NES model files were not kept, so no simulation."""
import sys, json, zlib, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe'); sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_lif')
import recipelib as L, offline_patterns as OP
OP.NP = 288; out = {}
for arm, s in (('x3_dm09', '0000'), ('x3_dm01', '0001')):
    D = L.Dump('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/morph_tests2/batch_i0_b0/viz/sample_%s.json' % s); G = D.G[:288, :288].copy()
    rs = np.random.RandomState(zlib.crc32(('stdp_lif-' + arm).encode()) & 0x7fffffff)
    A = OP.dense_pattern(G, range(288), rs); B = OP.dense_pattern(G, [c for c in range(288) if c not in A], rs)
    rr = np.random.RandomState(zlib.crc32(('stdp_lif-rand-' + arm).encode()) & 0x7fffffff); perm = rr.permutation(288)
    o = dict(p_pyrpyr=round(float((G > 0).sum() / (288 * 287)), 4), mean_G_connected=round(float(G[G > 0].mean()), 3))
    for sn, pats in (('PA', [A, B]), ('PR', [sorted(int(x) for x in perm[:8]), sorted(int(x) for x in perm[8:16])])):
        o[sn] = dict(patterns=pats, pairs_present=[int((G[np.ix_(P, P)] > 0).sum()) for P in pats], min_member_ceiling_input=[round(float(G[np.ix_(P, P)].sum(0).min()), 2) for P in pats])
        for mode in ('FWD', 'BOTH'):
            F = OP.learned(G, pats, mode)
            for T in (16.5, 13.8):
                r = OP.evaluate(F, pats, T); o[sn]['%s_T%s' % (mode, T)] = {k: '%d/%d' % (r['P0_' + k]['complete'] + r['P1_' + k]['complete'], r['P0_' + k]['n'] + r['P1_' + k]['n']) for k in ('p75', 'p50', 'p25')}
    out[arm] = o; print(arm, json.dumps(o, default=int))
json.dump(out, open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_lif/offline_x3.json', 'w'), indent=1, default=int)
