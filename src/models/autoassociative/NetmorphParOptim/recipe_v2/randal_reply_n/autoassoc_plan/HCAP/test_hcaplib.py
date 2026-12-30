"""Unit tests for hcaplib (feasibility, PREREG_HCAP §6). Run: python -I test_hcaplib.py"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hcaplib as H

N = 128


def clique(G, cells, n=6):
    for i in cells:
        for j in cells:
            if i != j: G[i, j] = n * H.GU


def run(G, label):
    rs = np.random.RandomState(5)
    C = [('cluster', K0, H.elib.cluster_seed(G, s, K0)) for K0 in (6, 8) for s in range(0, N, 4)]
    C += [('random', 8, sorted(rs.choice(40, 8, replace=False).tolist())) for _ in range(10)]   # disjoint seeds inside clique 1
    r = H.capacity_distinct(G, 'H1', 0.75, 13.72, cands_in=C)
    print(label, r['capacity'], r['n_single_attr'], r['reasons'], [len(m) for m in r['mems']], round(r['JE_max'], 3)); return r


# 1. one 40-cell clique -> 1 distinct memory, duplicates skipped
G = np.zeros((N, N)); clique(G, range(40)); r1 = run(G, 'one clique')
assert r1['capacity'] == 1 and r1['reasons']['dup_skip'] + r1['reasons']['pattern_distinct'] > 0
# 2. two disjoint 40-cell cliques -> 2
G = np.zeros((N, N)); clique(G, range(40)); clique(G, range(60, 100)); r2 = run(G, 'two cliques')
assert r2['capacity'] == 2 and r2['JE_max'] == 0.0
# 3. frozen o2lib on one clique would count duplicates? (documents the ND-1 artefact class; informational)
# 4. transforms
rs = np.random.RandomState(0); G = rs.poisson(1.2, (N, N)) * H.GU * (rs.rand(N, N) < 0.4); np.fill_diagonal(G, 0)
for arm, val in [('load', 60), ('indeg', 12), ('outdeg', 12), ('spp', 2)]:
    T, rem = H.transform(G, arm, val, 0, 0)
    assert (T <= G + 1e-9).all() and abs(G.sum() - T.sum() - sum(x[2] for x in rem)) < 1e-6
    T2, _ = H.transform(G, arm, val, 0, 0); assert (T == T2).all()   # seeded
    if arm == 'load': assert T.sum(0).max() <= 60 + 1e-9
    if arm == 'indeg': assert (T > 0).sum(0).max() <= 12
    if arm == 'outdeg': assert (T > 0).sum(1).max() <= 12
    if arm == 'spp': assert np.rint(T / H.GU).max() <= 2
    print(arm, val, 'ok', round(1 - T.sum() / G.sum(), 3))
print('ALL TESTS PASS')
# 5. D2 on one clique still 1; D2 ignores seed overlap; composed transforms
G = np.zeros((N, N)); clique(G, range(40)); C = [('cluster', 6, H.elib.cluster_seed(G, s, 6)) for s in range(0, N, 4)]
assert H.capacity_distinct(G, 'H1', 0.75, 13.72, cands_in=C, seed_disjoint=False)['capacity'] == 1
G = np.zeros((N, N)); clique(G, range(40)); clique(G, range(30, 70))   # overlapping cliques J = 10/70
r = H.capacity_distinct(G, 'H1', 0.75, 13.72, cands_in=C, seed_disjoint=False); print('overlap cliques D2', r['capacity'], r['reasons'], round(r['JE_max'], 3))
rs = np.random.RandomState(0); G = rs.poisson(1.2, (N, N)) * H.GU * (rs.rand(N, N) < 0.4); np.fill_diagonal(G, 0)
for arm, val in [('spp2_indeg', 16), ('spp2_load', 60)]:
    T, rem = H.transform(G, arm, val, 0, 0); assert np.rint(T / H.GU).max() <= 2 and abs(G.sum() - T.sum() - sum(x[2] for x in rem)) < 1e-6
print('ALL TESTS PASS (2)')
