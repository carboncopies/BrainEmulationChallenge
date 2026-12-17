"""R1 scoring (PREREG_R1.md section 3): tester on main, twice per seed, plus offline measures and the D1 rule.
Usage: r1_score.py runs/r1_<stamp>.json  -> tester/<Hpn>_{netmorph,w1}/ and runs/score_<stamp>.json; prints a summary."""
import sys, os, json, struct, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RN = H.split('/randal_reply_n/')[0] + '/randal_reply_n'
TD = '/home/johnjose/BrainGenix/wt/bec-autoassoc/src/components/realism_tester'   # tester on main (this folder equals origin/main)
sys.path.insert(0, TD)
from rt import io_nes
from realism_tester import cell_types_from
PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
STEP1 = os.path.join(RN, 'randal_dec6/STEP1_ASSUMPTIONS_v4.json')
SCAN = {'Hp1': (99.8, 34.2, 7.38, 0.168), 'Hp2': (98.7, 36.6, 7.31, 0.168), 'Hp3': (94.8, 41.6, 7.04, 0.154)}   # PREREG section 4 (E): B-05 mean, p10, A-09 mean, share > 12
HREF = {'Hp1': 'H1', 'Hp2': 'H2', 'Hp3': 'H3'}
run = json.load(open(sys.argv[1])); stamp = run['stamp']; OUT = os.path.join(H, 'runs', 'score_%s.json' % stamp)
S = dict(run=os.path.abspath(sys.argv[1]), tester_dir=TD, step1=STEP1, seeds={})

def tester(model, out, extra):
    os.makedirs(out, exist_ok=True)
    cmd = [PY, os.path.join(TD, 'realism_tester.py'), '--model', model, '--profile', 'ca3_verified', '--step1', STEP1, '--out', out] + extra
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, REALISM_TESTER_DIR=TD))
    open(os.path.join(out, 'tester.log'), 'w').write(r.stdout + r.stderr)
    res = json.load(open(os.path.join(out, 'results.json'))) if r.returncode == 0 and os.path.exists(os.path.join(out, 'results.json')) else None
    return dict(cmd=' '.join(cmd), rc=r.returncode), res
def gates(res):
    m = res['models'][0]; return [dict(id=s['id'], status=s['status'], value=s.get('value'), band=s.get('band'), metric=s.get('metric'), reported=s.get('reported')) for s in m['step1']], m['metrics']
def delays(path, types):
    """per pathway (pre type -> post type, transmitter): n receptors, min / median / max OnsetDelay_ms, from the saved model."""
    REC = io_nes.REC; b = open(path, 'rb').read(76); h = dict(zip(['SG','Sph','Cyl','Box','Comp','Rec','Neu','Reg','Circ'], struct.unpack('<9Q', b[4:76])))
    off = 76+16*h['SG']+40*h['Sph']+64*h['Cyl']+56*h['Box']+32*h['Comp']
    r = np.array(np.memmap(path, dtype=REC, mode='r', offset=off, shape=(h['Rec'],)))
    fl = io_nes._neuron_flats(np.memmap(path, dtype='u1', mode='r'), off + REC.itemsize * h['Rec'], h); c2n = {}
    for i, n in enumerate(fl):
        for k in ('soma', 'dend', 'axon'):
            for cid in n[k]: c2n[int(cid)] = i
    pre = np.array([c2n[int(x)] for x in r['Src']]); post = np.array([c2n[int(x)] for x in r['Dst']]); t = np.array(types)
    out = {}
    for nt, nn in ((0, 'AMPA'), (1, 'GABA'), (2, 'NMDA')):
        for a in ('pyramidal', 'interneuron'):
            for bb in ('pyramidal', 'interneuron'):
                m = (r['NT'] == nt) & (t[pre] == a) & (t[post] == bb)
                if m.any(): d = r['Delay'][m].astype(float); out['%s->%s %s' % (a, bb, nn)] = dict(n=int(m.sum()), min=float(d.min()), median=float(np.median(d)), max=float(d.max()))
    return out
