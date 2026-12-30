"""Autoassoc R0: new-stack smoke test (PREREG_R0.md). Usage: r0.py <api_port>
Grows the XOR reservoir (LIFC), then checks (i) the per-type GABA weight route, (ii) STDP block / prune, (iii) SaveModel weights
after reload, (iv) grown delays, (v) the conversion weight. Workarounds for failures are measured with offline-patched model copies.
Every verdict comes from readback (GetConnectome, saved model file). Writes runs/r0_<stamp>.json."""
import sys, os, json, time, glob, shutil, struct
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack')      # nes_lib: new client + Credentials login
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/tools')      # model_delays.REC (72-byte LIFCReceptorBase)
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/tools'); import model_file as MF; sys.path.insert(0, MF.RTDIR)  # stack a4 (default from 2026-12-30; a3 before): rt.io_nes of rt_dir (BEC main 0a70345c); was wt/bec-autoassoc  # rt.io_nes (tester on main)
import nes_lib as L
sys.path.append('/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack'); import bgx_meta as BM; import netmorph_rules as NR  # a4: metadata; Netmorph rules (compat default, BGX_NETMORPH_RULES)
import BrainGenix.NES as NES
import growth_order as GO; GO.choose(sys.argv)   # sequential growth per NES (standard from 2026-12-30): lock per port; --concurrent-growth opts out
from model_delays import REC
from rt import io_nes
CT = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}; FILE_NT = {0: 'AMPA', 1: 'GABA', 2: 'NMDA'}
TOL = 1e-4
port = int(sys.argv[1]); stamp = time.strftime('%Y%m%d-%H%M%S')
R = dict(stamp=stamp, port=port, prereg='PREREG_R0.md', checks={}, timing={}, models={})
os.makedirs(os.path.join(H, 'runs'), exist_ok=True)
OUT = os.path.join(H, 'runs', 'r0_%s.json' % stamp)
def dump(): json.dump(R, open(OUT, 'w'), indent=1, default=str)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
c = L.connect(port)

def new_sim(name):
    sc = NES.Simulation.Configuration(); sc.Name = name; sc.Seed = 0; return c.CreateSimulation(sc)
def find_conn(x):
    if isinstance(x, str):
        try: x = json.loads(x)
        except Exception: return None
    if isinstance(x, dict):
        if 'ConnectionTargets' in x: return x
        for v in x.values():
            r = find_conn(v)
            if r is not None: return r
    if isinstance(x, (list, tuple)):
        for v in x:
            r = find_conn(v)
            if r is not None: return r
    return None
def conn(sim):
    """{(pre, post, type): [(weight, g_peak_sum, n_receptors), ...]} (one entry per receptor group)."""
    t0 = time.time(); raw = sim.GetConnectome(TimeOut_s=900); J = find_conn(raw)
    assert J is not None, 'no ConnectionTargets in GetConnectome response: %s' % str(raw)[:300]
    out = {}
    for pre, (tg, ty, w, g, n) in enumerate(zip(J['ConnectionTargets'], J['ConnectionTypes'], J['ConnectionWeights'], J['ConnectionGPeakSum'], J['NumReceptors'])):
        for a, b, cw, cg, cn in zip(tg, ty, w, g, n): out.setdefault((pre, int(a), CT.get(int(b), str(b))), []).append((float(cw), float(cg), int(cn)))
    R['timing'].setdefault('getconnectome_s', []).append(round(time.time() - t0, 2)); return out
def wstats(C, typ):
    w = np.array([x[0] for k, v in C.items() if k[2] == typ for x in v]);
    return dict(n_groups=int(len(w)), min=float(w.min()) if len(w) else None, max=float(w.max()) if len(w) else None,
                values={str(k): int(v) for k, v in zip(*np.unique(np.round(w, 4), return_counts=True))} if len(w) else {})
def model_path(name):
    for _ in range(120):
        hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name)
        if hits: return hits[0]
        time.sleep(1)
    raise SystemExit('saved model %s not found' % name)
def save(sim, name):
    t0 = time.time(); r = sim.ModelSave(name, **BM.kw('autoassoc-R0', 0, name, rules=BM.rules(model))); p = model_path(name)
    R['models'][name] = p; R['timing'].setdefault('modelsave_s', []).append(round(time.time() - t0, 2)); log('saved', p, r); return p
def load(name):
    s = new_sim('r0-load-' + name); t0 = time.time(); r = s.ModelLoad(name)
    R['timing'].setdefault('modelload_s', []).append(round(time.time() - t0, 2)); log('loaded', name, r); return s
