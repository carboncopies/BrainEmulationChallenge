"""Task E: focused API-level tests for the four NES MR branches. Usage: tests_mr.py <api_port> <label>
Run the same script on master and on each branch build; compare.py puts the results side by side.
  T1 neurite  : grow Randal's XOR reservoir (LIFC), ModelSave, parse the saved file: are dendrite and axon compartment lists
                duplicates of each other? Receptor src/dst compartments; connectivity per (pre, post, type); spikes of a fixed stimulus.
  T2 modelsave: R0 check (iii) on the same grown model: GABA weight 1 via BatchSetPrePostStrength(NT='GABA'), plus STDP-learned
                AMPA weights (10 pre->post pairings, STDP on); ModelSave; weights in the file and after ModelLoad.
  T3 spikewin : GetSpikeTimes with SinceTime_ms and NeuronIDs (raw request) vs the full response.
  T4 gnorm    : stamped circuit, 1 source forced at 200 Hz for 10 s onto 40 targets (AMPA 0.5/3 ms, 1 synapse each): wall time of
                RunFor, and every target spike time.
Writes runs/<label>_<stamp>.json."""
import sys, os, json, time, glob, struct
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/smoke')
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/tools')
sys.path.insert(0, '/home/johnjose/BrainGenix/wt/bec-autoassoc/src/components/realism_tester')
import nes_lib as L
import BrainGenix.NES as NES
from model_delays import REC
from rt import io_nes
CT = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}; FILE_NT = {0: 'AMPA', 1: 'GABA', 2: 'NMDA'}
port, label = int(sys.argv[1]), sys.argv[2]; stamp = time.strftime('%Y%m%d-%H%M%S')
ONLY = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else {'T1', 'T2', 'T3', 'T4'}
R = dict(label=label, stamp=stamp, port=port, tests={}, timing={})
os.makedirs(os.path.join(H, 'runs'), exist_ok=True); OUT = os.path.join(H, 'runs', '%s_%s.json' % (label, stamp))
def dump(): json.dump(R, open(OUT, 'w'), indent=1, default=str)
def log(*a): print(time.strftime('%H:%M:%S'), label, *a, flush=True)
c = L.connect(port); R['login'] = os.environ.get('BRAINGENIX_USER') or 'credentials file'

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
def run(sim, dur):
    """RunFor and wait until the sim clock has advanced by dur and the sim is idle (wait_idle alone can return before the run starts)."""
    t_start = float(sim.GetStatus()['InSimulationTime_ms']); sim.RunFor(dur, 0.1)
    while True:
        st = sim.GetStatus()
        if not st['IsSimulating'] and float(st['InSimulationTime_ms']) >= t_start + dur - 0.5: return
        time.sleep(0.05)
def conn(sim):
    for k in range(600):
        try: raw = sim.GetConnectome(TimeOut_s=900); break
        except ConnectionError as e:
            if "'StatusCode': 5" not in str(e): raise
            time.sleep(0.5)
    J = find_conn(raw); out = {}
    for pre, (tg, ty, w, g, n) in enumerate(zip(J['ConnectionTargets'], J['ConnectionTypes'], J['ConnectionWeights'], J['ConnectionGPeakSum'], J['NumReceptors'])):
        for a, b, cw, cg, cn in zip(tg, ty, w, g, n): out.setdefault((pre, int(a), CT.get(int(b), str(b))), []).append((float(cw), float(cg), int(cn)))
    return out
def model_path(name):
    for _ in range(120):
        hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name)
        if hits: return hits[0]
        time.sleep(1)
    raise SystemExit('saved model %s not found' % name)
def save(sim, name):
    t0 = time.time(); sim.ModelSave(name); p = model_path(name); R['timing'].setdefault('modelsave_s', []).append(round(time.time() - t0, 2)); return p
def header(path):
    b = open(path, 'rb').read(76); return dict(zip(['SG', 'Sph', 'Cyl', 'Box', 'Comp', 'Rec', 'Neu', 'Reg', 'Circ'], struct.unpack('<9Q', b[4:76])))
def recs(path):
    h = header(path); off = 76 + 16 * h['SG'] + 40 * h['Sph'] + 64 * h['Cyl'] + 56 * h['Box'] + 32 * h['Comp']
    r = np.array(np.memmap(path, dtype=REC, mode='r', offset=off, shape=(h['Rec'],)))
    fl = io_nes._neuron_flats(np.memmap(path, dtype='u1', mode='r'), off + 72 * h['Rec'], h)
    return h, r, fl
def spikes(sim, extra=None):
    q = {"SimulationID": sim.ID}; q.update(extra or {})
    resp = sim.RequestHandler.BuildPostQuery([{"Simulation/GetSpikeTimes": q}], "/NES")[0]
    return resp
