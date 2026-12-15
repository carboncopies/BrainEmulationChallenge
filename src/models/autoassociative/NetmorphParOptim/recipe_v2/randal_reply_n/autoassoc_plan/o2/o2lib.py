"""O-2: offline multi-memory estimate (P = 1, 3, 5) with CAP-03b trims (H-cap arms). See PREREG_O2.md.
Reuses engram_j/elib.py unchanged (recruitment, outcome engram, four checks, pairwise distinctness).
Changes from engram_j/run_all.py capacity(): (1) candidate seeds include 20 random seeds per K0 as well as cluster seeds from every cell
(engram_j deviation 1b); (2) rejection reasons are logged; (3) graphs may be trimmed by CAP-03b before encoding."""
import numpy as np, itertools, sys
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'engram_j'); sys.path.insert(0, RN + 'design_i')
import elib, dlib

NETS = ['H1', 'H2', 'H3']
K0S = [6, 8, 10, 12]
BASE = ['grown', 'a_m1.5', 'a_m2', 'b2_D0.03', 'b2_D0.05']
EMAX = [None, 240, 150, 100]
DRAWS = [0, 1, 2]


def base_graphs():
    """Same graphs as engram_j: grown, COMP-06 x m, fair (b) (run_b2.py construction, same RandomState(4242+k))."""
    out = {}
    for k, h in enumerate(NETS):
        G = np.load(RN + 'engram_j/G_%s.npy' % h)
        out[(h, 'grown')] = G
        for m in (1.5, 2):
            out[(h, 'a_m%g' % m)] = G * m
        n = np.rint(G / elib.GU); vals = n[n > 0]; cnt = np.load(RN + 'design_i/counts_%s.npz' % h)
        for D in ['0.03', '0.05', '0.1']:   # 0.1 drawn too so the RNG stream matches run_b2.py exactly
            rs = np.random.RandomState(4242 + k); M = n.copy(); new = (cnt['d' + D] > 0) & (n == 0); np.fill_diagonal(new, False)
            M[new] = rs.choice(vals, new.sum())
            if D != '0.1': out[(h, 'b2_D' + D)] = M * elib.GU
    return out


def trim(G, emax, draw, h):
    """CAP-03b: for each post cell j whose input sum (weight 1) exceeds emax, remove whole input pairs in a seeded random order until <= emax."""
    G = G.copy(); removed = []
    if emax is None: return G, removed
    for j in range(len(G)):
        if G[:, j].sum() <= emax + 1e-9: continue
        rs = np.random.RandomState(7919 * (NETS.index(h) + 1) + 101 * draw + j)
        pre = np.where(G[:, j] > 0)[0]; rs.shuffle(pre)
        for i in pre:
            if G[:, j].sum() <= emax + 1e-9: break
            removed.append((int(i), int(j), float(G[i, j]))); G[i, j] = 0.0
    return G, removed


def candidates(G, h):
    C = []
    for K0 in K0S:
        rs = np.random.RandomState(1000 + K0 + 10 * NETS.index(h))
        for r in range(20): C.append(('random', K0, sorted(rs.choice(len(G), K0, replace=False).tolist())))
        for s in range(len(G)): C.append(('cluster', K0, elib.cluster_seed(G, s, K0)))
    return C


def capacity(G, h, c, Gn, wf=0.1, mode='cum', K_min=13, max_rej=30, P_stop=6):
    cands = []
    for typ, K0, E0 in candidates(G, h):
        E, _ = elib.recruit(G, E0, c, Gn, wf, mode=mode, seed=K0)
        ev = elib.evaluate(G, [E], 0, c, Gn, wf, mode=mode, R=400)
        ck = elib.checks(ev, K_min)
        cands.append((all(ck.values()), ev['size'], ev['jaccard'], typ, K0, E0))
    n_single = int(sum(x[0] for x in cands)); best_single = int(max(x[1] for x in cands))
    cands.sort(key=lambda x: (-x[0], -x[1], -x[2]))
    mems, used, rej, log, reasons = [], set(), 0, [], {'checks': 0, 'pair_distinct': 0}
    for ok, sz, jac, typ, K0, E0 in cands:
        if not ok or rej >= max_rej or len(mems) >= P_stop: break
        if used & set(E0): continue
        E, _ = elib.recruit(G, E0, c, Gn, wf, others=mems, mode=mode, seed=K0)
        trial = mems + [E]
        evs = [elib.evaluate(G, trial, i, c, Gn, wf, mode=mode, R=400) for i in range(len(trial))]
        good = all(all(elib.checks(e, K_min).values()) for e in evs)
        if not good: reasons['checks'] += 1
        pairs = []
        if good:
            for i, j in itertools.permutations(range(len(trial)), 2):
                pd = elib.pair_distinct(G, trial, evs, i, j, c, Gn, wf, mode); pairs.append(pd)
                if not pd['ok']: good = False; reasons['pair_distinct'] += 1; break
        if good:
            mems = trial; used |= set(E0)
            log.append(dict(n=len(mems), seed=(typ, K0), sizes=[e['size'] for e in evs], nE=[e['nE'] for e in evs],
                            pcomp=[e['p_complete'] for e in evs], jac=[e['jaccard'] for e in evs],
                            unrel=[e['unrel_frac'] for e in evs], outside=[e['outside'] for e in evs],
                            load_max=[e['load_max'] for e in evs],
                            J_eng_max=max([p['J_eng'] for p in pairs], default=0.0), cross_max=max([p['cross'] for p in pairs], default=0.0)))
        else:
            rej += 1
    union = len(set().union(*[set(m) for m in mems])) if mems else 0
    return dict(capacity=len(mems), n_single_pass=n_single, best_single=best_single, rejected=rej, reasons=reasons,
                union_E=union, mems=[sorted(m) for m in mems], log=log)
