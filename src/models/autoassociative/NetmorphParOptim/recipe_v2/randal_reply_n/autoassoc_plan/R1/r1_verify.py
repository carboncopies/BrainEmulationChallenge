"""R1 finish step (no regrowth). Run 161104 grew and saved all 3 seeds and wrote correct GABA-W=1 patched copies, but its connectome
readback used 0-based type codes (connectome codes are 1-based: 1 AMPA, 2 GABA, 3 NMDA), so the live GABA route was sent AMPA pairs
(refused, StatusCode 2) and the readback was mislabelled. This script redoes the in-NES part from the saved models:
  grown model: load -> connectome -> live route BatchSetPrePostStrength(GABA pairs, g_peak_sum, 'GABA') -> readback (R0 check i);
  w1 model (offline patch, unchanged): load -> readback: GABA all 1, AMPA/NMDA equal to the grown load, g_peak equal; mapping check.
Usage: r1_verify.py <port> runs/r1_<stamp>.json  -> runs/r1v_<stamp>.json and runs/r1_<stamp>_fixed.json (input for r1_score.py)."""
import sys, os, json, time, struct
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/smoke'); sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/tools')
import nes_lib as L
import BrainGenix.NES as NES
from model_delays import REC
sys.path.insert(0, '/home/johnjose/BrainGenix/wt/bec-autoassoc/src/components/realism_tester')
from rt import io_nes
CT = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}; FILE_NT = {0: 'AMPA', 1: 'GABA', 2: 'NMDA'}
port, src = int(sys.argv[1]), sys.argv[2]; run = json.load(open(src)); stamp = run['stamp']
OUTV = os.path.join(H, 'runs', 'r1v_%s.json' % stamp); OUTF = os.path.join(H, 'runs', 'r1_%s_fixed.json' % stamp)
V = dict(source=os.path.abspath(src), port=port, user=os.environ.get('BRAINGENIX_USER', 'saved credentials'), seeds={}, at=time.strftime('%Y-%m-%d %H:%M:%S'))
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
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
    J = find_conn(sim.GetConnectome(TimeOut_s=900)); assert J is not None, 'no ConnectionTargets'
    out = {}
    for pre, (tg, ty, w, g, n) in enumerate(zip(J['ConnectionTargets'], J['ConnectionTypes'], J['ConnectionWeights'], J['ConnectionGPeakSum'], J['NumReceptors'])):
        for a, b, cw, cg, cn in zip(tg, ty, w, g, n): out.setdefault((pre, int(a), CT.get(int(b), str(b))), []).append((float(cw), float(cg), int(cn)))
    return out
def wstats(C, typ):
    w = np.array([x[0] for k, v in C.items() if k[2] == typ for x in v])
    return dict(n_groups=int(len(w)), values={str(k): int(v) for k, v in zip(*np.unique(np.round(w, 4), return_counts=True))} if len(w) else {})
def same_counts(path, C):
    b = open(path, 'rb').read(76); h = dict(zip(['SG','Sph','Cyl','Box','Comp','Rec','Neu','Reg','Circ'], struct.unpack('<9Q', b[4:76])))
    off = 76+16*h['SG']+40*h['Sph']+64*h['Cyl']+56*h['Box']+32*h['Comp']
    r = np.array(np.memmap(path, dtype=REC, mode='r', offset=off, shape=(h['Rec'],)))
    fl = io_nes._neuron_flats(np.memmap(path, dtype='u1', mode='r'), off + 72 * h['Rec'], h); c2n = {}
    for i, n in enumerate(fl):
        for k in ('soma', 'dend', 'axon'):
            for cid in n[k]: c2n[int(cid)] = i
    cnt = {}
    for s, d, t in zip(r['Src'], r['Dst'], r['NT']): k = (c2n[int(s)], c2n[int(d)], FILE_NT[int(t)]); cnt[k] = cnt.get(k, 0) + 1
    ref = {k: sum(x[2] for x in v) for k, v in C.items()}
    return dict(equal=cnt == ref, n_keys_file=len(cnt), n_keys_conn=len(ref), file_W_by_type={FILE_NT[t]: {str(k): int(v) for k, v in zip(*np.unique(np.round(r['W'][r['NT'] == t], 4), return_counts=True))} for t in (0, 1, 2)})