def spk(resp):
    st = resp.get('SpikeTimes') if isinstance(resp, dict) else None
    return {k: list(map(float, v.get('tSpike_ms', []) if isinstance(v, dict) else v)) for k, v in (st or {}).items()}

# ======================= T1 + T2 + T3 on the grown model =======================
if ONLY & {'T1', 'T2', 'T3'}:
    sim = new_sim('mre-grow-%s-%s' % (label, stamp))
    model = open('/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/smoke/nesvbp-xor-res-sep-targets').read()
    t0 = time.time(); gr = sim.Netmorph_RunAndWait(model, _NeuronClass='LIFC'); R['timing']['grow_s'] = round(time.time() - t0, 1)
    assert isinstance(gr, dict) and gr.get('NetmorphStatus') == 'Done', 'growth failed: %s' % str(gr)[:300]
    C0 = conn(sim); log('grown', len(C0), 'groups')
    F0 = save(sim, 'mre-grown-%s-%s' % (label, stamp)); h, r, fl = recs(F0)
    # ---- T1 neurite ----
    ident = sum(1 for n in fl if len(n['dend']) > 0 and np.array_equal(np.sort(n['dend']), np.sort(n['axon'])))
    same_len = sum(1 for n in fl if len(n['dend']) == len(n['axon']) and len(n['dend']) > 0)
    dset = set(int(x) for n in fl for x in n['dend']); aset = set(int(x) for n in fl for x in n['axon'])
    sset = set(int(x) for n in fl for x in n['soma'])
    dst_where = dict(soma=float(np.mean([int(d) in sset for d in r['Dst']])), dend=float(np.mean([int(d) in dset for d in r['Dst']])), axon=float(np.mean([int(d) in aset for d in r['Dst']])))
    src_in_axon = float(np.mean([int(s) in aset for s in r['Src']])); dst_in_dend = float(np.mean([int(d) in dset for d in r['Dst']]))
    keys = sorted('%d-%d-%s:%d' % (k[0], k[1], k[2], sum(x[2] for x in v)) for k, v in C0.items())
    T1 = dict(model=F0, header=h, n_neurons=len(fl), neurons_with_equal_len_dend_axon=same_len,
              neurons_with_identical_dend_axon_ids=ident, n_dend_comp=int(sum(len(n['dend']) for n in fl)), n_axon_comp=int(sum(len(n['axon']) for n in fl)),
              dend_axon_overlap=len(dset & aset), receptor_src_in_axon=src_in_axon, receptor_dst_in_dend=dst_in_dend, receptor_dst_where=dst_where,
              n_receptors=int(h['Rec']), n_groups=len(C0), conn_keys_sha=__import__('hashlib').sha256('\n'.join(keys).encode()).hexdigest()[:16],
              conn_keys=keys)
    # fixed stimulus: 6 cells forced at 3 times, 300 ms run, spike times of all cells
    ap = [[t, n] for t in (20.0, 120.0, 220.0) for n in range(6)]
    sim.SetSpecificAPTimes(ap); run(sim, 300.0)
    full = spk(spikes(sim)); T1['stim_spikes'] = full; T1['stim_n_spikes'] = sum(len(v) for v in full.values())
    R['tests']['T1'] = T1; dump(); log('T1', {k: T1[k] for k in ('n_neurons', 'neurons_with_equal_len_dend_axon', 'neurons_with_identical_dend_axon_ids', 'n_dend_comp', 'n_axon_comp', 'dend_axon_overlap', 'receptor_src_in_axon', 'receptor_dst_in_dend', 'receptor_dst_where', 'n_receptors', 'stim_n_spikes')})
    # ---- T3 spike window (on the stimulus run above) ----
    if 'T3' in ONLY:
        ids = sorted(int(k) for k, v in full.items() if v)[:3]
        w = spikes(sim, {"SinceTime_ms": 100.0, "NeuronIDs": ids}); ww = spk(w)
        exp = {str(i): [t for t in full[str(i)] if t >= 100.0] for i in ids}
        bad = spikes(sim, {"NeuronIDs": [10 ** 6]})
        R['tests']['T3'] = dict(ids=ids, full_n_neurons=len(full), full_n_spikes=sum(len(v) for v in full.values()),
                                windowed_n_neurons=len(ww), windowed_n_spikes=sum(len(v) for v in ww.values()),
                                expected=exp, windowed=ww, windowed_equals_expected=(ww == exp), windowed_equals_full=(ww == full),
                                invalid_id_status=(bad.get('StatusCode') if isinstance(bad, dict) else str(bad)[:200]),
                                no_field_equals_full=(spk(spikes(sim)) == full))
        dump(); log('T3', {k: R['tests']['T3'][k] for k in ('windowed_n_neurons', 'windowed_n_spikes', 'windowed_equals_expected', 'windowed_equals_full', 'invalid_id_status')})
    # ---- T2 modelsave ----
    if 'T2' in ONLY:
        gaba = [k for k in C0 if k[2] == 'GABA']
        sim.BatchSetPrePostStrength([k[0] for k in gaba], [k[1] for k in gaba], [sum(x[1] for x in C0[k]) for k in gaba], 'GABA')
        ampa = sorted(k for k in C0 if k[2] == 'AMPA' and k[0] != k[1])
        pre, post = ampa[0][0], ampa[0][1]
        t0 = 400.0; ap = []
        for k in range(10): t = t0 + k * 50.0; ap += [[t, pre], [t + 5.0, post]]
        sim.SetSpecificAPTimes(ap); sim.SetSTDP(_DoSTDP=True); run(sim, 600.0); sim.SetSTDP(_DoSTDP=False)  # sim clock is at 300 ms after T1; pairings 400-855 ms
        C1 = conn(sim)
        w_gaba_live = sorted(set(round(x[0], 4) for k in gaba for x in C1[k])); w_pair_live = [x[0] for x in C1[(pre, post, 'AMPA')]]
        F1 = save(sim, 'mre-edited-%s-%s' % (label, stamp)); h1, r1, fl1 = recs(F1)
        c2n = {}
        for i, n in enumerate(fl1):
            for kk in ('soma', 'dend', 'axon'):
                for cid in n[kk]: c2n[int(cid)] = i
        rp = np.array([c2n.get(int(x), -1) for x in r1['Src']]); rq = np.array([c2n.get(int(x), -1) for x in r1['Dst']])
        fileW = {FILE_NT[t]: sorted(set(np.round(r1['W'][r1['NT'] == t], 4).tolist())) for t in (0, 1, 2)}
        pairW = sorted(set(np.round(r1['W'][(rp == pre) & (rq == post) & (r1['NT'] == 0)], 4).tolist()))
        s2 = new_sim('mre-load-%s-%s' % (label, stamp)); s2.ModelLoad('mre-edited-%s-%s' % (label, stamp)); C2 = conn(s2)
        R['tests']['T2'] = dict(pair=[pre, post], gaba_groups=len(gaba), live_gaba_w=w_gaba_live, live_pair_w=w_pair_live,
                                file_W_by_type=fileW, file_pair_W=pairW,
                                reload_gaba_w=sorted(set(round(x[0], 4) for k in gaba for x in C2[k])),
                                reload_pair_w=[x[0] for x in C2[(pre, post, 'AMPA')]],
                                reload_other_ampa_w=sorted(set(round(x[0], 4) for k, v in C2.items() if k[2] == 'AMPA' and k != (pre, post, 'AMPA') for x in v)))
        dump(); log('T2', {k: R['tests']['T2'][k] for k in ('live_gaba_w', 'live_pair_w', 'file_pair_W', 'reload_gaba_w', 'reload_pair_w')})

