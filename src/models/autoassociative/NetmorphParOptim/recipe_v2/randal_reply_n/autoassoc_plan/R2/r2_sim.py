"""Run one R2 simulation from a job spec (JSON). Usage: r2_sim.py <port> <spec.json>  -> writes spec['out'] (raw spikes + audit).
Spec: name, model (NES model name; R1 weight-1 model, loaded by name across users), set: {AMPA|NMDA|GABA: [[pre, post, conductance_nS], ...]},
ap: [[t_ms, cell], ...] forced spikes, run_ms. Weight = conductance / g_peak_sum (R0 check i). Everything not in 'set' must read back unchanged.
Simulation settings (PREREG_R2 1): abstracted functional, precise spike times, STDP off, Dt 0.1 ms, seed 0; ResetMethod and fatigue as built."""
import sys, os, json, time
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a2_stack/smoke')
for k in ('BRAINGENIX_USER', 'BRAINGENIX_PASSWORD'): os.environ.pop(k, None)   # John's saved login only
import nes_lib as L
import BrainGenix.NES as NES
CT = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}
port, spec = int(sys.argv[1]), json.load(open(sys.argv[2])); out_path = spec['out']; assert not os.path.exists(out_path), out_path
def log(*a): print(time.strftime('%H:%M:%S'), spec['name'], *a, flush=True)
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
    J = find_conn(sim.GetConnectome(TimeOut_s=900)); out = {}
    for pre, (tg, ty, w, g, n) in enumerate(zip(J['ConnectionTargets'], J['ConnectionTypes'], J['ConnectionWeights'], J['ConnectionGPeakSum'], J['NumReceptors'])):
        for a, b, cw, cg, cn in zip(tg, ty, w, g, n): out.setdefault((pre, int(a), CT[int(b)]), []).append((float(cw), float(cg), int(cn)))
    return out
O = dict(name=spec['name'], spec=os.path.abspath(sys.argv[2]), model=spec['model'], port=port, t0=time.time())
c = L.connect(port); sc = NES.Simulation.Configuration(); sc.Name = 'r2-' + spec['name']; sc.Seed = 0; sim = c.CreateSimulation(sc); O['sim_id'] = sim.ID
try:
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
    t = time.time(); O['load_resp'] = str(sim.ModelLoad(spec['model'], TimeOut_s=1800)); O['load_s'] = round(time.time() - t, 1)
    C0 = conn(sim); O['n_groups'] = len(C0)
    sent = {}
    for nt, rows in spec['set'].items():
        if not rows: continue
        r = sim.BatchSetPrePostStrength([int(x[0]) for x in rows], [int(x[1]) for x in rows], [float(x[2]) for x in rows], nt)
        O.setdefault('set_resp', {})[nt] = str(r); assert "'StatusCode': 0" in str(r), (nt, r)
        for a, b, g in rows: sent[(int(a), int(b), nt)] = float(g)
    C1 = conn(sim); bad = []; changed = []
    for k, v in C0.items():
        if k in sent:
            gs = sum(x[1] for x in v); want = sent[k] / gs if gs > 0 else 0.0
            if any(abs(x[0] - want) > 1e-4 for x in C1[k]): bad.append([k, want, C1[k]])
        elif C1.get(k) != v: changed.append([k, v, C1.get(k)])
    missing = [k for k in sent if k not in C0]
    O['audit'] = dict(n_sent=len(sent), mismatch=len(bad), unsent_changed=len(changed), sent_not_present=len(missing), examples=(bad + changed)[:5],
                      weights_after={nt: sorted({round(x[0], 4) for k, v in C1.items() if k[2] == nt for x in v})[:12] for nt in ('AMPA', 'GABA', 'NMDA')})
    log('audit', json.dumps({k: v for k, v in O['audit'].items() if k != 'examples'}))
    assert not bad and not changed and not missing, O['audit']
    sim.SetSTDP(_DoSTDP=False)
    r = sim.SetSpecificAPTimes(sorted([float(t), int(cc)] for t, cc in spec['ap'])); assert r.get('StatusCode', 1) == 0, r
    sim.RecordAll(1.0); t = time.time(); sim.RunFor(float(spec['run_ms']), 0.1); time.sleep(2)
    while sim.GetStatus()['IsSimulating']: time.sleep(5)
    st = sim.GetStatus(); O['run_s'] = round(time.time() - t, 1); O['sim_time_ms'] = st.get('InSimulationTime_ms'); assert st['StatusCode'] == 0 and st['InSimulationTime_ms'] >= spec['run_ms'] - 1, st
    sp = sim.GetSpikeTimes()['SpikeTimes']; O['spikes'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}
    log('run_s', O['run_s'], 'sim_ms', O['sim_time_ms'], 'spikes', sum(len(v) for v in O['spikes'].values()))
finally:
    try: O['delete'] = str(sim.DeleteResidentByID())
    except Exception as e: O['delete'] = 'FAILED %r' % e
O['wall_s'] = round(time.time() - O['t0'], 1); json.dump(O, open(out_path, 'w'), separators=(',', ':'), default=str); log('done wall', O['wall_s'])
