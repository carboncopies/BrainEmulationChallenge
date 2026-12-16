"""POST HOC (not preregistered): for the untrimmed P=1 arms at the main condition, which check fails when a second memory is added.
Replays o2lib.capacity's acceptance loop for the first 10 second-memory attempts and records the failing checks per memory."""
import numpy as np, json, sys, itertools
from multiprocessing import Pool
import o2lib, elib
BG = o2lib.base_graphs()
def job(a):
    h, base = a; G = BG[(h, base)]; c, Gn = 0.75, 19
    cands = []
    for typ, K0, E0 in o2lib.candidates(G, h):
        E, _ = elib.recruit(G, E0, c, Gn, 0.1, seed=K0); ev = elib.evaluate(G, [E], 0, c, Gn, 0.1, R=400)
        cands.append((all(elib.checks(ev).values()), ev['size'], ev['jaccard'], typ, K0, E0, E))
    cands.sort(key=lambda x: (-x[0], -x[1], -x[2]))
    first = cands[0]; out = dict(h=h, base=base, first_E=len(first[6]), passing=sum(x[0] for x in cands))
    ok_seeds = [x for x in cands if x[0]]
    out['passing_seeds_overlapping_first_seed'] = sum(bool(set(x[5]) & set(first[5])) for x in ok_seeds[1:])
    out['passing_E_overlap_with_first_E_median'] = float(np.median([len(set(x[6]) & set(first[6])) / len(x[6]) for x in ok_seeds[1:]])) if len(ok_seeds) > 1 else None
    att = []
    for x in ok_seeds[1:]:
        if set(x[5]) & set(first[5]): continue
        E2, _ = elib.recruit(G, x[5], c, Gn, 0.1, others=[first[6]], seed=x[4])
        evs = [elib.evaluate(G, [first[6], E2], i, c, Gn, 0.1, R=400) for i in range(2)]
        att.append(dict(E2=len(E2), shared_with_E1=len(set(E2) & set(first[6])), fails=[[k for k, v in elib.checks(e).items() if not v] for e in evs],
                        sizes=[e['size'] for e in evs], unrel=[round(e['unrel_frac'], 2) for e in evs], jac=[round(e['jaccard'], 2) for e in evs]))
        if len(att) >= 10: break
    out['attempts'] = att; return out
if __name__ == '__main__':
    jobs = [(h, b) for h in o2lib.NETS for b in ['a_m2', 'b2_D0.05']]
    with Pool(6) as P: res = P.map(job, jobs)
    json.dump(res, open('posthoc_second.json', 'w'), indent=1)
    for r in res:
        fc = {}
        for a in r['attempts']:
            for i, f in enumerate(a['fails']):
                for k in f: fc['mem%d:%s' % (i + 1, k)] = fc.get('mem%d:%s' % (i + 1, k), 0) + 1
        print(r['h'], r['base'], 'passing', r['passing'], 'overlap-seed', r['passing_seeds_overlapping_first_seed'], 'medianEoverlap %.2f' % (r['passing_E_overlap_with_first_E_median'] or -1),
              'attempts', len(r['attempts']), 'shared', [a['shared_with_E1'] for a in r['attempts']], fc)