# ======================= T4 g_norm lookback =======================
if 'T4' in ONLY:
    sim = new_sim('mre-gnorm-%s-%s' % (label, stamp))
    cell = dict(Vrest=-70.0, Vreset=-60.0, Vth=-50.0, R_MOhm=100.0, C_pF=100.0, tref=2.0)
    B = L.Builder(sim, cell); kin = dict(E=0.0, rise=0.5, decay=3.0)
    src = B.neuron('S', [0, 0, 0]); tg = [B.neuron('T%d' % i, [20 + 15 * i, 50, 0]) for i in range(40)]
    for i, t in enumerate(tg): B.receptor(src, t, 2.0 + 0.1 * i, 1.0, kin)   # 2.0-5.9 nS: from subthreshold to firing at 200 Hz drive
    T = 10000.0; ap = [[5.0 * k + 1.0, src['id']] for k in range(int(T / 5.0))]
    sim.SetSpecificAPTimes(ap)
    t0 = time.time(); run(sim, T); wall = time.time() - t0
    s = spk(spikes(sim))
    R['tests']['T4'] = dict(T_ms=T, dt=0.1, n_targets=40, input_hz=200, wall_s=round(wall, 2), spikes=s,
                            n_spikes_targets=sum(len(v) for k, v in s.items() if int(k) != src['id']))
    dump(); log('T4 wall_s', round(wall, 2), 'target spikes', R['tests']['T4']['n_spikes_targets'])
log('DONE', OUT)
