"""R1A4 comparisons (PREREG_R1A4.md s4-s5). Usage:
  r1a4_compare.py det <roundX> <roundY>   -> det_<X>_<Y>.json; exit 0 if all 3 seeds identical (Netmorph files masked + grown pair table + receptor digest + cylinders), else 6
  r1a4_compare.py final                   -> compare_r1a4.json, compare_r1a4_table.md (a3 = R1RB arm B vs a4 rounds), flips and value changes
Netmorph labels are memory addresses: masked with \\b1\\d{14}\\b before comparing text files (R1R-1/R1R-2 used 1[34]\\d{13})."""
import sys, os, json, glob, re, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); AP = os.path.dirname(H); sys.path.insert(0, H); sys.path.insert(1, os.path.join(AP, 'R1R'))
import r1r_io as X
from r1r_io import io_nes
R1RB_RUN = os.path.join(AP, 'R1R/B/runs/r1r_B_20261220-101830.json'); R1RB_SCORE = os.path.join(AP, 'R1R/B/score_B.json')
EXT = ['rootnodes', 'bifurcationnodes', 'continuationnodes', 'growthcones', 'obliquenodes', 'tuftnodes', 'neurons', 'synapses']
PAT = re.compile(rb'\b1\d{14}\b')
CYL = np.dtype([('pre', 'u1', (28,)), ('R0', '<f4'), ('P0', '<f4', (3,)), ('R1', '<f4'), ('P1', '<f4', (3,)), ('pad', 'u1', (4,))])

def run_of(rnd):
    if rnd == 'a3': return json.load(open(R1RB_RUN))
    f = sorted(glob.glob(os.path.join(H, rnd, 'runs', 'r1a4_%s_*.json' % rnd))); assert f, 'no run for ' + rnd; return json.load(open(f[-1]))
def nm_lines(d, ext):
    f = glob.glob(os.path.join(d, '*_net.txt.' + ext))
    return [PAT.sub(b'L', l) for l in open(f[0], 'rb').read().splitlines()] if f else None
def cyl(path):
    fs = io_nes.file_start(path); h = fs['h']; off = fs['info_offset'] + 72 + 16 * h['SG'] + 40 * h['Sph']
    c = np.memmap(path, dtype=CYL, mode='r', offset=off, shape=(h['Cyl'],)); return np.asarray(c['R0'], float), np.asarray(c['R1'], float), np.asarray(c['P0'], float), np.asarray(c['P1'], float), h
def textcmp(da, db):
    out = {}
    for e in EXT:
        a, b = nm_lines(da, e), nm_lines(db, e)
        if a is None or b is None: out[e] = dict(missing=[a is None, b is None]); continue
        first = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        out[e] = dict(identical=a == b, n=[len(a), len(b)], same_lines=sum(x == y for x, y in zip(a, b)), first_diff=first)
    return out
def pairs(T): return {k: v for k, v in T.items()}
def seedcmp(Sa, Sb, model_key='model_grown'):
    ga, gb = Sa[model_key], Sb[model_key]; Ta, fa = X.pair_table(ga); Tb, fb = X.pair_table(gb)
    ka, kb = set(Ta), set(Tb)
    pt = dict(identical=Ta == Tb, pairs=[len({k[:2] for k in ka}), len({k[:2] for k in kb})], keys=[len(ka), len(kb)], only_one=len(ka ^ kb),
              same_key_diff=sum(Ta[k] != Tb[k] for k in ka & kb), receptors=[fa['counts']['Rec'], fb['counts']['Rec']],
              same_key_count_diff=sum(Ta[k][0] != Tb[k][0] for k in ka & kb), same_key_G_diff=sum(Ta[k][1] != Tb[k][1] for k in ka & kb))
    R0a, R1a, P0a, P1a, ha = cyl(ga); R0b, R1b, P0b, P1b, hb = cyl(gb)
    same_geo = len(P0a) == len(P0b) and np.array_equal(P0a, P0b) and np.array_equal(P1a, P1b)
    rad = dict(n_cyl=[len(R1a), len(R1b)], median_R1=[float(np.median(R1a)), float(np.median(R1b))], p99_R1=[float(np.percentile(R1a, 99)), float(np.percentile(R1b, 99))],
               max_R1=[float(R1a.max()), float(R1b.max())], same_cylinder_positions=bool(same_geo), median_ratio_b_over_a=float(np.median(R1b) / np.median(R1a)))
    if same_geo:
        m = R1a > 0; q = R1b[m] / R1a[m]; q0 = R0b[R0a > 0] / R0a[R0a > 0]
        rad.update(per_cyl_ratio_R1=dict(min=float(q.min()), median=float(np.median(q)), max=float(q.max())), per_cyl_ratio_R0=dict(min=float(q0.min()), median=float(np.median(q0)), max=float(q0.max())),
                   zero_radius=[int((R1a == 0).sum()), int((R1b == 0).sum())], radii_identical=bool(np.array_equal(R1a, R1b) and np.array_equal(R0a, R0b)))
    return dict(netmorph=textcmp(Sa['netmorph_dir'], Sb['netmorph_dir']), pair_table=pt, digest_identical=X.receptor_digest(ga) == X.receptor_digest(gb),
                counts=[fa['counts'], fb['counts']], versions=[fa['version'], fb['version']], radius=rad, grow_s=[Sa.get('grow_s'), Sb.get('grow_s')])
