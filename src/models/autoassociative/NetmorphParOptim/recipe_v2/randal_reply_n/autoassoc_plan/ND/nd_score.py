"""ND (PREREG_ND.md §3-4): score every growth of an nd_grow run.
Per growth: tester (a4, rt_dir) on the Netmorph folder (A gates, A-09, ball_index) and on the weight-1 copy (B-05); offline counts
(A-09, B-05 = GABA contacts x 0.8 nS x 1, A-08 PP/PI); fingerprints for the determinism checks; nd_hub load and spatial metrics.
Usage: nd_score.py <grow.json> <score.json>"""
import sys, os, json, glob, hashlib, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RN = H.split('/randal_reply_n/')[0] + '/randal_reply_n'
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/tools'); import model_file as MF; TD = MF.RTDIR
sys.path.insert(0, H); import nd_hub
PY = os.environ.get('BGX_PY', '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/venv/bin/python')
STEP1 = os.path.join(RN, 'randal_dec6/STEP1_ASSUMPTIONS_v4.json')
NODEF = ('rootnodes', 'continuationnodes', 'bifurcationnodes', 'growthcones')   # tuft/oblique files hold labels only


def tester(model, out, extra):
    os.makedirs(out, exist_ok=True)
    cmd = [PY, os.path.join(TD, 'realism_tester.py'), '--model', model, '--profile', 'ca3_verified', '--step1', STEP1, '--out', out] + extra
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, REALISM_TESTER_DIR=TD))
    open(os.path.join(out, 'tester.log'), 'w').write(r.stdout + r.stderr)
    f = os.path.join(out, 'results.json'); res = json.load(open(f)) if r.returncode == 0 and os.path.exists(f) else None
    return dict(cmd=' '.join(cmd), rc=r.returncode), res


def gates(res):
    m = res['models'][0]
    return [dict(id=s['id'], status=s['status'], value=s.get('value'), band=s.get('band'), metric=s.get('metric')) for s in m['step1']], m['metrics']


def network(d):
    """neuron index/type by label; contact counts per (pre idx, post idx, receptor); fingerprints."""
    lab, typ = [], []
    for l in open(glob.glob(d + '/*_net.txt.neurons')[0]):
        if l[0] == '#' or not l.strip(): continue
        p = l.strip().split(','); lab.append(p[1]); typ.append(p[2])
    ix = {x: i for i, x in enumerate(lab)}; cnt = {}; pts = []
    for l in open(glob.glob(d + '/*.synapses')[0]):
        if l[0] == '#': continue
        p = l.split(','); k = (ix[p[10]], ix[p[11]], p[1]); cnt[k] = cnt.get(k, 0) + 1
        pts.append('%s,%.3f,%.3f,%.3f,%d,%d' % (p[1], float(p[5]), float(p[6]), float(p[7]), ix[p[10]], ix[p[11]]))
    nodes = []
    for f in NODEF:
        for g in glob.glob(d + '/*_net.txt.' + f):
            for l in open(g):
                if l[0] == '#' or not l.strip(): continue
                p = l.split(','); nodes.append('%s,%s,%.3f,%.3f,%.3f,%d' % (f, p[2], float(p[3]), float(p[4]), float(p[5]), ix.get(p[6], -1)))
    sha = lambda L: hashlib.sha256('\n'.join(sorted(L)).encode()).hexdigest()[:16]
    t = np.array(typ); P = t == 'pyramidal'; I = t == 'interneuron'
    def path(a, b, rec):
        return {k: v for k, v in cnt.items() if k[2] == rec and a[k[0]] and b[k[1]] and k[0] != k[1]}
    pp = path(P, P, 'AMPAR'); ip = path(I, P, 'GABAR'); pi = path(P, I, 'AMPAR')
    fp = dict(contacts_all=sha(['%d,%d,%s,%d' % (k + (v,)) for k, v in cnt.items()]), synapse_points=sha(pts), nodes=sha(nodes),
              pp=sha(['%d,%d,%d' % (k[0], k[1], v) for k, v in pp.items()]), ip=sha(['%d,%d,%d' % (k[0], k[1], v) for k, v in ip.items()]), n_nodes=len(nodes))
    nP, nI = int(P.sum()), int(I.sum()); ipv = np.array(list(ip.values())) if ip else np.zeros(1)
    per_pyr = np.zeros(len(t)); [per_pyr.__setitem__(k[1], per_pyr[k[1]] + v) for k, v in ip.items()]
    b05 = per_pyr[P] * 0.8
    off = dict(n_pyr=nP, n_int=nI, receptors=dict((r, sum(v for k, v in cnt.items() if k[2] == r)) for r in ('AMPAR', 'GABAR', 'NMDAR')),
               A09=dict(int_pyr_p=len(ip) / (nI * nP), mean=float(ipv.mean()), median=float(np.median(ipv)), p90=float(np.percentile(ipv, 90)), max=int(ipv.max()), share_gt12=float((ipv > 12).mean())),
               B05_offline=dict(mean_nS=float(b05.mean()), p10_nS=float(np.percentile(b05, 10)), median_nS=float(np.median(b05)), min_nS=float(b05.min()), share_ge84=float((b05 >= 84).mean())),
               A08=dict(pp_spp=float(np.mean(list(pp.values()))) if pp else 0.0, pp_p=len(pp) / (nP * (nP - 1)), pi_spp=float(np.mean(list(pi.values()))) if pi else 0.0, pi_p=len(pi) / (nP * nI)))
    return fp, off


if __name__ == '__main__':
    run = json.load(open(sys.argv[1])); OUT = sys.argv[2]; S = dict(grow=os.path.abspath(sys.argv[1]), tester_dir=TD, step1=STEP1, growths={})
    for n, X in run['growths'].items():
        T = S['growths'][n] = dict(seed=X['seed'], ip=X['ip'], pp=X['pp'], netmorph_dir=X.get('netmorph_dir'), grow_s=X.get('grow_s'))
        if not X.get('completion', {}).get('ok'): T['error'] = 'growth not complete: %s' % {k: X.get(k) for k in ('status', 'error', 'completion')}; continue
        d = X['netmorph_dir'].rstrip('/')
        a, ra = tester(d, os.path.join(H, 'tester', n + '_netmorph'), ['--format', 'netmorph', '--name', n])
        b, rb = tester(X['model_w1'], os.path.join(H, 'tester', n + '_w1'), ['--format', 'nes', '--cell-types', d, '--name', n + '_w1'])
        T['tester_netmorph'], T['tester_w1'] = a, b
        if ra is not None:
            ga, ma = gates(ra); T['gates_netmorph'] = ga
            T['ball_index'] = {k: v.get('mean') for k, v in ma.items() if k.startswith('ball_index') and isinstance(v, dict)}
            T['A09_tester'] = {k: v for k, v in ma.items() if k == 'syn_per_pair.interneuron.to.pyramidal'}
        if rb is not None:
            gb, mb = gates(rb); T['gates_w1'] = gb; T['B05_tester'] = [x for x in gb if x['id'] == 'B-05']
        T['fingerprint'], T['offline'] = network(d)
        G = nd_hub.graph_from_dir(d); T['hub_load'] = nd_hub.load(G); T['hub_spatial'] = nd_hub.spatial(d)
        json.dump(S, open(OUT, 'w'), indent=1, default=str); print(n, 'scored', flush=True)
    json.dump(S, open(OUT, 'w'), indent=1, default=str); print('OUT', OUT)