def recs(path):
    """Receptor table of a saved model plus pre/post neuron of each receptor (via neuron flats)."""
    h, off, _ = MF.layout(path)   # model file version 0 or 1
    r = np.array(np.memmap(path, dtype=REC, mode='r', offset=off, shape=(h['Rec'],)))
    fl = MF.neurons(path, h, off)
    c2n = {}
    for i, n in enumerate(fl):
        for k in ('soma', 'dend', 'axon'):
            for cid in n[k]: c2n[int(cid)] = i
    pre = np.array([c2n.get(int(x), -1) for x in r['Src']]); post = np.array([c2n.get(int(x), -1) for x in r['Dst']])
    return r, pre, post, off
def same_counts(path, C):
    """Self-check of the receptor->neuron mapping: receptor counts per (pre, post, type) in the file equal NumReceptors in GetConnectome."""
    r, pre, post, _ = recs(path); cnt = {}
    for a, b, t in zip(pre, post, r['NT']): k = (int(a), int(b), FILE_NT[int(t)]); cnt[k] = cnt.get(k, 0) + 1
    ref = {k: sum(x[2] for x in v) for k, v in C.items()}
    return dict(equal=cnt == ref, n_keys_file=len(cnt), n_keys_conn=len(ref), unmapped=int((pre < 0).sum() + (post < 0).sum()))
def patch_copy(src_name, dst_name, fn):
    sp = model_path(src_name); dp = os.path.join(os.path.dirname(sp), dst_name); shutil.copyfile(sp, dp)
    r, pre, post, off = recs(dp); mm = np.memmap(dp, dtype=REC, mode='r+', offset=off, shape=(len(r),))
    n = fn(mm, pre, post); mm.flush(); del mm; R['models'][dst_name] = dp; return n
def pairings(sim, pres, post, n=10, t0=20.0, gap=50.0, lag=5.0):
    ap = []
    for k in range(n):
        t = t0 + k * gap; ap += [[t, p] for p in pres] + [[t + lag, post]]
    sim.SetSpecificAPTimes(ap); sim.SetSTDP(_DoSTDP=True); sim.RunFor(t0 + n * gap + 20.0, 0.1); L.wait_idle(sim); sim.SetSTDP(_DoSTDP=False)

# ---------------- grow ----------------
sim1 = new_sim('r0-grow-' + stamp)
model, R['netmorph_rules'] = NR.apply(open('/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/smoke/nesvbp-xor-res-sep-targets').read())
t0 = time.time()
with GO.nes_lock(port): gr = sim1.Netmorph_RunAndWait(model, _NeuronClass='LIFC', **BM.kw('autoassoc-R0', 0, 'r0-xor', recipe_text=model, parameters=dict(stamp=stamp)))
R['timing']['grow_s'] = round(time.time() - t0, 1)
R['netmorph'] = {k: v for k, v in gr.items() if k != 'NetmorphOutputFiles'} if isinstance(gr, dict) else str(gr)
assert isinstance(gr, dict) and gr.get('NetmorphStatus') == 'Done', 'growth failed: %s' % str(gr)[:300]
log('grown', R['netmorph']); dump()
C0 = conn(sim1)
F0 = save(sim1, 'r0-grown-' + stamp)
R['mapping_check_grown'] = same_counts(F0, C0)
r0, pre0, post0, _ = recs(F0)

# ---------------- (v) conversion weight ----------------
R['checks']['v'] = dict(
    connectome_after_growth={t: wstats(C0, t) for t in ('AMPA', 'GABA', 'NMDA')},
    file_W_values={str(k): int(v) for k, v in zip(*np.unique(np.round(r0['W'], 6), return_counts=True))},
    source='NetmorphManagerThread.cpp:510 R.Weight = 0.2; (NES master ba758ff6a); no modelfile parameter reaches it',
)
wv = set(np.round(r0['W'], 6).tolist())
R['checks']['v']['verdict'] = 'STILL 0.2 (hard-coded)' if wv == {0.2} else 'CHANGED: %s' % sorted(wv)

# ---------------- (iv) grown delay ----------------
d = r0['Delay'].astype(float)
R['checks']['iv'] = dict(n=int(len(d)), min=float(d.min()), max=float(d.max()),
                         by_type={FILE_NT[t]: dict(n=int((r0['NT'] == t).sum()), min=float(d[r0['NT'] == t].min()), max=float(d[r0['NT'] == t].max())) for t in (0, 1, 2) if (r0['NT'] == t).any()},
                         verdict='PASS' if (d >= 1.099).all() and (d <= 1.101).all() else 'FAIL')
