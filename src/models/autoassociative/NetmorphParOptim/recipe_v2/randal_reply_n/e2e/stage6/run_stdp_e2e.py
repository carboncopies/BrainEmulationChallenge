#!/usr/bin/env python3
"""e2e copy of stdp_lif/run_stdp.py (protocol unchanged). Parameters by env: E2E_PORT (API port of the instance holding the model),
E2E_MDIR (that instance's Models dir), E2E_MODEL (saved NES model name), E2E_PATTERNS (json: {KEY: {PA|PR: {patterns: [...]}}}), E2E_OUT (raw dir).
Original docstring follows.
stdp_lif runner (PREREGISTRATION_stdp.md). OWN instance only (API 8600 / NES 8602, nes-linefix build, patched client).
usage: run_stdp.py KEY NARM PSET PROTO
  KEY   s66666 | s77777            (grown E4 models)
  NARM  U (uniform build neuron params) | V (per-cell distribution, NEURON_PARAM_DISTRIBUTION.md; patched model COPY)
  PSET  PA (allocated dense 8-cell patterns) | PR (random 8-cell patterns)   (offline_patterns.json)
  PROTO S (LIFtest: one simultaneous forced volley per presentation) | D (doublet: each cell forced at t and t+3 ms)
Sim 1 (train): STDP on, LIFtest schedule (T 80 s, Dt 1 ms, 70 ms volleys, 4 per batch, 50% cue batches interleaved).
Sim 2 (test): fresh load (same copy), STDP off, every AMPA pair whose weight moved is set to the learned weight
(transfer of the STDP result, no designed values), Dt 0.1 ms, cue tests 3 s apart. Both sims deleted in finally."""
import sys, os, json, time, shutil, zlib, numpy as np
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_lif/'   # neuron_dist / modelfile imports only
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm'); sys.path.insert(0, HERE)
import run_exp as X
X.PORT = int(os.environ['E2E_PORT'])
O, L, NES = X.O, X.L, X.NES
from modelfile import neurons, NDT
import neuron_dist as ND
MDIR = os.environ['E2E_MDIR'].rstrip('/') + '/'
NP, N = 96, 116
PYR_IDS = [int(x) for x in os.environ['E2E_PYR'].split(',')]   # e2e: pyramidal NES ids (two-region layout puts interneurons first)
assert len(PYR_IDS) == NP
T_TRAIN = 80000.0; STIM = 70.0; REP = 4; T0 = 20.0; SP = 3000.0

def train_schedule(pats, proto):
    npat = len(pats); stim = [i * STIM for i in range(npat * REP)]
    bdur = STIM * npat * REP; bint = bdur + 100.0; rint = 2 * bint; reps = int(T_TRAIN // rint)
    cues = [sorted(P)[:4] for P in pats]; tl = []; ev = []
    for r in range(reps):
        for s, ts in enumerate(stim):
            p = s % npat; t = T0 + ts + rint * r
            tl += [(t, c) for c in pats[p]]
            if proto == 'D': tl += [(t + 3.0, c) for c in pats[p]]
            ev.append(dict(kind='train', p=p, t=t, rep=r))
            tc = t + bint; tl += [(tc, c) for c in cues[p]]; ev.append(dict(kind='cue50', p=p, t=tc, rep=r, cue=cues[p]))
    return sorted(tl), sorted(ev, key=lambda e: e['t']), T0 + reps * rint + 200.0

def cue_lin(t, cells):
    cells = sorted(cells); m = len(cells)
    return [(t + (1.5 * i / (m - 1) if m > 1 else 0.0), c) for i, c in enumerate(cells)]

def test_events(pats, key):
    rs = np.random.RandomState(zlib.crc32(('stdp_lif-test-' + key).encode()) & 0x7fffffff); ev = []
    allp = set(c for P in pats for c in P); outside = [c for c in PYR_IDS if c not in allp]   # e2e: pyramidal ids from the dump
    for p, P in enumerate(pats):
        P = sorted(P); ev.append(dict(kind='full', p=p, cue=P)); ev.append(dict(kind='lif50', p=p, cue=P[:4]))
        for kind, size, n in (('p75', 6, 4), ('p50', 4, 4), ('p25', 2, 4), ('p1', 1, 2)):
            seen = set()
            while len([e for e in ev if e['p'] == p and e['kind'] == kind]) < n:
                s = tuple(sorted(int(x) for x in rs.choice(P, size, replace=False)))
                if s in seen or (kind == 'p50' and list(s) == P[:4]): continue
                seen.add(s); ev.append(dict(kind=kind, p=p, cue=list(s)))
    for _ in range(4): ev.append(dict(kind='unrel', p=-1, cue=sorted(int(x) for x in rs.choice(outside, 4, replace=False))))
    for _ in range(4): ev.append(dict(kind='blank', p=-1, cue=[]))
    order = rs.permutation(len(ev)); ev = [ev[i] for i in order]
    for i, e in enumerate(ev): e['t'] = T0 + i * SP; e['cues'] = cue_lin(e['t'], e['cue'])
    return ev, T0 + len(ev) * SP

def patch_copy(src, dst, key):
    shutil.copyfile(src, dst); vals = ND.draw(key)
    h, roff, nl = neurons(dst, N); mm = np.memmap(dst, dtype='u1', mode='r+')
    for k, n_ in enumerate(nl[:NP]):
        v = np.ndarray(shape=(1,), dtype=NDT, buffer=mm, offset=n_['off'])
        for f, arr in vals.items(): v[f] = arr[k]
    mm.flush(); del mm
    _, _, nl2 = neurons(dst, N); _, _, nl0 = neurons(src, N)
    for k in range(N):
        for f in NDT.names:
            if f == 'hdr': continue
            if k < NP and f in vals: assert abs(float(nl2[k]['rec'][f]) - float(vals[f][k])) < 1e-3, (k, f)
            else: assert np.array_equal(nl2[k]['rec'][f], nl0[k]['rec'][f]), (k, f)
    return {f: [round(float(x), 4) for x in a] for f, a in vals.items()}

def weights(sim):
    c = X.read_conn(sim); return {k: v for k, v in c[1].items()}   # AMPA: (pre,post) -> (weight, gpeaksum)

def new_sim(client, name, model, stdp):
    cf = NES.Simulation.Configuration(); cf.Name = name; cf.Seed = 0
    sim = client.CreateSimulation(cf); assert sim.ID >= 0
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=bool(stdp))
    sim.ModelLoad(model); n = len(sim.GetSomaPositions().get('SomaCenters', [])); assert n == N, n
    return sim