def identical(c):
    return all(v.get('identical') for v in c['netmorph'].values() if 'identical' in v) and c['pair_table']['identical'] and c['digest_identical'] and c['radius'].get('radii_identical', False) and c['radius']['same_cylinder_positions']

if sys.argv[1] == 'det':
    x, y = sys.argv[2], sys.argv[3]; A, B = run_of(x), run_of(y); out = dict(a=x, b=y, seeds={})
    for s in sorted(A['seeds']):
        Sa, Sb = A['seeds'][s], B['seeds'][s]
        if not (Sa.get('model_grown') and Sb.get('model_grown')): out['seeds'][Sa['name']] = dict(error='missing grown model'); continue
        c = seedcmp(Sa, Sb); c['identical'] = identical(c); out['seeds'][Sa['name']] = c
    out['all_identical'] = all(v.get('identical') for v in out['seeds'].values()) and len(out['seeds']) == 3
    json.dump(out, open(os.path.join(H, 'det_%s_%s.json' % (x, y)), 'w'), indent=1, default=str)
    for k, v in out['seeds'].items(): print(k, 'identical', v.get('identical'), 'pairs', v.get('pair_table', {}).get('pairs'), 'only_one', v.get('pair_table', {}).get('only_one'), 'roots', v.get('netmorph', {}).get('rootnodes'))
    print('all_identical', out['all_identical']); sys.exit(0 if out['all_identical'] else 6)