R['checks']['v']['file_STDP_by_type'] = {FILE_NT[t]: {str(k): int(v) for k, v in zip(*np.unique(r0['STDP'][r0['NT'] == t], return_counts=True))} for t in (0, 1, 2) if (r0['NT'] == t).any()}
dump(); log('iv', R['checks']['iv']['verdict'], 'v', R['checks']['v']['verdict'])

# ---------------- (i) GABA weight 1 per pair, NMDA untouched ----------------
gaba = [(k, sum(x[1] for x in v)) for k, v in C0.items() if k[2] == 'GABA']
t0 = time.time()
resp = sim1.BatchSetPrePostStrength([k[0] for k, g in gaba], [k[1] for k, g in gaba], [g for k, g in gaba], 'GABA')
R['timing']['batch_gaba_w1_s'] = round(time.time() - t0, 2)
C1 = conn(sim1)
g_ok = all(abs(x[0] - 1.0) <= TOL for k, v in C1.items() if k[2] == 'GABA' for x in v)
other_same = all(abs(a[0] - b[0]) <= TOL for k, v in C0.items() if k[2] != 'GABA' for a, b in zip(v, C1[k]))
# per-type AMPA change on one excitatory pair with both AMPA and NMDA: NMDA must stay
both = [k[:2] for k in C0 if k[2] == 'AMPA' and (k[0], k[1], 'NMDA') in C0]
e2, e1 = both[0], both[1]
ga = sum(x[1] for x in C0[(e2[0], e2[1], 'AMPA')])
sim1.SetPrePostStrength(e2[0], e2[1], 0.4 * ga, 'AMPA')
# legacy call (no NT) on another pair: documents that it zeroes NMDA
ga1 = sum(x[1] for x in C0[(e1[0], e1[1], 'AMPA')])
sim1.SetPrePostStrength(e1[0], e1[1], 0.2 * ga1)
C1b = conn(sim1)
R['checks']['i'] = dict(
    route='Simulation/BatchSetPrePostStrength with Neurotransmitter="GABA" (also SetPrePostStrength / SetAllStrength take it); Conductance_nS = g_peak_sum gives weight 1',
    n_gaba_pairs=len(gaba), response=str(resp)[:200], all_gaba_w1=g_ok, ampa_nmda_unchanged=other_same,
    gaba_after=wstats(C1, 'GABA'),
    per_type_ampa_pair=dict(pair=e2, ampa_w=[x[0] for x in C1b[(e2[0], e2[1], 'AMPA')]], nmda_w_before=[x[0] for x in C0[(e2[0], e2[1], 'NMDA')]], nmda_w_after=[x[0] for x in C1b[(e2[0], e2[1], 'NMDA')]]),
    legacy_no_nt_pair=dict(pair=e1, ampa_w=[x[0] for x in C1b[(e1[0], e1[1], 'AMPA')]], nmda_w_before=[x[0] for x in C0[(e1[0], e1[1], 'NMDA')]], nmda_w_after=[x[0] for x in C1b[(e1[0], e1[1], 'NMDA')]]),
)
pt = R['checks']['i']['per_type_ampa_pair']
R['checks']['i']['verdict'] = 'PASS' if g_ok and other_same and all(abs(a - b) <= TOL for a, b in zip(pt['nmda_w_before'], pt['nmda_w_after'])) and all(abs(w - 0.4) <= TOL for w in pt['ampa_w']) else 'FAIL'
dump(); log('i', R['checks']['i']['verdict'])

# ---------------- (iii) SaveModel keeps weights after reload ----------------
F1 = save(sim1, 'r0-w1-' + stamp)
r1, pre1, post1, _ = recs(F1)
R['checks']['iii'] = dict(file_W_by_type={FILE_NT[t]: {str(k): int(v) for k, v in zip(*np.unique(np.round(r1['W'][r1['NT'] == t], 4), return_counts=True))} for t in (0, 1, 2)})
sim2 = load('r0-w1-' + stamp); C2 = conn(sim2)
R['checks']['iii']['after_reload'] = {t: wstats(C2, t) for t in ('AMPA', 'GABA', 'NMDA')}
R['checks']['iii']['verdict'] = 'PASS' if all(abs(x[0] - 1.0) <= TOL for k, v in C2.items() if k[2] == 'GABA' for x in v) else 'FAIL'
# workaround A: re-apply the batch after every load
t0 = time.time(); sim2.BatchSetPrePostStrength([k[0] for k, g in gaba], [k[1] for k, g in gaba], [g for k, g in gaba], 'GABA'); ta = time.time() - t0
C2b = conn(sim2)
R['checks']['iii']['workaround_reapply'] = dict(seconds=round(ta, 2), all_gaba_w1=all(abs(x[0] - 1.0) <= TOL for k, v in C2b.items() if k[2] == 'GABA' for x in v))
dump(); log('iii', R['checks']['iii']['verdict'])