def spikes_of(sim):
    sp = sim.GetSpikeTimes()['SpikeTimes']; return {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}

def main():
    key, narm, pset, proto = sys.argv[1:5]
    assert narm in ('U',) and pset in ('PA', 'PR') and proto in ('S', 'D')   # e2e: uniform neurons only
    tag = '%s_%s_%s_%s' % (key, narm, pset, proto); outp = os.path.join(os.environ['E2E_OUT'], 'raw_%s.json' % tag); assert not os.path.exists(outp)
    t_start = time.time(); pats = json.load(open(os.environ['E2E_PATTERNS']))[key][pset]['patterns']
    orig = os.environ['E2E_MODEL']; model = orig; out = dict(tag=tag, key=key, narm=narm, pset=pset, proto=proto, patterns=pats)
    if narm == 'V':
        model = 'sl-%s-%d' % (tag, int(time.time())); out['neuron_params'] = patch_copy(MDIR + orig, MDIR + model, key); print('patched copy', model, flush=True)
    client = X.connect()
    try:
        # ---- sim 1: training with STDP on (LIFtest schedule)
        tl, tev, trun = train_schedule(pats, proto); out.update(train_events=tev, train_run_ms=trun)
        sim = new_sim(client, 'sl-tr-' + tag, model, True); sid = sim.ID; print('train sim', sid, flush=True)
        try:
            w0 = weights(sim); out['n_ampa'] = len(w0); out['w0_values'] = sorted(set(round(w, 4) for w, g in w0.values()))
            r = sim.SetSpecificAPTimes([(float(t), int(c)) for t, c in tl]); assert r.get('StatusCode', 1) == 0, r
            sim.RecordAll(1.0); sim.RunAndWait(Runtime_ms=trun, Dt_ms=1.0, timeout_s=14400.0)
            out['train_spikes'] = spikes_of(sim); w1 = weights(sim)
        finally:
            try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
            except Exception as e: print('DELETE FAILED', sid, e, flush=True)
        moved = [(a, b, w1[(a, b)][0], w1[(a, b)][1], w0[(a, b)][0]) for (a, b) in w1 if abs(w1[(a, b)][0] - w0[(a, b)][0]) > 1e-4]
        out['learned'] = [[a, b, round(w, 6), round(g, 5), round(wz, 6)] for a, b, w, g, wz in moved]
        out['n_decreased'] = sum(1 for a, b, w, g, wz in moved if w < wz)
        print('learned pairs moved', len(moved), 'decreased', out['n_decreased'], flush=True)
        # ---- sim 2: test with STDP off, learned weights transferred
        ev, run_ms = test_events(pats, key); out.update(events=ev, run_ms=run_ms)
        plist = [(a, b, round(min(w, 1.0) * g, 6), g) for a, b, w, g, wz in moved if g > 0]
        sim = new_sim(client, 'sl-te-' + tag, model, False); sid = sim.ID; print('test sim', sid, flush=True)
        try:
            c0 = X.read_conn(sim)
            if plist: X.batch(sim, [(a, b, cond) for a, b, cond, g in plist], 'AMPA')   # AMPA only; NMDA/GABA untouched
            c1 = X.read_conn(sim); want = {(a, b): w for a, b, w, g, wz in moved}
            badA = [k for k, (w, g) in c1[1].items() if abs(w - want.get(k, c0[1][k][0])) > 2e-4]
            badO = [k for t in (2, 3) for k, v in c1[t].items() if abs(v[0] - c0[t][k][0]) > 1e-6]
            out['program'] = dict(n_set=len(plist), ampa_mismatch=len(badA), nmda_gaba_changed=len(badO))
            assert not badA and not badO, (badA[:5], badO[:5])
            sim.SetSTDP(_DoSTDP=False)
            cues = sorted((float(t), int(c)) for e in ev for t, c in e['cues'])
            r = sim.SetSpecificAPTimes(cues); assert r.get('StatusCode', 1) == 0, r
            sim.RecordAll(1.0); sim.RunAndWait(Runtime_ms=float(run_ms), Dt_ms=0.1, timeout_s=14400.0)
            out['spikes'] = spikes_of(sim)
        finally:
            try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
            except Exception as e: print('DELETE FAILED', sid, e, flush=True)
    finally:
        if model != orig and os.path.exists(MDIR + model): os.remove(MDIR + model); print('removed copy', model, flush=True)
    out['wall_s'] = time.time() - t_start
    json.dump(out, open(outp, 'w'), separators=(',', ':'), default=float)
    print('done', tag, 'wall', round(out['wall_s']), flush=True)

if __name__ == '__main__': main()