def offline(path, ctypes):
    m = io_nes.load(path, cell_types=ctypes); t = np.array(m.cell_type); P = np.where(t == 'pyramidal')[0]; I = np.where(t == 'interneuron')[0]
    pi = {int(c): i for i, c in enumerate(P)}; ii = {int(c): i for i, c in enumerate(I)}
    pre, post, g, sign = m.syn_pre, m.syn_post, np.asarray(m.syn_g), m.syn_sign
    def mat(src, dst, si, di, sel):
        M = np.zeros((len(dst), len(src))); G = np.zeros_like(M); k = sel & np.isin(pre, src) & np.isin(post, dst)
        a = np.array([si[int(x)] for x in pre[k]], int); b = np.array([di[int(x)] for x in post[k]], int); np.add.at(M, (b, a), 1); np.add.at(G, (b, a), g[k]); return M, G
    Mip, Gip = mat(I, P, ii, pi, sign < 0); Mpp, Gpp = mat(P, P, pi, pi, sign > 0)
    np.fill_diagonal(Mpp, 0); np.fill_diagonal(Gpp, 0)
    pr = Mip[Mip > 0]; b05 = Gip.sum(1); spp = Mpp[Mpp > 0]; eload = Gpp.sum(1)
    return dict(n_pyr=len(P), n_int=len(I),
                A09=dict(int_pyr_p=float((Mip > 0).mean()), contacts_per_pair_mean=float(pr.mean()), p90=float(np.percentile(pr, 90)), max=float(pr.max()), share_gt12=float((pr > 12).mean()),
                         contacts_per_pyramid_mean=float(Mip.sum(1).mean())),
                B05_offline=dict(mean_nS=float(b05.mean()), p10_nS=float(np.percentile(b05, 10)), min_nS=float(b05.min()), share_ge84=float((b05 >= 84).mean()), per_contact_nS=float(Gip.sum() / max(Mip.sum(), 1))),
                PP=dict(p=float((Mpp > 0).sum() / (len(P) * (len(P) - 1))), spp_mean=float(spp.mean())),
                exc_load_w1=dict(note='summed AMPA G x 1 (weight 1) from pyramids, nS = AMPA contacts x 0.98', median=float(np.median(Mpp.sum(1) * 0.98)),
                                 mean=float((Mpp.sum(1) * 0.98).mean()), p95=float(np.percentile(Mpp.sum(1) * 0.98, 95)), p99=float(np.percentile(Mpp.sum(1) * 0.98, 99)), max=float((Mpp.sum(1) * 0.98).max()),
                                 cells_gt_240=int(((Mpp.sum(1) * 0.98) > 240).sum())))

allpass = True; b05_band = []
for seed, X in sorted(run['seeds'].items()):
    nm = X['name']; T = S['seeds'][nm] = dict(seed=int(seed), netmorph_dir=X.get('netmorph_dir'), model_w1=X.get('model_w1'), model_grown=X.get('model_grown'))
    if not (X.get('completion', {}).get('ok') and X.get('w1_readback', {}).get('ok')):
        T['error'] = 'growth or w1 step not complete: %s' % {k: X.get(k) for k in ('status', 'error', 'completion')}; allpass = False; continue
    a, ra = tester(X['netmorph_dir'], os.path.join(H, 'tester', nm + '_netmorph'), ['--format', 'netmorph', '--name', nm])
    b, rb = tester(X['model_w1'], os.path.join(H, 'tester', nm + '_w1'), ['--format', 'nes', '--cell-types', X['netmorph_dir'], '--name', nm + '_w1'])
    T['tester_netmorph'], T['tester_w1'] = a, b
    if ra is None or rb is None: T['error'] = 'tester failed'; allpass = False; continue
    ga, ma = gates(ra); gb, mb = gates(rb); T['gates_netmorph'] = ga; T['gates_w1'] = gb
    labels = rb['models'][0]['meta'].get('cell_labels'); ct = cell_types_from(X['netmorph_dir'], labels)
    T['offline'] = offline(X['model_w1'], ct); T['delays'] = delays(X['model_w1'], ct)
    b05 = [x for x in gb if x['id'] == 'B-05']; T['B05_tester'] = b05
    Aids = ('A-01', 'A-03', 'A-05', 'A-06', 'A-08'); T['A_gates'] = {x['id'] + ('' if x['id'] != 'A-08' else ':' + str(x.get('metric'))): x['status'] for x in ga if x['id'] in Aids}
    # H reference (same seed, old stack) for prediction 6
    try:
        hr = json.load(open(os.path.join(RN, 'combo_h/tester', HREF[nm], 'results.json')))['models'][0]['metrics']
        T['H_ref'] = dict(pp_p=hr['conn_prob.pyramidal.to.pyramidal'], pp_spp=hr['syn_per_pair.pyramidal.to.pyramidal'], ip_p=hr['conn_prob.interneuron.to.pyramidal'], ip_spp=hr['syn_per_pair.interneuron.to.pyramidal'])
        T['Hp_tester'] = dict(pp_p=ma['conn_prob.pyramidal.to.pyramidal'], pp_spp=ma['syn_per_pair.pyramidal.to.pyramidal'], ip_p=ma['conn_prob.interneuron.to.pyramidal'], ip_spp=ma['syn_per_pair.interneuron.to.pyramidal'])
    except Exception as e: T['H_ref_error'] = repr(e)
    T['scan'] = dict(zip(('b05_mean', 'b05_p10', 'a09_mean', 'share_gt12'), SCAN[nm]))
    json.dump(S, open(OUT, 'w'), indent=1, default=str)
json.dump(S, open(OUT, 'w'), indent=1, default=str); print('OUT', OUT)
for nm, T in S['seeds'].items():
    print(nm, json.dumps({k: T.get(k) for k in ('error', 'A_gates', 'B05_tester')}, default=str)[:1500])
    if 'offline' in T: print('  offline', json.dumps(T['offline'])[:1200]); print('  delays', json.dumps(T['delays'])[:800])
