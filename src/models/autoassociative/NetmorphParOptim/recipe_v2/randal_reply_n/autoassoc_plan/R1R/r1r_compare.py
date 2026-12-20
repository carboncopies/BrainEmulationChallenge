"""R1R comparison (PREREG_R1R.md sections 4-5): identity checks (arm A vs R1, arm B vs arm A) and the table old R1 / rescore / A / B with verdict flips.
Usage: r1r_compare.py gateA            -> exit 0 if arm A matches R1 on 3/3 seeds (decision rule for arm B), writes compare_A.json
       r1r_compare.py final            -> compare.json + compare_table.md (B columns only if arm B ran)"""
import sys, os, json, glob, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import r1r_io as X
AP = os.path.dirname(H); NAMES = ['Hp1', 'Hp2', 'Hp3']
R1RUN = os.path.join(AP, 'R1/runs/r1_20261215-161104_fixed.json'); OLD = os.path.join(AP, 'R1/runs/score_20261215-161104.json')
def latest(p):
    g = sorted(glob.glob(p)); return g[-1] if g else None
def seeds_by_name(runp): return {v['name']: v for v in json.load(open(runp))['seeds'].values()} if runp else {}
def nm_files(d):
    """{suffix: sha256} of the Netmorph output files (name prefix is the start time; metadata.json excluded)."""
    out = {}
    for p in sorted(glob.glob(os.path.join(d, '*'))):
        b = os.path.basename(p)
        if b == 'metadata.json' or os.path.isdir(p): continue
        out[b.split('_', 1)[1] if '_' in b else b] = X.sha_file(p)
    return out
def identity(ref_run, new_run, model_key='model_grown'):
    A, B = seeds_by_name(ref_run), seeds_by_name(new_run); out = {}
    for nm in NAMES:
        a, b = A.get(nm), B.get(nm)
        if not (a and b and a.get(model_key) and b.get(model_key)): out[nm] = dict(error='missing model'); continue
        Ta, fa = X.pair_table(a[model_key]); Tb, fb = X.pair_table(b[model_key])
        fa_nm, fb_nm = nm_files(a['netmorph_dir']), nm_files(b['netmorph_dir'])
        diff_keys = sorted(set(Ta) ^ set(Tb)); diff_vals = [k for k in set(Ta) & set(Tb) if Ta[k] != Tb[k]]
        out[nm] = dict(pair_table_equal=(Ta == Tb), n_pairs=[len(Ta), len(Tb)], keys_only_in_one=len(diff_keys), value_diffs=len(diff_vals),
                       examples=[[list(k), Ta.get(k), Tb.get(k)] for k in (diff_keys + diff_vals)[:5]],
                       receptor_digest_equal=X.receptor_digest(a[model_key]) == X.receptor_digest(b[model_key]),
                       netmorph_files_equal={k: (fa_nm.get(k) == fb_nm.get(k)) for k in sorted(set(fa_nm) | set(fb_nm))},
                       file_facts=[fa, fb])
    return out

GROWS = dict(A=latest(os.path.join(H, 'A/runs/r1r_A_*.json')), B=latest(os.path.join(H, 'B/runs/r1r_B_*.json')))
if sys.argv[1] == 'gateA':
    I = identity(R1RUN, GROWS['A']); ok = all(v.get('pair_table_equal') and v.get('netmorph_files_equal', {}).get('net.txt.synapses') for v in I.values())
    json.dump(dict(rule='arm A matches R1 = grown-model pair table identical and Netmorph synapses file identical, 3/3 seeds', ok=ok, identity=I), open(os.path.join(H, 'compare_A.json'), 'w'), indent=1, default=str)
    print('arm A matches R1:', ok); [print(nm, {k: v.get(k) for k in ('pair_table_equal', 'receptor_digest_equal', 'n_pairs', 'value_diffs', 'error')}) for nm, v in I.items()]
    sys.exit(0 if ok else 5)