# final: a3 (R1RB arm B) vs a4 r1 (and r2): structure, radius, volume-fraction grids, tester values and verdicts
def flat(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from flat(v, p + '.' + str(k) if p else str(k))
    elif isinstance(o, (int, float)) and not isinstance(o, bool): yield p, float(o)
def score(label):
    p = R1RB_SCORE if label == 'a3' else os.path.join(H, 'score_%s.json' % label); return json.load(open(p)) if os.path.exists(p) else None
def tdir(label, nm, kind):
    if label == 'a3': return os.path.join(AP, 'R1R/B/tester/B_%s_%s' % (nm, kind))
    return os.path.join(H, 'tester', '%s_%s_%s' % (label, nm, kind))
def results(label, nm, kind):
    f = os.path.join(tdir(label, nm, kind), 'results.json'); return json.load(open(f))['models'][0] if os.path.exists(f) else None
def volfrac(label, nm):
    g = glob.glob(os.path.join(tdir(label, nm, 'w1_typed'), 'grids', '*', '*_volfrac.*.npy')); return {os.path.basename(f)[:-4]: float(np.load(f).sum()) for f in g}
cols = ['a3'] + [r for r in ('r1', 'r2') if score(r)]
A3 = run_of('a3'); RUNS = {c: run_of(c) for c in cols}
out = dict(cols=cols, seeds={}, flips=[], value_changes=[], profile_status_changes=[])
for s in sorted(A3['seeds']):
    nm = A3['seeds'][s]['name']; Z = out['seeds'][nm] = {}
    for c in cols[1:]:
        Sb = RUNS[c]['seeds'][s]
        if not Sb.get('model_grown'): Z['vs_a3_' + c] = dict(error='no grown model'); continue
        Z['vs_a3_' + c] = seedcmp(A3['seeds'][s], Sb); Z['vs_a3_' + c]['identical_except_radius'] = (all(v.get('identical') for v in Z['vs_a3_' + c]['netmorph'].values() if 'identical' in v) and Z['vs_a3_' + c]['pair_table']['identical'] and Z['vs_a3_' + c]['radius']['same_cylinder_positions'])
        va, vb = volfrac('a3', nm), volfrac(c, nm); Z['volfrac_' + c] = {k: dict(a3=va[k], a4=vb.get(k), ratio=(vb[k] / va[k] if va[k] and k in vb else None)) for k in va}
        Z['metadata_' + c] = dict(ok=Sb.get('metadata_ok'), readback=Sb.get('metadata_readback'))
    # tester: step1 gates (w1 typed, netmorph, w1 default) and every numeric metric / comparison status
    for kind in ('netmorph', 'w1_typed', 'w1_default'):
        base = results('a3', nm, kind)
        for c in cols[1:]:
            new = results(c, nm, kind)
            if base is None or new is None: continue
            gb = {g['id'] + '|' + str(g.get('metric')): g for g in base['step1']}; gn = {g['id'] + '|' + str(g.get('metric')): g for g in new['step1']}
            for k in gb:
                a, b = gb[k], gn.get(k, {})
                if a.get('status') != b.get('status'): out['flips'].append(dict(seed=nm, kind=kind, col=c, gate=k, status=[a.get('status'), b.get('status')]))
                for f in ('value',):
                    va, vb = a.get(f), b.get(f)
                    if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and va != vb: out['value_changes'].append(dict(seed=nm, kind=kind, col=c, gate=k, values=[va, vb], rel=(vb - va) / va if va else None))
                ra, rb = dict(flat(a.get('reported') or {})), dict(flat(b.get('reported') or {}))
                for q in ra:
                    if q in rb and ra[q] != rb[q]: out['value_changes'].append(dict(seed=nm, kind=kind, col=c, gate=k + '|reported.' + q, values=[ra[q], rb[q]], rel=(rb[q] - ra[q]) / ra[q] if ra[q] else None))
            ma, mb = dict(flat(base['metrics'])), dict(flat(new['metrics']))
            ch = {q: [ma[q], mb.get(q)] for q in ma if mb.get(q) != ma[q]}
            Z.setdefault('metric_changes', {})['%s|%s' % (kind, c)] = dict(n_metrics=len(ma), n_changed=len(ch), changed=ch)
            for i, (x, y) in enumerate(zip(base['comparisons'], new['comparisons'])):
                if x.get('status') != y.get('status'): out['profile_status_changes'].append(dict(seed=nm, kind=kind, col=c, metric=x['metric'], status=[x.get('status'), y.get('status')]))
    sa = score('a3')['seeds'][nm]; Z['delays'] = {c: (score(c)['seeds'][nm].get('delays') if c != 'a3' else sa.get('delays')) for c in cols}
    Z['cell_types'] = {c: {k: (score(c)['seeds'][nm].get('cell_types') or {}).get(k) for k in ('agree', 'n', 'source_default')} for c in cols}
json.dump(out, open(os.path.join(H, 'compare_r1a4.json'), 'w'), indent=1, default=str)
L = ['| seed | measure | ' + ' | '.join(cols) + ' |', '|' + '---|' * (2 + len(cols))]
for s in sorted(A3['seeds']):
    nm = A3['seeds'][s]['name']; rows = {}
    for c in cols:
        m = results(c, nm, 'w1_typed')
        if m is None: continue
        for g in m['step1']:
            if g.get('status') in ('PASS', 'FAIL', 'REPORT') and isinstance(g.get('value'), (int, float)):
                v = '%s %.4g' % (g['status'], g['value']) + (' (p10 %.3g)' % g['reported']['p10'] if g['id'] == 'B-05' and (g.get('reported') or {}).get('p10') is not None else '')
                rows.setdefault('%s %s' % (g['id'], g.get('metric')), {})[c] = v
    for k, v in rows.items(): L.append('| %s | %s | %s |' % (nm, k, ' | '.join(v.get(c, '-') for c in cols)))
    for c in cols[1:]:
        z = out['seeds'][nm].get('vs_a3_' + c, {})
        if 'radius' in z: L.append('| %s | cylinders; median radius (µm); same network as a3 | %s |' % (nm, ' | '.join(['%d; %.3f' % (z['radius']['n_cyl'][0], z['radius']['median_R1'][0])] + ['-'] * (cols.index(c) - 1) + ['%d; %.3f; %s' % (z['radius']['n_cyl'][1], z['radius']['median_R1'][1], z.get('identical_except_radius'))] + ['-'] * (len(cols) - 1 - cols.index(c)))))
L.append(''); L.append('flips %d; value changes %d; profile status changes %d' % (len(out['flips']), len(out['value_changes']), len(out['profile_status_changes'])))
open(os.path.join(H, 'compare_r1a4_table.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
