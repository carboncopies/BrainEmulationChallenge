"""R1R scoring (PREREG_R1R.md section 3): the NEW realism tester (BEC main, REALISM_TESTER_DIR) on one R1-format run.
Per seed, three tester runs: Netmorph folder (as R1), w1 model with --cell-types <Netmorph folder> (as R1), w1 model with default
cell types (what the tester picks by itself: NES metadata, else the file). Plus: the tester's default cell types rebuilt with its own
code and compared cell by cell with ours (Netmorph type column), delays per pathway, file facts.
Usage: r1r_score.py <label> <run.json> -> <outdir>/score_<label>.json, tester outputs in <outdir>/tester/<label>_<Hpn>_*/"""
import sys, os, json, subprocess, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
TD = os.environ['REALISM_TESTER_DIR']; sys.path.insert(0, TD)
import r1r_io as X
from rt import io_nes, nes_metadata as NM
from realism_tester import cell_types_from
RN = H.split('/randal_reply_n/')[0] + '/randal_reply_n'
PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
STEP1 = os.path.join(RN, 'randal_dec6/STEP1_ASSUMPTIONS_v4.json')
label, runp = sys.argv[1], sys.argv[2]; outdir = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.dirname(os.path.abspath(runp)))
run = json.load(open(runp)); OUT = os.path.join(outdir, 'score_%s.json' % label)
S = dict(label=label, run=os.path.abspath(runp), tester_dir=TD, tester_sha=subprocess.run(['git', '-C', TD, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(), step1=STEP1, seeds={})

def tester(model, out, extra):
    os.makedirs(out, exist_ok=True)
    cmd = [PY, '-I', os.path.join(TD, 'realism_tester.py'), '--model', model, '--profile', 'ca3_verified', '--step1', STEP1, '--out', out] + extra
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, REALISM_TESTER_DIR=TD))
    open(os.path.join(out, 'tester.log'), 'w').write(r.stdout + r.stderr)
    res = json.load(open(os.path.join(out, 'results.json'))) if r.returncode == 0 and os.path.exists(os.path.join(out, 'results.json')) else None
    return dict(cmd=' '.join(cmd), rc=r.returncode), res
def gates(res):
    m = res['models'][0]
    return [dict(id=s['id'], status=s['status'], value=s.get('value'), band=s.get('band'), metric=s.get('metric'), reported=s.get('reported')) for s in m['step1']]
def delays(path, types):
    r, off, pre, post, n, fs = X.recs(path); t = np.array(types); out = {}
    for nt, nn in ((0, 'AMPA'), (1, 'GABA'), (2, 'NMDA')):
        for a in ('pyramidal', 'interneuron'):
            for b in ('pyramidal', 'interneuron'):
                m = (r['NT'] == nt) & (t[pre] == a) & (t[post] == b)
                if m.any(): d = r['Delay'][m].astype(float); out['%s->%s %s' % (a, b, nn)] = dict(n=int(m.sum()), min=float(d.min()), median=float(np.median(d)), max=float(d.max()))
    return out

for seed, Xs in sorted(run['seeds'].items()):
    nm = Xs['name']; T = S['seeds'][nm] = dict(seed=int(seed), netmorph_dir=Xs.get('netmorph_dir'), model_w1=Xs.get('model_w1'), model_grown=Xs.get('model_grown'))
    if not (Xs.get('completion', {}).get('ok') and Xs.get('w1_readback', {}).get('ok')):
        T['error'] = 'growth or w1 step not complete: %s' % {k: Xs.get(k) for k in ('status', 'error', 'completion')}; continue
    nd, w1 = Xs['netmorph_dir'], Xs['model_w1']; base = os.path.join(outdir, 'tester', '%s_%s' % (label, nm))
    a, ra = tester(nd, base + '_netmorph', ['--format', 'netmorph', '--name', nm])
    b, rb = tester(w1, base + '_w1_typed', ['--format', 'nes', '--cell-types', nd, '--name', nm + '_w1'])
    c, rc = tester(w1, base + '_w1_default', ['--format', 'nes', '--name', nm + '_w1_default'])
    T['tester_runs'] = dict(netmorph=a, w1_typed=b, w1_default=c)
    if ra is None or rb is None: T['error'] = 'tester failed'; json.dump(S, open(OUT, 'w'), indent=1, default=str); continue
    T['gates_netmorph'] = gates(ra); T['gates_w1_typed'] = gates(rb); T['gates_w1_default'] = gates(rc) if rc else None
    T['meta_w1_typed'] = {k: rb['models'][0]['meta'].get(k) for k in ('file_version', 'cell_type_source', 'geometry_mode', 'axon_dendrite_labels', 'counts', 'receptors_grouped_when_saved')}
    T['meta_w1_default'] = {k: rc['models'][0]['meta'].get(k) for k in ('file_version', 'cell_type_source', 'geometry_mode', 'axon_dendrite_labels', 'counts')} if rc else None
    T['type_map_default'] = rc['models'][0].get('type_map') if rc else None
    # cell types: ours (Netmorph type column) vs what the tester picks by default, rebuilt with the tester's own code
    m = io_nes.load(w1); labels = m.meta['cell_labels']; ours = list(cell_types_from(nd, labels))
    mt, why = NM.cell_types(w1, labels, m.meta.get('cell_regions'))
    dflt, src = (list(mt), why) if mt is not None else (list(m.cell_type), m.meta['cell_type_source'] + ' [metadata: %s]' % why)
    eq = {'pyramidal': ('pyramidal', 'excitatory'), 'interneuron': ('interneuron', 'inhibitory')}
    agree = sum(d in eq.get(o, (o,)) for o, d in zip(ours, dflt))
    T['cell_types'] = dict(source_default=src, metadata_result=why, ours_counts=dict(collections.Counter(ours)), default_counts=dict(collections.Counter(dflt)),
                           agree=agree, n=len(ours), disagree_examples=[[i, o, d] for i, (o, d) in enumerate(zip(ours, dflt)) if d not in eq.get(o, (o,))][:10],
                           file_version=m.meta.get('file_version'))
    T['delays'] = delays(w1, ours); T['file_facts_w1'] = X.pair_table(w1)[1]
    T['B05'] = [x for x in T['gates_w1_typed'] if x['id'] == 'B-05']
    json.dump(S, open(OUT, 'w'), indent=1, default=str)
json.dump(S, open(OUT, 'w'), indent=1, default=str); print('OUT', OUT)
for nm, T in S['seeds'].items():
    print(nm, T.get('error'), 'B05', [(x['status'], x['value'], (x.get('reported') or {}).get('p10')) for x in T.get('B05', [])], 'types', {k: T.get('cell_types', {}).get(k) for k in ('agree', 'n', 'source_default')})
