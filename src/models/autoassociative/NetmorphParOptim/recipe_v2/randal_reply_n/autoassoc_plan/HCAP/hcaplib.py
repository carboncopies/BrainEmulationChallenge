"""HCAP (PREREG_HCAP.md): distinct-pattern O-2 capacity and H-cap graph transforms. Offline only (E).

capacity_distinct(): o2lib.capacity (frozen O-2) with ONE added rule: a memory counts only if its stored pattern E has Jaccard < JTHR (0.5,
the ND n_attr threshold, DEVIATIONS ND-1) with every pattern already stored. Everything else is o2lib's: candidates (o2lib.candidates),
recruitment/evaluation/checks/pair_distinct (elib, unchanged), sort order, K_min 13, max_rej 30 (counted on check / pair_distinct
failures only), P_stop 6.
  Duplicate handling (so one attractor cannot use up max_rej):
   (a) pre-skip: a candidate whose single-memory pattern (recruited alone, already computed for ranking) has J >= JTHR with a stored pattern
       is skipped without a trial (counted in reasons['dup_skip']);
   (b) after the trial recruitment (with the stored patterns' potentiation), J >= JTHR with a stored pattern rejects the trial
       (reasons['pattern_distinct']); at most MAX_DUP such rejections, then the search stops.
  The returned mems satisfy pairwise J < JTHR by construction (asserted).

H-cap transforms (all whole-pair removals or per-pair caps on G[pre, post] = AMPAR contacts x 0.98 nS):
  load(G, emax, draw, k)  = o2lib.trim (CAP-03b in-load cap, seeded random whole pairs), network name o2lib.NETS[k]
  indeg(G, K, draw, k)    = each post cell keeps at most K presynaptic partners (seeded random order of removal)
  outdeg(G, K, draw, k)   = each pre cell keeps at most K postsynaptic partners (seeded random order of removal)
  spp(G, s)               = contacts per pair capped at s (min(n, s)); s = 2 is the corrected A-08 bound
  spp2_indeg / spp2_load  = spp(G, 2) then indeg / load
Rules: D = capacity_distinct(seed_disjoint=True) (primary, John's approved fix); D2 = seed_disjoint=False (secondary, my addition)."""
import sys, itertools, numpy as np
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'autoassoc_plan/o2'); sys.path.insert(0, RN + 'engram_j'); sys.path.insert(0, RN + 'design_i')
import elib, o2lib
JTHR = 0.5
MAX_DUP = 60
GU = 0.98


def jac(a, b):
    a, b = set(a), set(b); return len(a & b) / max(len(a | b), 1)


def singles(G, h, c, Gn, wf=0.1, mode='cum', K_min=13, cands_in=None):
    """o2lib.capacity's first stage, unchanged: every candidate seed recruited and evaluated alone, then sorted (pass, size, jaccard)."""
    cands = []
    for typ, K0, E0 in (cands_in if cands_in is not None else o2lib.candidates(G, h)):
        E, _ = elib.recruit(G, E0, c, Gn, wf, mode=mode, seed=K0)
        ev = elib.evaluate(G, [E], 0, c, Gn, wf, mode=mode, R=400)
        ck = elib.checks(ev, K_min)
        cands.append((all(ck.values()), ev['size'], ev['jaccard'], typ, K0, E0, E))
    cands.sort(key=lambda x: (-x[0], -x[1], -x[2]))
    return cands


def n_attr(cands):
    S = []
    for x in cands:
        if x[0] and all(jac(x[6], s) < JTHR for s in S): S.append(x[6])
    return len(S)


