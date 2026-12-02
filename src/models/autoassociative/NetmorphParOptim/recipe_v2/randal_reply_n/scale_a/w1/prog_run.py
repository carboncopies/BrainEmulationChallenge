#!/usr/bin/env python3
"""weights-only recall test. usage: prog_run.py MODELKEY K   (port 8800). Programs member-pair AMPA conductances at the 6.86 nS cap (rule in WEIGHTS_PREREG.md), STDP off, runs cue tests."""
import sys, os, json, time, zlib, numpy as np
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm')
import run_exp as X
X.PORT = 8800
NES = X.NES
CAP = 6.86; ICAP = 49.5; T0 = 20.0; SP = 3000.0
key, K = sys.argv[1], int(sys.argv[2])
S = json.load(open(RN + 'scale_a/w1/sets.json'))[key]; PYR = S['pyr']; pats = [s['members'] for s in S['sets'][str(K)]]
MODE = os.environ.get('W1_CAPMODE', 'total'); outp = RN + 'scale_a/w1/raw/raw_%s_K%d%s.json' % (key, K, '' if MODE == 'total' else '_' + MODE); os.makedirs(os.path.dirname(outp), exist_ok=True); assert not os.path.exists(outp)
def cue_lin(t, cells):
    cells = sorted(cells); m = len(cells); return [(t + (1.5 * i / (m - 1) if m > 1 else 0.0), c) for i, c in enumerate(cells)]
def test_events():
    rs = np.random.RandomState(zlib.crc32(('w1-' + key + str(K)).encode()) & 0x7fffffff); ev = []
    allp = set(c for P in pats for c in P); outside = [c for c in PYR if c not in allp]
    sizes = dict(p75=(6 if K == 8 else 5), p50=(4 if K == 8 else 3), p25=2, p1=1)
    for p, P in enumerate(pats):
        P = sorted(P); ev.append(dict(kind='full', p=p, cue=P))
        for kind, n in (('p75', 4), ('p50', 4), ('p25', 4), ('p1', 2)):
            seen = set()
            while len(seen) < n:
                s = tuple(sorted(int(x) for x in rs.choice(P, sizes[kind], replace=False)))
                if s in seen: continue
                seen.add(s); ev.append(dict(kind=kind, p=p, cue=list(s)))
    for _ in range(4): ev.append(dict(kind='unrel', p=-1, cue=sorted(int(x) for x in rs.choice(outside, 4, replace=False))))
    for _ in range(4): ev.append(dict(kind='blank', p=-1, cue=[]))
    ev = [ev[i] for i in rs.permutation(len(ev))]
    for i, e in enumerate(ev): e['t'] = T0 + i * SP; e['cues'] = cue_lin(e['t'], e['cue'])
    return ev, T0 + len(ev) * SP
t_start = time.time(); client = X.connect(); out = dict(key=key, K=K, patterns=pats)
cf = NES.Simulation.Configuration(); cf.Name = 'w1-%s-K%d' % (key, K); cf.Seed = 0
sim = client.CreateSimulation(cf); assert sim.ID >= 0; sid = sim.ID
try:
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
    sim.ModelLoad('e2e-%s-0000' % key); assert len(sim.GetSomaPositions().get('SomaCenters', [])) == 116
    c0 = X.read_conn(sim); A0 = c0[1]                                  # AMPA (pre,post) -> (w, g_peak_sum)
    pyr = set(PYR); inp = {c: 0.0 for c in PYR}
    for (a, b), (w, g) in A0.items():
        if a in pyr and b in pyr: inp[b] += w * g
    members = {c: i for i, P in enumerate(pats) for c in P}
    target = {}
    for P in pats:
        for b in P:
            pre = [a for a in P if a != b and (a, b) in A0 and A0[(a, b)][1] > 0]
            prog = CAP * len(pre); bg = inp[b] - sum(A0[(a, b)][0] * A0[(a, b)][1] for a in pre)
            scale = (min(1.0, max(0.0, (ICAP - bg)) / prog) if MODE == 'total' else min(1.0, ICAP / prog)) if prog > 0 else 1.0
            for a in pre: target[(a, b)] = CAP * scale
    plist = [(a, b, round(v, 6)) for (a, b), v in target.items()]; out['n_programmed'] = len(plist); out['targets'] = [[a, b, v] for a, b, v in plist]
    out['member_input_nS'] = {str(b): round(sum(v for (a, bb), v in target.items() if bb == b) + 0.0, 2) for b in members}
    X.batch(sim, plist, 'AMPA')
    c1 = X.read_conn(sim); want = {(a, b): v for a, b, v in plist}
    bad = [k for k, (w, g) in c1[1].items() if abs(w * g - want[k]) > 2e-3] if False else [k for k in want if abs(c1[1][k][0] * c1[1][k][1] - want[k]) > 2e-3]
    badO = [k for t in (2, 3) for k, v in c1[t].items() if k not in want and abs(v[0] - c0[t][k][0]) > 1e-6]   # NMDA/GABA of unprogrammed pairs unchanged
    badBg = [k for k, (w, g) in c1[1].items() if k not in want and abs(w - A0[k][0]) > 2e-4]
    out['verify'] = dict(prog_mismatch=len(bad), bg_changed=len(badBg), nmda_gaba_changed_unprogrammed=len(badO)); assert not bad and not badBg, (bad[:3], badBg[:3])
    tot = {c: sum(c1[1][(a, c)][0] * c1[1][(a, c)][1] for a in PYR if (a, c) in c1[1]) for c in PYR}; out['max_pyr_input_nS'] = round(max(tot.values()), 1); out['max_member_input_nS'] = round(max(tot[c] for c in members), 1)
    ev, run_ms = test_events(); out.update(events=ev, run_ms=run_ms)
    r = sim.SetSpecificAPTimes(sorted((float(t), int(c)) for e in ev for t, c in e['cues'])); assert r.get('StatusCode', 1) == 0, r
    sim.RecordAll(1.0); sim.RunAndWait(Runtime_ms=float(run_ms), Dt_ms=0.1, timeout_s=3600.0)
    sp = sim.GetSpikeTimes()['SpikeTimes']; out['spikes'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}
finally:
    try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
    except Exception as e: print('DELETE FAILED', sid, e, flush=True)
out['wall_s'] = time.time() - t_start; json.dump(out, open(outp, 'w'), separators=(',', ':'), default=float); print('done', key, K, round(out['wall_s']), 'n_prog', out['n_programmed'], out['verify'], 'max member input', out['max_member_input_nS'], flush=True)