# final table
SC = dict(old=OLD, rescore=os.path.join(H, 'rescore/score_rescore.json'), A=os.path.join(H, 'A/score_A.json'), B=os.path.join(H, 'B/score_B.json'))
SC = {k: json.load(open(v)) for k, v in SC.items() if os.path.exists(v)}
ROWS = [('A-01', 'proportion.interneuron'), ('A-03', 'length.axon.interneuron'), ('A-05', 'length.dendrite.pyramidal'), ('A-06', 'length.dendrite.interneuron'),
        ('A-08', 'syn_per_pair.pyramidal.to.pyramidal'), ('A-08', 'syn_per_pair.pyramidal.to.interneuron'), ('A-09', 'syn_per_pair.interneuron.to.pyramidal')]
def g(T, src, gid, met):
    key = {'netmorph': 'gates_netmorph', 'w1': 'gates_w1_typed' if 'gates_w1_typed' in T else 'gates_w1', 'w1_default': 'gates_w1_default'}[src]
    for x in T.get(key) or []:
        if x['id'] == gid and (met is None or x.get('metric') == met): return x
    return None
C = dict(identity_A_vs_R1=identity(R1RUN, GROWS['A']) if GROWS['A'] else None, identity_B_vs_A=identity(GROWS['A'], GROWS['B']) if GROWS['B'] else None, cols=list(SC), table={}, flips=[], value_changes=[])
cols = list(SC); md = ['| seed | measure | source | ' + ' | '.join(cols) + ' |', '|' + '---|' * (3 + len(cols))]
for nm in NAMES:
    for src in ('netmorph', 'w1', 'w1_default'):
        for gid, met in ROWS + [('B-05', 'g_in.pyramidal.from.interneuron')]:
            cells = {}
            for c in cols:
                T = SC[c]['seeds'].get(nm, {}); x = g(T, src, gid, met) if (src != 'w1_default' or c != 'old') else None
                cells[c] = None if x is None else dict(status=x['status'], value=x['value'], p10=(x.get('reported') or {}).get('p10'))
            if all(v is None for v in cells.values()): continue
            C['table']['%s|%s|%s|%s' % (nm, gid, met, src)] = cells
            st = [cells[c]['status'] if cells[c] else None for c in cols]
            for i in range(1, len(cols)):
                if cells[cols[i - 1]] and cells[cols[i]]:
                    if st[i - 1] != st[i]: C['flips'].append(dict(seed=nm, gate=gid, metric=met, source=src, frm=cols[i - 1], to=cols[i], status=[st[i - 1], st[i]]))
                    va, vb = cells[cols[i - 1]]['value'], cells[cols[i]]['value']
                    if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and abs(va - vb) > 1e-6 * max(1, abs(va)):
                        C['value_changes'].append(dict(seed=nm, gate=gid, metric=met, source=src, frm=cols[i - 1], to=cols[i], values=[va, vb], rel=(vb - va) / va if va else None))
            if src == 'w1_default': continue
            fmt = lambda v: '–' if v is None else ('%s %s%s' % (v['status'], ('%.4g' % v['value']) if isinstance(v['value'], (int, float)) else v['value'], (' (p10 %.1f)' % v['p10']) if gid == 'B-05' and v['p10'] is not None else ''))
            md.append('| %s | %s %s | %s | %s |' % (nm, gid, met.split('.', 1)[-1] if met else '', src, ' | '.join(fmt(cells[c]) for c in cols)))
    dl = {c: SC[c]['seeds'].get(nm, {}).get('delays') for c in cols}
    md.append('| %s | delays min–max (ms), all pathways | w1 | %s |' % (nm, ' | '.join('–' if not d else '%.3f–%.3f' % (min(v['min'] for v in d.values()), max(v['max'] for v in d.values())) for d in dl.values())))
C['cell_types'] = {c: {nm: SC[c]['seeds'].get(nm, {}).get('cell_types') for nm in NAMES} for c in cols if c != 'old'}
json.dump(C, open(os.path.join(H, 'compare.json'), 'w'), indent=1, default=str); open(os.path.join(H, 'compare_table.md'), 'w').write('\n'.join(md) + '\n')
print('\n'.join(md)); print('flips', len(C['flips']), C['flips'][:10]); print('value changes', len(C['value_changes']))
