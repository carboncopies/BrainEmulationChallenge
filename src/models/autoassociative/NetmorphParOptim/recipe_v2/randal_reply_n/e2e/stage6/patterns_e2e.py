#!/usr/bin/env python3
"""Patterns for the e2e STDP test, with the stdp_lif allocation code unchanged (offline_patterns.dense_pattern, same seeding scheme).
usage: patterns_e2e.py OUT.json KEY=VIZDUMP [KEY=VIZDUMP ...]   (G = grown pair g_peak_sum, recipelib.Dump)"""
import sys, json, zlib, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_lif'); sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe')
import offline_patterns as OP
out = {}
for kv in sys.argv[2:]:
    key, dump = kv.split('=', 1); dj = json.load(open(dump)); N = len(dj['neurons'])
    types = np.array([n['soma_type'] for n in dj['neurons']]); PYR = [int(i) for i in np.where(types == 1)[0]]
    G = np.zeros((N, N))
    for c in dj['connections']:
        if c['type'] == 1: G[c['pre'], c['post']] += c['g_peak_sum']   # AMPA pair conductance (as recipelib.Dump.G)
    assert len(PYR) == 96, len(PYR)
    rs = np.random.RandomState(zlib.crc32(('stdp_lif-' + key).encode()) & 0x7fffffff)
    A = OP.dense_pattern(G, PYR, rs); B = OP.dense_pattern(G, [c for c in PYR if c not in A], rs)
    rr = np.random.RandomState(zlib.crc32(('stdp_lif-rand-' + key).encode()) & 0x7fffffff); perm = [PYR[i] for i in rr.permutation(96)]
    sets = dict(PA=[A, B], PR=[sorted(int(x) for x in perm[:8]), sorted(int(x) for x in perm[8:16])])
    out[key] = {sn: dict(patterns=p, pairs_present=[int((G[np.ix_(P, P)] > 0).sum()) for P in p],
                         min_member_ceiling_input=[round(float(G[np.ix_(P, P)].sum(0).min()), 2) for P in p]) for sn, p in sets.items()}
    out[key]['pyramidal_ids'] = PYR
    print(key, out[key]['PA'], out[key]['PR']['pairs_present'])
json.dump(out, open(sys.argv[1], 'w'), indent=1)