def select(G, cands, c, Gn, wf=0.1, mode='cum', K_min=13, max_rej=30, P_stop=6, seed_disjoint=True):
    """o2lib.capacity's second stage plus the distinct-pattern rule. seed_disjoint=True is rule D (o2lib's seed-disjointness kept);
    False is rule D2 (seeds may overlap earlier seeds; distinctness is enforced on the stored patterns only)."""
    mems, used, rej, log = [], set(), 0, []
    reasons = {'checks': 0, 'pair_distinct': 0, 'pattern_distinct': 0, 'dup_skip': 0, 'seed_overlap': 0}
    for ok, sz, jc, typ, K0, E0, Es in cands:
        if not ok or rej >= max_rej or len(mems) >= P_stop or reasons['pattern_distinct'] >= MAX_DUP: break
        if seed_disjoint and used & set(E0): reasons['seed_overlap'] += 1; continue
        if any(jac(Es, m) >= JTHR for m in mems): reasons['dup_skip'] += 1; continue
        E, _ = elib.recruit(G, E0, c, Gn, wf, others=mems, mode=mode, seed=K0)
        if any(jac(E, m) >= JTHR for m in mems): reasons['pattern_distinct'] += 1; continue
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
                            pcomp=[e['p_complete'] for e in evs], jac=[e['jaccard'] for e in evs], unrel=[e['unrel_frac'] for e in evs],
                            outside=[e['outside'] for e in evs], load_max=[e['load_max'] for e in evs],
                            J_eng_max=max([p['J_eng'] for p in pairs], default=0.0), cross_max=max([p['cross'] for p in pairs], default=0.0)))
        else:
            rej += 1
    JE = [jac(a, b) for a, b in itertools.combinations(mems, 2)]
    assert all(x < JTHR for x in JE)
    union = len(set().union(*[set(m) for m in mems])) if mems else 0
    return dict(capacity=len(mems), rejected=rej, reasons=reasons, union_E=union, JE_max=max(JE, default=0.0),
                mems=[sorted(m) for m in mems], log=log)


def capacity_distinct(G, h, c, Gn, cands_in=None, seed_disjoint=True, **kw):
    cands = singles(G, h, c, Gn, cands_in=cands_in)
    r = select(G, cands, c, Gn, seed_disjoint=seed_disjoint, **kw)
    r.update(n_single_pass=int(sum(x[0] for x in cands)), best_single=int(max(x[1] for x in cands)), n_single_attr=n_attr(cands))
    return r


def load(G, emax, draw, k):
    return o2lib.trim(G, emax, draw, o2lib.NETS[k])


def _deg(G, K, draw, k, axis):
    G = G.copy(); removed = []
    for j in range(len(G)):
        v = G[:, j] if axis == 0 else G[j, :]
        nz = np.where(v > 0)[0]
        if len(nz) <= K: continue
        rs = np.random.RandomState(7919 * (k + 1) + 101 * draw + j + (0 if axis == 0 else 50000))
        rs.shuffle(nz)
        for i in nz[:len(nz) - K]:
            if axis == 0: removed.append((int(i), j, float(G[i, j]))); G[i, j] = 0.0
            else: removed.append((j, int(i), float(G[j, i]))); G[j, i] = 0.0
    return G, removed


def indeg(G, K, draw, k):
    return _deg(G, K, draw, k, 0)


def outdeg(G, K, draw, k):
    return _deg(G, K, draw, k, 1)


def spp(G, s):
    n = np.rint(G / GU); M = np.minimum(n, s) * GU
    rem = [(int(i), int(j), float(G[i, j] - M[i, j])) for i, j in zip(*np.where(M < G - 1e-9))]
    return M, rem


def transform(G, arm, val, draw, k):
    if arm == 'none': return G.copy(), []
    if arm == 'load': return load(G, val, draw, k)
    if arm == 'indeg': return indeg(G, val, draw, k)
    if arm == 'outdeg': return outdeg(G, val, draw, k)
    if arm == 'spp': return spp(G, val)
    if arm == 'spp2_indeg':
        M, r1 = spp(G, 2); T, r2 = indeg(M, val, draw, k); return T, r1 + r2
    if arm == 'spp2_load':
        M, r1 = spp(G, 2); T, r2 = load(M, val, draw, k); return T, r1 + r2
    raise ValueError(arm)