# ---------------- (ii) STDP block / prune ----------------
# post cell with >= 2 AMPA inputs: a (pruned) and c (control)
inputs = {}
for k in C0:
    if k[2] == 'AMPA': inputs.setdefault(k[1], []).append(k[0])
post = max(inputs, key=lambda p: len(inputs[p])); a, cc = inputs[post][0], inputs[post][1]
ga_a = sum(x[1] for x in C0[(a, post, 'AMPA')])
sim1.SetPrePostStrength(a, post, 0.0, 'AMPA')
Cp = conn(sim1); w_a0 = [x[0] for x in Cp[(a, post, 'AMPA')]]; w_c0 = [x[0] for x in Cp[(cc, post, 'AMPA')]]
pairings(sim1, [a, cc], post)
Cs = conn(sim1)
R['checks']['ii'] = dict(
    per_pair_stdp_route='none: Simulation/SetSTDP is global; per-receptor STDP_Method is set at build (conversion) and no route edits it',
    prune_route='SetPrePostStrength(pre, post, 0, Neurotransmitter=type) sets that group weight to 0',
    pair_pruned=(a, post), pair_control=(cc, post), pairings='10 x (pre at t, post at t+5 ms), 50 ms apart, STDP on',
    pruned_w_before=w_a0, pruned_w_after_stdp=[x[0] for x in Cs[(a, post, 'AMPA')]],
    control_w_before=w_c0, control_w_after_stdp=[x[0] for x in Cs[(cc, post, 'AMPA')]],
)
stays0 = all(abs(x[0]) <= TOL for x in Cs[(a, post, 'AMPA')])
R['checks']['ii']['prune_survives_stdp'] = stays0
R['checks']['ii']['stdp_active_on_control'] = any(abs(x - y[0]) > TOL for x, y in zip(w_c0, Cs[(cc, post, 'AMPA')]))
R['checks']['ii']['verdict'] = 'FAIL (no per-pair STDP block%s)' % ('; prune survives STDP' if stays0 else '; pruned pair revives under STDP')
dump(); log('ii', R['checks']['ii']['verdict'])

# ---------------- workarounds by offline patch of a saved copy ----------------
# W: GABA -> 1 (iii); pruned pair a->post AMPA: W 0 and STDP_Method 0/NONE (ii)
def fix(mm, pre, post_):
    g = mm['NT'] == 1; mm['W'][g] = 1.0
    sel = (pre == a) & (post_ == post) & (mm['NT'] == 0); mm['W'][sel] = 0.0; mm['STDP'][sel] = 0
    return dict(gaba=int(g.sum()), pruned=int(sel.sum()))
pname = 'r0-patched-' + stamp
t0 = time.time(); npatch = patch_copy('r0-grown-' + stamp, pname, fix); tp = time.time() - t0
R['mapping_check_patch'] = same_counts(R['models'][pname], C0)
sim3 = load(pname); C3 = conn(sim3)
w3_a = [x[0] for x in C3[(a, post, 'AMPA')]]; w3_c = [x[0] for x in C3[(cc, post, 'AMPA')]]
pairings(sim3, [a, cc], post); C3s = conn(sim3)
R['workaround_patch'] = dict(
    seconds_patch=round(tp, 2), patched=npatch,
    gaba_after_load=wstats(C3, 'GABA'), ampa_nmda_other_unchanged=all(abs(x[0] - y[0]) <= TOL for k, v in C0.items() if k[2] != 'GABA' and k != (a, post, 'AMPA') for x, y in zip(v, C3[k])),
    pruned_w_after_load=w3_a, pruned_w_after_stdp=[x[0] for x in C3s[(a, post, 'AMPA')]],
    control_w_after_load=w3_c, control_w_after_stdp=[x[0] for x in C3s[(cc, post, 'AMPA')]],
)
wp = R['workaround_patch']
wp['gaba_w1_ok'] = wp['gaba_after_load']['min'] is not None and abs(wp['gaba_after_load']['min'] - 1) <= TOL and abs(wp['gaba_after_load']['max'] - 1) <= TOL
wp['prune_survives_stdp'] = all(abs(x) <= TOL for x in wp['pruned_w_after_stdp'])
dump(); log('workaround', json.dumps({k: wp[k] for k in ('gaba_w1_ok', 'prune_survives_stdp', 'ampa_nmda_other_unchanged')}))
R['done'] = True; dump(); print(json.dumps(R['checks'], indent=1, default=str)[:6000]); print('OUT', OUT)
