"""ND analysis, written after the run (PREREG_ND §9). Frozen rules: §5 verdicts, §7 predictions.
Anything marked POSTHOC is not in the prereg. Writes runs/analysis_nd.json and prints tables for ND_RESULTS.md."""
import json, os, collections, itertools
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, 'runs')
J = lambda f: json.load(open(os.path.join(R, f)))
SC = {}
for f in ('score_p1.json', 'score_fb.json', 'score_p2.json'): SC.update(J(f)['growths'])
GR = {}
for f in ('grow_p1.json', 'grow_fb.json', 'grow_p2.json'): GR.update(J(f)['growths'])
PIPE = J('pipeline.json'); DEC = PIPE['decision']; FIN = J('final_nd.json')
REF = json.load(open(os.path.join(D, 'reference_hub.json')))
CHOSEN = [PIPE['final'][s][0] for s in ('63121', '63122', '63123')]
GATES = ['A-01', 'A-03', 'A-05', 'A-06']


def gate(sc, gid, metric=None):
    for g in sc['gates_w1'] if gid != 'B-05' else sc['B05_tester']:
        if g['id'] == gid and (metric is None or g['metric'] == metric): return g
    return None


def row(n):
    s = SC[n]; o = s['offline']
    return dict(name=n, seed=s['seed'], ip=s['ip'], pp=s['pp'], grow_min=round(s['grow_s'] / 60, 1),
                B05_tester=gate(s, 'B-05')['value'], B05_status=gate(s, 'B-05')['status'], B05_offline=o['B05_offline']['mean_nS'],
                B05_share_ge84=o['B05_offline']['share_ge84'], A09=o['A09']['mean'], A09_share_gt12=o['A09']['share_gt12'],
                pp_spp=o['A08']['pp_spp'], pp_p=o['A08']['pp_p'], pi_spp=o['A08']['pi_spp'], pi_p=o['A08']['pi_p'],
                A08_pp=gate(s, 'A-08', 'syn_per_pair.pyramidal.to.pyramidal')['status'],
                A08_pi=gate(s, 'A-08', 'syn_per_pair.pyramidal.to.interneuron')['status'],
                **{g: (gate(s, g)['status'], gate(s, g)['value']) for g in GATES},
                ball_pyr=s['ball_index']['ball_index.axon.pyramidal'],
                top6_in=s['hub_load']['top6_in_share'], central=s['hub_spatial']['central_share_r100'],
                gini_in=s['hub_load']['gini_in'], in_max=s['hub_load']['in_max'], cells_gt_240=s['hub_load']['cells_gt_240'],
                in_median=s['hub_load']['in_median'], r_median=s['hub_spatial']['r_median'], fp=s['fingerprint'])


ROWS = {n: row(n) for n in SC}
# determinism (§7 P2, P3)
fp = lambda n: SC[n]['fingerprint']
FPK = ['contacts_all', 'synapse_points', 'nodes', 'pp', 'ip']
rep_same = {k: fp('s1-ip0.1-pp1')[k] == fp('s1-ip0.1-pp1-rep')[k] for k in FPK}
ip_arms = ['s1-ip%s-pp1' % x for x in ('0.1', '0.15', '0.2', '0.3', '0.4')]
ip_same_nodes = len({fp(n)['nodes'] for n in ip_arms}) == 1
ip_same_pp = len({fp(n)['pp'] for n in ip_arms}) == 1
same_seed_all = [n for n in SC if SC[n]['seed'] == 63121]
n_distinct_nodes_s1 = len({fp(n)['nodes'] for n in same_seed_all})
# chosen arm
CH = [ROWS[n] for n in CHOSEN]
gates3 = {g: [r[g][0] for r in CH] for g in GATES}
gates3.update({'B-05': [r['B05_status'] for r in CH], 'A-08 PP': [r['A08_pp'] for r in CH], 'A-08 PI': [r['A08_pi'] for r in CH]})
hub_gone_seed = [r['top6_in'] <= 0.20 and r['central'] <= 0.60 for r in CH]
HUB_GONE = sum(hub_gone_seed) >= 2
# attractors (§5): untrimmed base with the most passes
AT = FIN['attractors']; BASES = ['grown', 'a_m1.5', 'a_m2']
npass = {b: sum(AT['%d|%s' % (k, b)]['n_pass'] for k in range(3)) for b in BASES}
best_base = max(BASES, key=lambda b: (npass[b], -BASES.index(b)))
n_attr = [AT['%d|%s' % (k, best_base)]['n_attr'] for k in range(3)]
SEVERAL = sum(x >= 2 for x in n_attr) >= 2
# capacity (§4/§5): median over draws, holds P = >= P on >= 2/3


