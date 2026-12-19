"""POST HOC, exploratory (E): scores results_o2_gneeded.json with the frozen PREREG_O2 §4 verdict rule and compares with the
frozen run's G 19 / G 16 rows (results_o2.json). Writes analysis_o2_gneeded.json and tables_o2_gneeded.md."""
import json, collections, numpy as np
NETS = ['H1', 'H2', 'H3']; BASE = ['grown', 'a_m1.5', 'a_m2', 'b2_D0.03', 'b2_D0.05']; EMAX = [None, 240, 150, 100]
NAME = {'grown': 'grown (A-08 ok)', 'a_m1.5': 'COMP-06 ×1.5', 'a_m2': 'COMP-06 ×2', 'b2_D0.03': 'fair (b) D_PP 0.03', 'b2_D0.05': 'fair (b) D_PP 0.05'}
R = json.load(open('results_o2_gneeded.json')) + [r for r in json.load(open('results_o2.json')) if r['c'] == 0.75 and r['G'] in (19, 16)]
idx = collections.defaultdict(list)
for r in R: idx[(r['base'], r['emax'], r['G'], r['h'])].append(r)
GS = [13.72, 14.7, 16, 19]
assert all(len(idx[(b, e, g, h)]) == (3 if e else 1) for b in BASE for e in EMAX for g in GS for h in NETS)
def med(b, e, g, h, k='capacity'):
    v = sorted(x[k] for x in idx[(b, e, g, h)]); return v[len(v) // 2]
A = {}
for g in GS:
    for b in BASE:
        for e in EMAX:
            cm = [med(b, e, g, h) for h in NETS]; cx = [max(x['capacity'] for x in idx[(b, e, g, h)]) for h in NETS]
            A[(g, b, e)] = dict(cap_med=cm, cap_max=cx, holds={P: sum(m >= P for m in cm) >= 2 for P in (1, 2, 3, 5)},
                                best_single=[float(np.median([x['best_single'] for x in idx[(b, e, g, h)]])) for h in NETS],
                                n_single=[int(np.median([x['n_single_pass'] for x in idx[(b, e, g, h)]])) for h in NETS],
                                rej_checks=sum(x['reasons']['checks'] for h in NETS for x in idx[(b, e, g, h)]),
                                rej_pair=sum(x['reasons']['pair_distinct'] for h in NETS for x in idx[(b, e, g, h)]))
def V(a): return next(('P=%d' % P for P in (5, 3, 2, 1) if a['holds'][P]), 'none') + ' (%s)' % '/'.join(map(str, a['cap_med']))
L = ['| arm | E_max | G 13.72 (R2, M) | G 14.7 (R2 bound) | G 16 (frozen run) | G 19 (frozen main) | best single engram 13.72 / 19 |', '|---|---|---|---|---|---|---|']
for b in BASE:
    for e in EMAX:
        L.append('| %s | %s | %s | %s | %s | %s | %s / %s |' % (NAME[b], e or 'none', *(V(A[(g, b, e)]) for g in GS),
                 '/'.join('%g' % x for x in A[(13.72, b, e)]['best_single']), '/'.join('%g' % x for x in A[(19, b, e)]['best_single'])))
open('tables_o2_gneeded.md', 'w').write('\n'.join(L) + '\n')
S = {}
for g in GS:
    S[g] = dict(n_hold_P1=sum(A[(g, b, e)]['holds'][1] for b in BASE for e in EMAX), any_P2=[(b, e) for b in BASE for e in EMAX if A[(g, b, e)]['holds'][2]],
                max_cap=max(max(A[(g, b, e)]['cap_max']) for b in BASE for e in EMAX),
                trimmed_cap2_any_net=[(b, e) for b in BASE for e in EMAX[1:] if max(A[(g, b, e)]['cap_max']) >= 2],
                trim_helps=[(b, e) for b in BASE for e in EMAX[1:] if sum(A[(g, b, e)]['cap_med']) > sum(A[(g, b, None)]['cap_med'])],
                rej_checks=sum(A[(g, b, e)]['rej_checks'] for b in BASE for e in EMAX), rej_pair=sum(A[(g, b, e)]['rej_pair'] for b in BASE for e in EMAX))
order = [(b, e, i) for b in BASE for e in EMAX for i in range(3) if not (A[(19, b, e)]['cap_med'][i] <= A[(16, b, e)]['cap_med'][i] <= A[(14.7, b, e)]['cap_med'][i] <= A[(13.72, b, e)]['cap_med'][i])]
S['monotone_violations'] = order
for g in GS: print(g, S[g])
print('violations', order)
print(open('tables_o2_gneeded.md').read())
json.dump(dict(summary={str(k): v for k, v in S.items()}, arms={'%s|%s|%s' % k: v for k, v in A.items()}), open('analysis_o2_gneeded.json', 'w'), indent=1, default=str)
