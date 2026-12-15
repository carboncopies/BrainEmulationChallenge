"""Task J full run (PREREG.md). Writes results_*.json."""
import numpy as np, json, sys, time, itertools
from multiprocessing import Pool
import elib, dlib

NETS = ['H1', 'H2', 'H3']
K0S = [6, 8, 10, 12]
KMINS = [8, 10, 13, 16, 20, 26]


def graphs():
    out = {}
    for h in NETS:
        G = np.load('G_%s.npy' % h); out[(h, 'grown')] = G
        for m in [1.5, 2, 3]: out[(h, 'a_m%g' % m)] = G * m
        cnt = np.load(dlib.RN + 'design_i/counts_%s.npz' % h)
        for D in ['0.03', '0.05', '0.1']:
            M = np.minimum(cnt['d' + D], 2); out[(h, 'b_D' + D)] = M * elib.GU
    return out


GR = graphs()


def seeds(G, h):
    S = []
    for K0 in K0S:
        rs = np.random.RandomState(1000 + K0 + 10 * NETS.index(h))
        for r in range(20): S.append(('random', K0, sorted(rs.choice(len(G), K0, replace=False).tolist())))
        for s in elib.top_cells(G, 20): S.append(('cluster', K0, elib.cluster_seed(G, int(s), K0)))
    return S


def strip(ev):
    return {k: v for k, v in ev.items() if not k.startswith('_')}


def single(args):
    h, arm, c, Gn, wf, mode, variant, only_cluster = args
    G = GR[(h, arm)]; rows = []
    for typ, K0, E0 in seeds(G, h):
        if only_cluster and typ != 'cluster': continue
        E, hist = elib.recruit(G, E0, c, Gn, wf, mode=mode, variant=variant, seed=K0)
        ev = strip(elib.evaluate(G, [E], 0, c, Gn, wf, mode=mode))
        ev.update(h=h, arm=arm, c=c, G=Gn, wf=wf, mode=mode, variant=variant, seed_type=typ, K0=K0, E0=E0, hist=hist,
                  checks={k: bool(v) for k, v in elib.checks(ev).items()})
        rows.append(ev)
    return rows


def capacity(args):
    h, arm, c, Gn, wf, mode, K_min = args
    G = GR[(h, arm)]
    # candidate seeds: cluster seeds from all cells (ranked by single-memory engram size)
    cands = []
    for s in range(len(G)):
        for K0 in K0S:
            E0 = elib.cluster_seed(G, s, K0)
            E, _ = elib.recruit(G, E0, c, Gn, wf, mode=mode, seed=K0)
            ev = elib.evaluate(G, [E], 0, c, Gn, wf, mode=mode, R=400)
            ok = all(elib.checks(ev, K_min).values())
            cands.append((ok, ev['size'], s, K0, E0))
    cands.sort(key=lambda x: (-x[0], -x[1]))
    mems, seeds_used, rejected, log = [], [], 0, []
    used = set()
    for ok, sz, s, K0, E0 in cands:
        if not ok or rejected >= 30: break
        if used & set(E0): continue
        E, _ = elib.recruit(G, E0, c, Gn, wf, others=mems, mode=mode, seed=K0)
        trial = mems + [E]
        evs = [elib.evaluate(G, trial, i, c, Gn, wf, mode=mode, R=400) for i in range(len(trial))]
        good = all(all(elib.checks(ev, K_min).values()) for ev in evs)
        pairs = []
        if good:
            for i, j in itertools.permutations(range(len(trial)), 2):
                pd = elib.pair_distinct(G, trial, evs, i, j, c, Gn, wf, mode); pairs.append(pd)
                if not pd['ok']: good = False; break
        if good:
            mems = trial; used |= set(E0); seeds_used.append((s, K0))
            log.append(dict(n=len(mems), sizes=[e['size'] for e in evs], pcomp=[e['p_complete'] for e in evs],
                            jac=[e['jaccard'] for e in evs], outside=[e['outside'] for e in evs],
                            unrel=[e['unrel_frac'] for e in evs], nE=[e['nE'] for e in evs],
                            pairs=pairs, load_max=[e['load_max'] for e in evs]))
        else:
            rejected += 1
    final = log[-1] if log else None
    return dict(h=h, arm=arm, c=c, G=Gn, wf=wf, mode=mode, K_min=K_min, capacity=len(mems),
                n_single_pass=int(sum(x[0] for x in cands)), best_single=int(max(x[1] for x in cands)),
                mems=[sorted(m) for m in mems], seeds=seeds_used, final=final)


if __name__ == '__main__':
    t = time.time()
    jobs = []
    ARMS = ['grown', 'a_m1.5', 'a_m2', 'a_m3', 'b_D0.03', 'b_D0.05', 'b_D0.1']
    for h in NETS:
        for c in [0.25, 0.5, 0.75]:
            for Gn in [16, 19, 20]:
                jobs.append((h, 'grown', c, Gn, 0.1, 'cum', 'cue', False))
            jobs += [(h, 'grown', c, 19, 0.0, 'cum', 'cue', True), (h, 'grown', c, 19, 0.1, 'W2', 'cue', True),
                     (h, 'grown', c, 19, 0.1, 'cum', 'full', True)]
            for arm in ARMS[1:]:
                jobs.append((h, arm, c, 19, 0.1, 'cum', 'cue', True))
    with Pool(8) as P:
        res = [r for rr in P.map(single, jobs) for r in rr]
    json.dump(res, open('results_single.json', 'w'))
    print('single done', len(res), time.time() - t, flush=True)
    cj = [(h, arm, c, 19, 0.1, 'cum', 13) for h in NETS for arm in ARMS for c in [0.5, 0.75]]
    with Pool(8) as P:
        cap = P.map(capacity, cj)
    json.dump(cap, open('results_capacity.json', 'w'))
    print('capacity done', time.time() - t, flush=True)
