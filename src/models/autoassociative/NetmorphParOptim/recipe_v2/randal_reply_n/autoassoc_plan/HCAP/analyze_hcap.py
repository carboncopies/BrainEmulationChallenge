"""HCAP analysis, written after the run (PREREG_HCAP §9), limited to §5 verdicts and §7 predictions. POSTHOC items are marked.
Reads results_hcap.json; writes analysis_hcap.json and prints tables."""
import json, os, collections
D = os.path.dirname(os.path.abspath(__file__))
RAW = json.load(open(os.path.join(D, 'results_hcap.json'))); R = RAW['results']
assert len(R) == 732
med = lambda v: sorted(v)[len(v) // 2]
GS = [13.72, 14.7]
idx = collections.defaultdict(list)
for r in R: idx[(r['fam'], r['base'], r['arm'], str(r['val']), r['G'], r['k'])].append(r)
# regression (§5)
REG = {}
for fam in ('reg_o2', 'reg_nd'):
    for rule in ('D', 'D2'):
        rs = [r for r in R if r['fam'] == fam]
        over = [(r['base'], r['val'], r['draw'], r['G'], r['k'], r[rule]['capacity'], r[rule]['JE_max'], r[rule]['union_E']) for r in rs if r[rule]['capacity'] > 1]
        REG['%s|%s' % (fam, rule)] = dict(n=len(rs), max=max(r[rule]['capacity'] for r in rs), n_over1=len(over), over=over,
                                         n_cap1=sum(r[rule]['capacity'] == 1 for r in rs), n_cap0=sum(r[rule]['capacity'] == 0 for r in rs))
REG_PASS_D = all(REG['%s|D' % f]['max'] <= 1 for f in ('reg_o2', 'reg_nd'))
REG_PASS_D2 = all(REG['%s|D2' % f]['max'] <= 1 for f in ('reg_o2', 'reg_nd'))
# hcap arms
ARMS = [('none', 'None')] + [('load', str(v)) for v in (100, 60, 40, 30)] + [('indeg', str(v)) for v in (32, 24, 16, 12, 8)] + \
       [('outdeg', str(v)) for v in (24, 12)] + [('spp', str(v)) for v in (2, 1)] + [('spp2_indeg', '16'), ('spp2_load', '60')]
A = {}
for g in GS:
    for arm, v in ARMS:
        L = [idx[('hcap', 'grown', arm, v, g, k)] for k in range(3)]
        assert all(len(l) == (1 if arm in ('none', 'spp') else 3) for l in L), (arm, v, g)
        e = dict()
        for rule in ('D', 'D2'):
            cm = [med([x[rule]['capacity'] for x in l]) for l in L]
            e[rule] = dict(cap_med=cm, cap_max=[max(x[rule]['capacity'] for x in l) for l in L], cap_all=[[x[rule]['capacity'] for x in sorted(l, key=lambda y: y['draw'])] for l in L],
                           holds={P: sum(m >= P for m in cm) >= 2 for P in (1, 2, 3)}, n_seeds_med2=sum(m >= 2 for m in cm),
                           JE_max=[round(max(x[rule]['JE_max'] for x in l), 3) for l in L], union=[med([x[rule]['union_E'] for x in l]) for l in L],
                           reasons={kk: sum(x[rule]['reasons'][kk] for l in L for x in l) for kk in L[0][0][rule]['reasons']})
        for kk in ('n_single_pass', 'best_single', 'n_single_attr', 'frac_E_removed', 'p', 'spp', 'in_median', 'in_max', 'indeg_median'):
            e[kk] = [round(med([x[kk] for x in l]), 3) for l in L]
        A['%s|%s|%s' % (g, arm, v)] = e
capped = [(a, v) for a, v in ARMS if a != 'none']
H2 = lambda rule, g: [(a, v) for a, v in capped if A['%s|%s|%s' % (g, a, v)][rule]['holds'][2]]
D_1372, D_147, D2_1372, D2_147 = H2('D', 13.72), H2('D', 14.7), H2('D2', 13.72), H2('D2', 14.7)
both_D = [x for x in D_1372 if x in D_147]
KEY = 'yes (E)' if both_D else ('conditional (E)' if (D_1372 or D_147 or D2_1372 or D2_147) else 'no (E)')
H3 = [(rule, a, v) for rule in ('D', 'D2') for a, v in capped if A['13.72|%s|%s' % (a, v)][rule]['holds'][3]]
PRED = [
    ('1 regression D: all 480 <= 1', 0.85, REG_PASS_D),
    ('2 regression D2: all 480 <= 1', 0.65, REG_PASS_D2),
    ('3 D: some cap holds P=2 at 13.72', 0.40, bool(D_1372)),
    ('4 key yes (D, both G)', 0.30, bool(both_D)),
    ('5 D2: some cap holds P=2 at 13.72', 0.50, bool(D2_1372)),
    ('6 some cap holds P=3 (D or D2) at 13.72', 0.15, bool(H3)),
    ('7 spp 2 holds P=2 (D or D2) at 13.72', 0.15, A['13.72|spp|2']['D']['holds'][2] or A['13.72|spp|2']['D2']['holds'][2]),
    ('8 indeg 16 holds P=2 under D at 13.72', 0.40, A['13.72|indeg|16']['D']['holds'][2]),
    ('9 load 30 holds P=1 under D at 13.72', 0.55, A['13.72|load|30']['D']['holds'][1]),
    ('10 none: D capacity 1 on >=2/3 seeds at both G', 0.85, all(sum(c == 1 for c in A['%s|none|None' % g]['D']['cap_med']) >= 2 for g in GS)),
    ('11 run wall <= 75 min', 0.55, RAW['secs'] <= 75 * 60),
]
brier = sum((p - o) ** 2 for _, p, o in PRED) / len(PRED)
hits = sum((p >= 0.5) == bool(o) for _, p, o in PRED);
OUT = dict(regression=REG, REG_PASS_D=REG_PASS_D, REG_PASS_D2=REG_PASS_D2, arms=A, holdsP2=dict(D_1372=D_1372, D_147=D_147, D2_1372=D2_1372, D2_147=D2_147),
           key=KEY, holdsP3=H3, predictions=[dict(name=a, p=p, outcome=bool(o)) for a, p, o in PRED], brier=brier, hits=hits, secs=RAW['secs'])
json.dump(OUT, open(os.path.join(D, 'analysis_hcap.json'), 'w'), indent=1, default=str)
for k, v in REG.items(): print('REG', k, {kk: vv for kk, vv in v.items() if kk != 'over'}, v['over'][:6])
for g in GS:
    for arm, v in ARMS:
        e = A['%s|%s|%s' % (g, arm, v)]
        print('%-5s %-11s %-4s D %s (all %s) %s | D2 %s (all %s) %s | attr %s nsp %s best %s rmE %s spp %s p %s inmed %s indeg %s JE %s/%s' % (
            g, arm, v, e['D']['cap_med'], e['D']['cap_all'], 'P2' if e['D']['holds'][2] else '', e['D2']['cap_med'], e['D2']['cap_all'], 'P2' if e['D2']['holds'][2] else '',
            e['n_single_attr'], e['n_single_pass'], e['best_single'], e['frac_E_removed'], e['spp'], e['p'], e['in_median'], e['indeg_median'], e['D']['JE_max'], e['D2']['JE_max']))
print('holds P2', OUT['holdsP2']); print('KEY', KEY, 'P3', H3)
for a, p, o in PRED: print('%-48s %.2f %s' % (a, p, o))
print('brier %.3f hits %d/11 secs %.0f' % (brier, hits, RAW['secs']))
