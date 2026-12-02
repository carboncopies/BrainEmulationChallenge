#!/usr/bin/env python3
"""NES recall test for a K-cell memory (K40_PREREG.md). usage: k40_run.py NAME K PORT. One sim at a time per instance."""
import sys, os, json, time, zlib, numpy as np
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm')
import run_exp as X
name, K, port = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); X.PORT = port; NES = X.NES
CAP = 6.86; ICAP = 49.5; T0 = 20.0; SP = 3000.0
S = json.load(open(RN + 'scale_a/k40/sets_k40.json'))[name]; PYR = S['pyr']; P = S['sets'][str(K)]
outp = RN + 'scale_a/k40/raw/raw_%s_K%d.json' % (name, K); os.makedirs(os.path.dirname(outp), exist_ok=True); assert not os.path.exists(outp)
def cue_lin(t, cells):
    cells = sorted(cells); m = len(cells); return [(t + (1.5 * i / (m - 1) if m > 1 else 0.0), c) for i, c in enumerate(cells)]
rs = np.random.RandomState(zlib.crc32(('k40-' + name + str(K)).encode()) & 0x7fffffff); ev = []; Ps = sorted(P); outside = [c for c in PYR if c not in set(P)]
ev.append(dict(kind='full', p=0, cue=Ps))
for kind, size, n in (('p75', int(round(.75 * K)), 4), ('p50', int(round(.5 * K)), 4), ('p25', int(round(.25 * K)), 4), ('p1', 1, 2)):
    for _ in range(n): ev.append(dict(kind=kind, p=0, cue=sorted(int(x) for x in rs.choice(Ps, size, replace=False))))
for _ in range(4): ev.append(dict(kind='unrel', p=-1, cue=sorted(int(x) for x in rs.choice(outside, int(round(.2 * K)), replace=False))))
for _ in range(4): ev.append(dict(kind='blank', p=-1, cue=[]))
ev = [ev[i] for i in rs.permutation(len(ev))]
for i, e in enumerate(ev): e['t'] = T0 + i * SP; e['cues'] = cue_lin(e['t'], e['cue'])
run_ms = T0 + len(ev) * SP
t_start = time.time(); client = X.connect(); out = dict(name=name, K=K, members=P, events=ev, run_ms=run_ms)
cf = NES.Simulation.Configuration(); cf.Name = 'k40-%s-K%d' % (name, K); cf.Seed = 0
sim = client.CreateSimulation(cf); assert sim.ID >= 0; sid = sim.ID
try:
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
    sim.ModelLoad('k40-%s-0000' % name); nn = len(sim.GetSomaPositions().get('SomaCenters', [])); assert nn == S['N'], nn
    c0 = X.read_conn(sim); A0 = c0[1]; mem = set(P); target = {}
    for b in P:
        pre = [a for a in P if a != b and (a, b) in A0 and A0[(a, b)][1] > 0]
        for a in pre: target[(a, b)] = min(CAP, ICAP / len(pre))
    plist = [(a, b, round(v, 6)) for (a, b), v in target.items()]; out['n_programmed'] = len(plist); out['indeg'] = {str(b): sum(1 for (a, bb) in target if bb == b) for b in P}
    out['programmed_input_max'] = round(max(sum(v for (a, bb), v in target.items() if bb == b) for b in P), 2)
    X.batch(sim, plist, 'AMPA'); c1 = X.read_conn(sim); want = {(a, b): v for a, b, v in plist}
    bad = [k for k in want if abs(c1[1][k][0] * c1[1][k][1] - want[k]) > 2e-3]
    badBg = [k for k, (w, g) in c1[1].items() if k not in want and abs(w - A0[k][0]) > 2e-4]
    badO = [k for t in (2, 3) for k, v in c1[t].items() if k not in want and abs(v[0] - c0[t][k][0]) > 1e-6]
    out['verify'] = dict(prog_mismatch=len(bad), bg_changed=len(badBg), nmda_gaba_changed=len(badO)); assert not bad and not badBg, (bad[:3], badBg[:3])
    r = sim.SetSpecificAPTimes(sorted((float(t), int(c)) for e in ev for t, c in e['cues'])); assert r.get('StatusCode', 1) == 0, r
    sim.RecordAll(1.0); sim.RunAndWait(Runtime_ms=float(run_ms), Dt_ms=0.1, timeout_s=3600.0)
    sp = sim.GetSpikeTimes()['SpikeTimes']; out['spikes'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}
finally:
    try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
    except Exception as e: print('DELETE FAILED', sid, e, flush=True)
out['wall_s'] = time.time() - t_start; json.dump(out, open(outp, 'w'), separators=(',', ':'), default=float); print('done', name, K, round(out['wall_s']), out['n_programmed'], out['verify'], flush=True)