def load(name):
    sc = NES.Simulation.Configuration(); sc.Name = 'r1v-%s' % name; sc.Seed = 0; s = c.CreateSimulation(sc)
    s.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); t0 = time.time(); r = s.ModelLoad(name, TimeOut_s=1800); return s, str(r), round(time.time() - t0, 1)

c = L.connect(port)
for seed, X in sorted(run['seeds'].items()):
    nm = X['name']; T = V['seeds'][nm] = {}
    try:
        gname = os.path.basename(X['model_grown']); wname = os.path.basename(X['model_w1'])
        s0, r0, t0 = load(gname); C0 = conn(s0); T['grown_load'] = dict(resp=r0, s=t0, weights={t: wstats(C0, t) for t in ('AMPA', 'GABA', 'NMDA')}, mapping=same_counts(X['model_grown'], C0))
        gaba = [(k, sum(x[1] for x in v)) for k, v in C0.items() if k[2] == 'GABA']
        resp = s0.BatchSetPrePostStrength([k[0] for k, g in gaba], [k[1] for k, g in gaba], [g for k, g in gaba], 'GABA'); C1 = conn(s0)
        T['live_route'] = dict(route='BatchSetPrePostStrength(GABA pairs, g_peak_sum, Neurotransmitter=GABA) on the reloaded grown model [R0 check i]', n_pairs=len(gaba), response=str(resp),
                               gaba_after=wstats(C1, 'GABA'), ampa_unchanged=all(C1[k] == v for k, v in C0.items() if k[2] == 'AMPA'), nmda_unchanged=all(C1[k] == v for k, v in C0.items() if k[2] == 'NMDA'))
        T['live_route']['ok'] = "'StatusCode': 0" in str(resp) and set(T['live_route']['gaba_after']['values']) == {'1.0'} and T['live_route']['ampa_unchanged'] and T['live_route']['nmda_unchanged']
        s2, r2, t2 = load(wname); C2 = conn(s2)
        rb = dict(resp=r2, s=t2, gaba=wstats(C2, 'GABA'), ampa_unchanged=all(C2.get(k) == v for k, v in C0.items() if k[2] == 'AMPA'),
                  nmda_unchanged=all(C2.get(k) == v for k, v in C0.items() if k[2] == 'NMDA'),
                  gaba_gpeak_unchanged=all(abs(sum(x[1] for x in C2[k]) - sum(x[1] for x in v)) < 1e-4 for k, v in C0.items() if k[2] == 'GABA'),
                  same_keys=set(C2) == set(C0), mapping=same_counts(X['model_w1'], C2))
        rb['ok'] = set(rb['gaba']['values']) == {'1.0'} and rb['ampa_unchanged'] and rb['nmda_unchanged'] and rb['gaba_gpeak_unchanged'] and rb['same_keys'] and rb['mapping']['equal']
        T['w1_readback'] = rb; X['w1_readback'] = rb; X['live_route'] = T['live_route']; X['mapping_check_grown'] = T['grown_load']['mapping']; X['weights_grown'] = T['grown_load']['weights']
        X['readback_note'] = 'replaced by r1_verify.py (1-based connectome type codes); original values in %s' % os.path.basename(src)
        log(nm, 'live ok', T['live_route']['ok'], 'w1 readback ok', rb['ok'], 'loads', t0, t2)
    except Exception as e:
        T['error'] = repr(e); log(nm, 'ERROR', repr(e))
    json.dump(V, open(OUTV, 'w'), indent=1, default=str)
run['verify'] = os.path.basename(OUTV); json.dump(run, open(OUTF, 'w'), indent=1, default=str); log('OUT', OUTV, OUTF)
