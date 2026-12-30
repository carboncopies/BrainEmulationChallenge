import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hcaplib as H
el = H.elib
G = np.load('G_ND1.npy')
for arm, val in [('indeg', 12), ('load', 40)]:
    T, _ = H.transform(G, arm, val, 0, 0); C = []
    for typ, K0, E0 in H.o2lib.candidates(T, 'H1'):
        E, _ = el.recruit(T, E0, 0.75, 13.72, 0.1, seed=K0); ev = el.evaluate(T, [E], 0, 0.75, 13.72, 0.1, R=400)
        C.append((all(el.checks(ev).values()), ev['size'], ev['jaccard'], typ, K0, E0, E))
    C.sort(key=lambda x: (-x[0], -x[1], -x[2])); first = C[0]
    groups = {}
    for x in C:
        if not x[0]: continue
        g = next((i for i, (rep, _) in enumerate(groups.values()) if H.jac(x[6], rep) >= 0.5), None)
        if g is None: groups[len(groups)] = (x[6], []); g = len(groups) - 1
        groups[g][1].append(x)
    for g, (rep, xs) in groups.items():
        print(arm, val, 'attr', g, 'size', len(rep), 'n', len(xs), 'seeds disjoint from first E0:', sum(not (set(x[5]) & set(first[5])) for x in xs),
              'J with first', round(H.jac(rep, first[6]), 2), 'first idx in sorted', C.index(xs[0]))
