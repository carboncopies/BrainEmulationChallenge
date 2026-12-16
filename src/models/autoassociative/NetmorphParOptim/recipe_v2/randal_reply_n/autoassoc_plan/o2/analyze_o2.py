"""Scores results_o2.json against PREREG_O2.md §4 (verdict rules) and §5 (predictions). Writes analysis_o2.json and prints tables."""
import json, numpy as np, collections
R = json.load(open('results_o2.json'))
NETS = ['H1', 'H2', 'H3']; BASE = ['grown', 'a_m1.5', 'a_m2', 'b2_D0.03', 'b2_D0.05']; EMAX = [None, 240, 150, 100]
CONDS = [(0.75, 19), (0.5, 19), (0.75, 16), (0.75, 23)]
idx = collections.defaultdict(list)
for r in R: idx[(r['base'], r['emax'], r['c'], r['G'], r['h'])].append(r)
assert len(R) == 600 and all(len(v) == (3 if k[1] else 1) for k, v in idx.items())
def cap(b, e, c, g, h):
    v = sorted(x['capacity'] for x in idx[(b, e, c, g, h)]); return v[len(v) // 2], v[0], v[-1]
def bestsingle(b, e, c, g, h):
    return float(np.median([x['best_single'] for x in idx[(b, e, c, g, h)]]))
out = {'arms': []}
for (c, g) in CONDS:
    for b in BASE:
        for e in EMAX:
            caps = [cap(b, e, c, g, h) for h in NETS]
            med = [x[0] for x in caps]
            holds = {P: sum(m >= P for m in med) >= 2 for P in (1, 3, 5)}
            rows = [x for h in NETS for x in idx[(b, e, c, g, h)]]
            out['arms'].append(dict(c=c, G=g, base=b, emax=e, cap_med=med, cap_min=[x[1] for x in caps], cap_max=[x[2] for x in caps], holds=holds,
                best_single=[bestsingle(b, e, c, g, h) for h in NETS], n_single_pass=[int(np.median([x['n_single_pass'] for x in idx[(b, e, c, g, h)]])) for h in NETS],
                cells_trimmed=[int(np.median([x['cells_trimmed'] for x in idx[(b, e, c, g, h)]])) for h in NETS],
                frac_E_removed=[round(float(np.median([x['frac_E_removed'] for x in idx[(b, e, c, g, h)]])), 3) for h in NETS],
                rej_checks=sum(x['reasons']['checks'] for x in rows), rej_pair=sum(x['reasons']['pair_distinct'] for x in rows),
                sizes=[[l['sizes'] for l in (x['log'][-1:] if x['log'] else [])] for x in rows]))
A = {(a['c'], a['G'], a['base'], a['emax']): a for a in out['arms']}
def V(a): return 'P5' if a['holds'][5] else ('P3' if a['holds'][3] else ('P1' if a['holds'][1] else '-'))
for (c, g) in CONDS:
    print('\n== c %.2f  G %d nS: capacity per net (median over draws) / verdict / best single engram' % (c, g))
    for b in BASE:
        print('  %-9s' % b + '  '.join('E%-4s %s %-3s bs %s' % (e or 'none', '/'.join(map(str, A[(c, g, b, e)]['cap_med'])), V(A[(c, g, b, e)]), '/'.join('%g' % x for x in A[(c, g, b, e)]['best_single'])) for e in EMAX))
# overall
m3 = [k for k, a in A.items() if k[:2] == (0.75, 19) and a['holds'][3]]
g3 = [k for k in m3 if A[(0.75, 23, k[2], k[3])]['holds'][3]]
out['overall'] = 'yes (preview)' if g3 else ('conditional' if m3 else 'no')
print('\nOVERALL P>=3:', out['overall'], m3, g3)
# predictions
P = {}
M = lambda b, e=None, c=0.75, g=19: A[(c, g, b, e)]
P['1a grown untrimmed cap 0 on 3/3'] = M('grown')['cap_med'] == [0, 0, 0]
P['1b a_m2 untrimmed cap 1 on 3/3'] = M('a_m2')['cap_med'] == [1, 1, 1]
P['1c b2_D0.05 untrimmed cap>=1 on 3/3'] = all(x >= 1 for x in M('b2_D0.05')['cap_med'])
P['2 no arm holds P3 at main'] = not m3
P['3 no arm holds P5 anywhere'] = not any(a['holds'][5] for a in out['arms'])
pairs = [(b, i) for b in BASE for i in range(3)]
same = sum(M(b, 240)['cap_med'][i] == M(b)['cap_med'][i] for b, i in pairs)
P['4 E240 unchanged in >=80%% of (base,net) [%d/15]' % same] = same >= 12
def shrink(b):
    return sum(M(b, 100)['best_single'][i] <= 0.8 * M(b)['best_single'][i] for i in range(3)) >= 2
P['5 E100 shrinks best single >=20%% for a_m2 and b2_D0.05 on >=2 nets'] = shrink('a_m2') and shrink('b2_D0.05')
P['6 some trimmed arm cap>=2 on any net at main'] = any(max(M(b, e)['cap_max']) >= 2 for b in BASE for e in EMAX[1:])
viol7 = [(b, e, i) for b in BASE for e in EMAX for i in range(3) if not (M(b, e, 0.75, 23)['cap_med'][i] <= M(b, e)['cap_med'][i] <= M(b, e, 0.75, 16)['cap_med'][i])]
P['7 G23<=G19<=G16 everywhere [%d violations]' % len(viol7)] = not viol7
viol8 = [(b, e, i) for b in BASE for e in EMAX for i in range(3) if M(b, e, 0.5)['cap_med'][i] > M(b, e)['cap_med'][i]]
P['8 c0.5<=c0.75 everywhere [%d violations]' % len(viol8)] = not viol8
out['predictions'] = P; out['viol7'] = viol7; out['viol8'] = viol8
print('\nPREDICTIONS'); [print(' ', 'HIT ' if v else 'MISS', k) for k, v in P.items()]
print('max capacity anywhere:', max(max(a['cap_max']) for a in out['arms']))
json.dump(out, open('analysis_o2.json', 'w'), indent=1, default=str)
