#!/usr/bin/env python3
"""stdp_enc bias runner (PREREG_bias.md). usage: bias_run.py BUILD(S|L) COND [COND...]  own instances only (S API 8200, L API 8210)."""
import sys, os, json, time, zlib, numpy as np
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE = RN + 'stdp_enc/'
sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm')
sys.path.insert(0, RN + 'std_nes')
import run_exp as X
import std_run as SR; SR.add_route()   # client route-set checksum only; Simulation/SetSTD is NEVER sent
build = sys.argv[1]; X.PORT = dict(S=8200, L=8210)[build]
NES = X.NES; N = 155; PYR = list(range(27, 155)); NV = 40; INT = 150.0; T0 = 20.0; MODEL = 'ovg3-V2T140-0000'
CONDS = dict(C1=dict(dt=1.0), C2=dict(dt=0.1), C3=dict(dt=1.0), C4=dict(dt=1.0), C5=dict(dt=1.0), C6=dict(dt=0.1), C7=dict(dt=1.0), C8=dict(dt=1.0), R1=dict(dt=0.1), R2=dict(dt=0.1), R3=dict(dt=0.1), D1=dict(dt=0.1))

def cellset(cond=''):
    rs = np.random.RandomState(zlib.crc32(b'stdp_enc-bias') & 0x7fffffff)
    if cond == 'R3': rs = np.random.RandomState(zlib.crc32(b'stdp_enc-bias-100') & 0x7fffffff); return sorted(int(x) for x in rs.choice(PYR, 100, replace=False))
    return sorted(int(x) for x in rs.choice(PYR, NV, replace=False))

def schedule(cond, S):
    rs = np.random.RandomState(zlib.crc32(('stdp_enc-bias-sched-' + cond).encode()) & 0x7fffffff); tl = []
    for v in range(3 if cond == 'D1' else NV):
        t = T0 + INT * v
        if cond in ('C1', 'C2'): tl += [(t, c) for c in S]
        elif cond == 'C3': tl += [(t + float(rs.uniform(0, 0.9)), c) for c in S]
        elif cond == 'C4': tl += [(t + i * 1.0, c) for i, c in enumerate(rs.permutation(S))]
        elif cond in ('C5', 'C6'): tl += [(t, c) for c in S] + [(t + 3.0, c) for c in S]
        elif cond == 'C7': tl += [(t + i * 1.0, c) for i, c in enumerate(sorted(S, reverse=True))]
        elif cond in ('R1', 'R3', 'D1'): tl += [(t + i * 0.1, c) for i, c in enumerate(rs.permutation(S))]
        elif cond == 'R2':
            if v % 2 == 0: prev = list(rs.permutation(S)); o = prev
            else: o = prev[::-1]
            tl += [(t + i * 0.1, c) for i, c in enumerate(o)]
        elif cond == 'C8': tl += [(t + i * 0.02, c) for i, c in enumerate(sorted(S, reverse=True))]
    return sorted((float(a), int(b)) for a, b in tl), T0 + INT * (3 if cond == 'D1' else NV) + 300.0

def run(cond, client):
    S = cellset(cond); tl, run_ms = schedule(cond, S); outp = HERE + 'raw/bias_%s_%s.json' % (build, cond); assert not os.path.exists(outp)
    cf = NES.Simulation.Configuration(); cf.Name = 'bias-%s-%s' % (build, cond); cf.Seed = 0
    sim = client.CreateSimulation(cf); assert sim.ID >= 0; sid = sim.ID; t_start = time.time(); out = dict(build=build, cond=cond, cells=S, dt=CONDS[cond]['dt'], run_ms=run_ms, n_forced=len(tl))
    try:
        sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=True)
        sim.ModelLoad(MODEL); n = len(sim.GetSomaPositions().get('SomaCenters', [])); assert n == N, n
        c0 = X.read_conn(sim)[1]; r = sim.SetSpecificAPTimes(tl); assert r.get('StatusCode', 1) == 0, r
        sim.RecordAll(1.0); sim.RunAndWait(Runtime_ms=float(run_ms), Dt_ms=CONDS[cond]['dt'], timeout_s=7200.0)
        c1 = X.read_conn(sim)[1]; sp = sim.GetSpikeTimes()['SpikeTimes']; nsp = {int(k): len(v['tSpike_ms']) for k, v in sp.items() if v['tSpike_ms']}; out['spike_times'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']} if cond == 'D1' else None
    finally:
        try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
        except Exception as e: print('DELETE FAILED', sid, e, flush=True)
    out['pairs'] = [[a, b, c0[(a, b)][0], c1[(a, b)][0], c0[(a, b)][1]] for (a, b) in c0 if a in S and b in S]
    out['outside_moved'] = [[a, b, c0[(a, b)][0], c1[(a, b)][0]] for (a, b) in c0 if not (a in S and b in S) and abs(c1[(a, b)][0] - c0[(a, b)][0]) > 1e-3]
    out['n_decreased_all'] = sum(1 for k in c0 if c1[k][0] < c0[k][0] - 1e-6); out['n_ampa'] = len(c0)
    out['spikes_per_cell'] = nsp; out['nonforced_spiking'] = {k: v for k, v in nsp.items() if k not in S}
    out['expected_per_cell'] = len(tl) // len(S); out['wall_s'] = time.time() - t_start
    json.dump(out, open(outp, 'w'), separators=(',', ':'), default=float); print('done', build, cond, 'pairs', len(out['pairs']), 'wall', round(out['wall_s']), flush=True)

if __name__ == '__main__':
    os.makedirs(HERE + 'raw', exist_ok=True); client = X.connect()
    for c in sys.argv[2:]: run(c, client)