def distinct_cap(mems, thr=0.5):  # POSTHOC: largest set of stored patterns with pairwise Jaccard < thr (greedy, stored order)
    keep = []
    for m in map(set, mems):
        if all(len(m & k) / len(m | k) < thr for k in keep): keep.append(m)
    return len(keep)


idx = collections.defaultdict(list)
for c in FIN['capacity']:
    c['dcap'] = distinct_cap(c['mems'])
    c['JE_max'] = max([len(set(a) & set(b)) / len(set(a) | set(b)) for a, b in itertools.combinations(c['mems'], 2)], default=0.0)
    idx[(c['base'], c['emax'], c['G'], c['k'])].append(c)
EMAX = [None, 240, 150, 100]; GS = [13.72, 14.7]
assert all(len(idx[(b, e, g, k)]) == (3 if e else 1) for b in BASES for e in EMAX for g in GS for k in range(3))
med = lambda v: sorted(v)[len(v) // 2]
CAP = {}
for g in GS:
    for b in BASES:
        for e in EMAX:
            L = [idx[(b, e, g, k)] for k in range(3)]
            cm = [med([x['capacity'] for x in l]) for l in L]; dm = [med([x['dcap'] for x in l]) for l in L]
            CAP['%s|%s|%s' % (g, b, e)] = dict(
                cap_med=cm, cap_max=[max(x['capacity'] for x in l) for l in L], holds={P: sum(m >= P for m in cm) >= 2 for P in (1, 2, 3)},
                dcap_med=dm, dholds={P: sum(m >= P for m in dm) >= 2 for P in (1, 2, 3)},
                JE_max=[round(max(x['JE_max'] for x in l), 3) for l in L], union_E=[med([x['union_E'] for x in l]) for l in L],
                best_single=[med([x['best_single'] for x in l]) for l in L], n_single=[med([x['n_single_pass'] for x in l]) for l in L],
                rej_checks=sum(x['reasons']['checks'] for l in L for x in l), rej_pair=sum(x['reasons']['pair_distinct'] for l in L for x in l))
H = lambda g, b, e, P, key='holds': CAP['%s|%s|%s' % (g, b, e)][key][P]
untr2_1372 = [b for b in BASES if H(13.72, b, None, 2)]
untr2_147 = [b for b in BASES if H(14.7, b, None, 2)]
any2 = [(g, b, e) for g in GS for b in BASES for e in EMAX if H(g, b, e, 2)]
if any(b in untr2_147 for b in untr2_1372): KEY = 'yes (E)'
elif any2: KEY = 'conditional (E)'
else: KEY = 'no (E)'
KEY_D = ('yes' if [b for b in BASES if H(13.72, b, None, 2, 'dholds') and H(14.7, b, None, 2, 'dholds')] else
         'conditional' if [1 for g in GS for b in BASES for e in EMAX if H(g, b, e, 2, 'dholds')] else 'no') + ' (POSTHOC, distinct patterns)'
maxcap = max(max(v['cap_max']) for v in CAP.values())
maxdcap = max(max(x['dcap'] for x in l) for l in idx.values())
# predictions (§7)
p1 = [n for n in GR if n in ip_arms + ['s1-ip0.1-pp0.3', 's1-ip0.1-pp0.1', 's1-ip0.1-pp1-rep']]
PRED = [
    ('1 phase-1 complete, no warnings, no regrowth', 0.75, len(p1) == 8 and all(GR[n]['completion']['ok'] and not GR[n]['completion']['warnings_on_our_lines'] for n in p1)),
    ('2 repeat identical in all fingerprints', 0.40, all(rep_same.values())),
    ('3 IP arms identical nodes and Pyr-Pyr', 0.40, ip_same_nodes and ip_same_pp),
    ('4a B-05 at IP 0.1 < 84 nS', 0.65, ROWS['s1-ip0.1-pp1']['B05_tester'] < 84),
    ('4b IP* is 0.2 or 0.3', 0.50, DEC['ip'] in (0.2, 0.3)),
    ('4c IP fallback needed', 0.30, any('ip' in str(x) for x in DEC['fallback'])),
    ('5 A-09 at IP* in 2-12 (3/3)', 0.80, all(2 <= r['A09'] <= 12 for r in CH)),
    ('6 PP 1.0 fails A-08 (spp > 2.5)', 0.70, ROWS['s1-ip0.1-pp1']['pp_spp'] > 2.5),
    ('7a A-01, A-05, A-06 pass 3/3', 0.65, all(x == 'PASS' for g in ('A-01', 'A-05', 'A-06') for x in gates3[g])),
    ('7b A-03 passes 3/3', 0.40, all(x == 'PASS' for x in gates3['A-03'])),
    ('7c A-08 Pyr-Int passes 3/3', 0.50, all(x == 'PASS' for x in gates3['A-08 PI'])),
    ('8a central <= 0.60 (3/3)', 0.60, all(r['central'] <= 0.60 for r in CH)),
    ('8b top-6 in-share <= 0.20 (3/3)', 0.50, all(r['top6_in'] <= 0.20 for r in CH)),
    ('8c ball_index.axon.pyramidal <= 10 (3/3)', 0.50, all(r['ball_pyr'] <= 10 for r in CH)),
    ('9 several attractors', 0.35, SEVERAL),
    ('10a key question yes', 0.25, KEY.startswith('yes')),
    ('10b max capacity >= 2 anywhere', 0.35, maxcap >= 2),
    ('11 grown untrimmed holds P=1 at 13.72', 0.50, H(13.72, 'grown', None, 1)),
    ('12 phase-1 growth wall <= 45 min', 0.60, PIPE['timing']['grow_p1_0'] <= 45 * 60),
]
brier = sum((p - o) ** 2 for _, p, o in PRED) / len(PRED)
hits = sum((p >= 0.5) == bool(o) for _, p, o in PRED if p != 0.5)
n_dir = sum(1 for _, p, _ in PRED if p != 0.5)
OUT = dict(chosen=dict(ip=DEC['ip'], pp=DEC['pp'], labels=DEC['labels'], networks=CHOSEN), decision=DEC, rows=ROWS,
           determinism=dict(rep_same=rep_same, ip_same_nodes=ip_same_nodes, ip_same_pp=ip_same_pp, n_distinct_nodes_seed63121=n_distinct_nodes_s1, n_growths_seed63121=len(same_seed_all)),
           gates_chosen=gates3, hub=dict(gone_per_seed=hub_gone_seed, HUB_GONE=HUB_GONE, ref={k: dict(top6_in=REF[k]['load']['top6_in_share'], central=REF[k]['spatial']['central_share_r100'], gini_in=REF[k]['load']['gini_in'], in_max=REF[k]['load']['in_max'], cells_gt_240=REF[k]['load']['cells_gt_240'], in_median=REF[k]['load']['in_median'], pp_p=REF[k]['load']['pp_p'], pp_spp=REF[k]['load']['pp_spp']) for k in ('Hp1', 'Hp2', 'Hp3')}),
           attractors=dict(raw=AT, npass=npass, best_base=best_base, n_attr=n_attr, SEVERAL=SEVERAL),
           capacity=CAP, key=KEY, key_posthoc_distinct=KEY_D, maxcap=maxcap, maxdcap_posthoc=maxdcap,
           predictions=[dict(name=a, p=p, outcome=bool(o)) for a, p, o in PRED], brier=brier, hits=hits, n_directional=n_dir,
           timing=PIPE['timing'], n_growths=len(GR))
json.dump(OUT, open(os.path.join(R, 'analysis_nd.json'), 'w'), indent=1, default=str)
# printout
print('chosen', OUT['chosen']); print('determinism', OUT['determinism'])
for n in sorted(ROWS, key=lambda n: (ROWS[n]['seed'], ROWS[n]['pp'], ROWS[n]['ip'], n)):
    r = ROWS[n]
    print('%-22s B05 %.1f/%.1f A09 %.2f pp %.2f(p %.2f) pi %.2f A03 %s %.0f A05 %s A06 %s top6 %.3f cen %.3f ball %.1f gini %.2f max %.0f >240 %d fp %s %s' % (
        n, r['B05_tester'], r['B05_offline'], r['A09'], r['pp_spp'], r['pp_p'], r['pi_spp'], r['A-03'][0], r['A-03'][1], r['A-05'][0], r['A-06'][0],
        r['top6_in'], r['central'], r['ball_pyr'], r['gini_in'], r['in_max'], r['cells_gt_240'], r['fp']['nodes'][:6], r['fp']['pp'][:6]))
print('gates', gates3); print('hub', OUT['hub']['gone_per_seed'], HUB_GONE)
print('attr', npass, best_base, n_attr, SEVERAL, {k: (v['n_pass'], v['n_attr'], v['best_single'], v['overlap_med']) for k, v in sorted(AT.items())})
for k, v in CAP.items(): print(k, 'cap', v['cap_med'], 'max', v['cap_max'], 'dcap', v['dcap_med'], 'JE', v['JE_max'], 'U', v['union_E'], 'best', v['best_single'], 'nsp', v['n_single'], 'rej', v['rej_checks'], v['rej_pair'])
print('KEY', KEY, '|', KEY_D, 'maxcap', maxcap, 'maxdcap', maxdcap)
for a, p, o in PRED: print('%-45s %.2f %s' % (a, p, o))
print('brier %.3f hits %d/%d' % (brier, hits, n_dir))
