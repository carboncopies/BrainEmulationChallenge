"""A3 smoke test (stack a3, 2026-12-20: NES 8d24c16a3, API 8c0cd092c, PythonClient 55dd018); copy of a2_stack/smoke/smoke.py.
Changes from a2: nes_lib/model_delays of a3_stack, model header read by version (v1 = NESM header), names a3smoke-*, user and paths recorded.
1) grow: Netmorph XOR reservoir (Randal's nesvbp-xor-res-sep-targets) -> LIFC -> ModelSave -> read OnsetDelay_ms of every receptor (expect 1.1).
2) api: NetmorphLIFCReceptors with set distances/velocities; delay read from the saved model AND from spike latency vs stamped receptors of equal delay.
Usage: smoke.py <port> grow|api"""
import sys, os, json, time, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); sys.path.insert(0, os.path.join(os.path.dirname(H), 'tools'))
import nes_lib as L
import BrainGenix.NES as NES
port, what = int(sys.argv[1]), sys.argv[2]
c = L.connect(port); user = getattr(getattr(c, 'Configuration', None), 'Username', '?')
stamp = time.strftime('%Y%m%d-%H%M%S')
def find_model(name):
    for _ in range(60):
        hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name) + glob.glob('/var/lib/BrainGenix/NES/*/*/Models/' + name)
        if hits: return hits[0]
        time.sleep(1)
    raise SystemExit('saved model %s not found under /var/lib/BrainGenix/NES' % name)
def delays(path, tag):
    out = os.path.join(H, 'runs', tag + '_delays.json')
    subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(H), 'tools', 'model_delays.py'), path, out], check=True, stdout=subprocess.DEVNULL)
    return json.load(open(out))
import model_file as MF
res = dict(port=port, what=what, stamp=stamp, user=user, client=NES.__file__)
if what == 'grow':
    sc = NES.Simulation.Configuration(); sc.Name = 'a3smoke-grow-' + stamp; sc.Seed = 0; sim = c.CreateSimulation(sc)
    model = open(os.path.join(H, 'nesvbp-xor-res-sep-targets')).read()
    t0 = time.time(); r = sim.Netmorph_RunAndWait(model, _NeuronClass='LIFC'); res['grow_wall_s'] = time.time() - t0
    res['netmorph_response'] = {k: v for k, v in r.items() if k != 'NetmorphOutputFiles'} if isinstance(r, dict) else str(r)
    name = 'a3smoke-grow-' + stamp; res['modelsave'] = str(sim.ModelSave(name)); res['model_path'] = find_model(name)
    res['delays'] = delays(res['model_path'], 'grow')
else:
    CELL = dict(Vrest=-70, Vreset=-55, Vth=-50, R_MOhm=10.0, C_pF=20.0, tref=1.0); KIN = dict(E=0.0, rise=0.05, decay=0.2)
    sc = NES.Simulation.Configuration(); sc.Name = 'a3smoke-api-' + stamp; sc.Seed = 0; sim = c.CreateSimulation(sc)
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetSTDP(_DoSTDP=False)
    B = L.Builder(sim, CELL)
    # (kind, hillock_um, velocity_mps, syn_delay_ms, expected_ms); stamped rows use expected as OnsetDelay
    T = [('netmorph', 100.0, 1.0, 1.0, 1.1), ('stamped', None, None, None, 1.1),
         ('netmorph', 1000.0, 4.0, 0.0, 0.25), ('stamped', None, None, None, 0.25),
         ('netmorph', 2000.0, 0.5, 0.0, 4.0), ('stamped', None, None, None, 4.0),
         ('netmorph', 0.0, 4.0, 0.25, 0.25)]
    src, tgt, info = [], [], []
    for i, (k, hd, v, sd, e) in enumerate(T):
        s = B.neuron('src%d' % i, [0, 40 * i, 0]); t = B.neuron('tgt%d' % i, [100, 40 * i, 0]); src.append(s); tgt.append(t)
        x = B.nm_receptor(s, t, 200.0, hd, v, sd, KIN) if k == 'netmorph' else B.receptor(s, t, 200.0, e, KIN)
        x['expected_delay_ms'] = e; info.append(x)
    sim.RecordAll(-1); T_IN = 10.0
    sim.SetSpecificAPTimes([[T_IN, s['id']] for s in src]); sim.RunFor(30.0, 0.01); L.wait_idle(sim)
    sp = sim.GetSpikeTimes()['SpikeTimes'] or {}
    def first(n):
        ts = sp.get(str(n['id']), []); ts = ts.get('tSpike_ms', []) if isinstance(ts, dict) else ts; return [float(x) for x in ts]
    for i, x in enumerate(info):
        x['tgt_spikes'] = first(tgt[i]); x['latency_ms'] = (x['tgt_spikes'][0] - T_IN) if x['tgt_spikes'] else None
    name = 'a3smoke-api-' + stamp; res['modelsave'] = str(sim.ModelSave(name)); res['model_path'] = find_model(name)
    import numpy as np
    d = delays(res['model_path'], 'api')
    from model_delays import REC  # noqa (re-read per receptor, in ID order = creation order)
    import struct
    h, off, res['file_version'] = MF.layout(res['model_path'])
    r = np.memmap(res['model_path'], dtype=REC, mode='r', offset=off, shape=(h['Rec'],))
    for i, x in enumerate(info): x['saved_OnsetDelay_ms'] = float(r['Delay'][i])
    res['receptors'] = info
json.dump(res, open(os.path.join(H, 'runs', '%s_%s.json' % (what, stamp)), 'w'), indent=1)
print(json.dumps(res, indent=1)[:4000])
