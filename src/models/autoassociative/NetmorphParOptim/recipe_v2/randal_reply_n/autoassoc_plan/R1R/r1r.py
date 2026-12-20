"""R1R growth (PREREG_R1R.md): R1's config and seeds (H' = H + D_synmax.interneuron.pyramidal 0.40, seeds 63121-63123), grown under John's login.
Same steps as R1/r1.py: 3 Netmorph growths at once on one NES -> completion checks -> ModelSave grown -> live GABA route check
(BatchSetPrePostStrength GABA = g_peak_sum, read back) -> stored w1 model = offline patch of a copy (W = 1 where NT == GABA), reloaded and read back.
Differences from r1.py: client from R1R_PYCLIENT; model files read with the new tester's io_nes (file versions 0 and 1); model names carry the arm;
every saved file must be under /var/lib/BrainGenix/NES/johnjose/.
Usage: r1r.py <arm A|B> <port>  -> <arm>/runs/r1r_<arm>_<stamp>.json"""
import sys, os, json, time, glob, shutil, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
import nes_lib_r1r as L
NES = L.NES
import r1r_io as X
RN = H.split('/randal_reply_n/')[0] + '/randal_reply_n'
arm, port = sys.argv[1], int(sys.argv[2]); SEEDS = [63121, 63122, 63123]
NAME = {63121: 'Hp1', 63122: 'Hp2', 63123: 'Hp3'}; SRC = {63121: 'H1', 63122: 'H2', 63123: 'H3'}; CT = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}
OWNER_DIR = '/var/lib/BrainGenix/NES/johnjose/'
stamp = time.strftime('%Y%m%d-%H%M%S'); D = os.path.join(H, arm); os.makedirs(os.path.join(D, 'runs'), exist_ok=True); os.makedirs(os.path.join(D, 'models'), exist_ok=True)
OUT = os.path.join(D, 'runs', 'r1r_%s_%s.json' % (arm, stamp))
R = dict(arm=arm, stamp=stamp, port=port, prereg='../PREREG_R1R.md', pyclient=os.environ['R1R_PYCLIENT'], seeds={})
def dump(): json.dump(R, open(OUT, 'w'), indent=1, default=str)
def log(*a): print(time.strftime('%H:%M:%S'), arm, *a, flush=True)

def modeltext(seed):
    src = os.path.join(RN, 'combo_h/grow/%s/design/sheets/effective/s0000.netmorph' % SRC[seed]); t = open(src).read()
    old = 'D_synmax.interneuron.pyramidal=0.15;'; assert t.count(old) == 1 and ('randomseed=%d;' % seed) in t
    t2 = t.replace(old, 'D_synmax.interneuron.pyramidal=0.40;')
    r1 = open(os.path.join(H, '..', 'R1', 'models', '%s.netmorph' % NAME[seed])).read(); assert t2 == r1, 'model text differs from R1'
    p = os.path.join(D, 'models', '%s.netmorph' % NAME[seed]); open(p, 'w').write(t2); return t2, src, p, hashlib.sha256(t2.encode()).hexdigest()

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
    J = find_conn(sim.GetConnectome(TimeOut_s=900)); assert J is not None, 'no ConnectionTargets'; out = {}
    for pre, (tg, ty, w, g, n) in enumerate(zip(J['ConnectionTargets'], J['ConnectionTypes'], J['ConnectionWeights'], J['ConnectionGPeakSum'], J['NumReceptors'])):
        for a, b, cw, cg, cn in zip(tg, ty, w, g, n): out.setdefault((pre, int(a), CT.get(int(b), str(b))), []).append((float(cw), float(cg), int(cn)))
    return out, len(J['ConnectionTargets'])
def wstats(C, typ):
    w = np.array([x[0] for k, v in C.items() if k[2] == typ for x in v])
    return dict(n_groups=int(len(w)), values={str(k): int(v) for k, v in zip(*np.unique(np.round(w, 4), return_counts=True))} if len(w) else {})
def model_path(name):
    for _ in range(180):
        hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name)
        if hits and os.path.getsize(hits[0]) > 0: return hits[0]
        time.sleep(1)
    raise RuntimeError('saved model %s not found' % name)
def same_counts(path, C):
    r, off, pre, post, n, fs = X.recs(path); cnt = {}
    for a, b, t in zip(pre, post, r['NT']): k = (int(a), int(b), X.FILE_NT[int(t)]); cnt[k] = cnt.get(k, 0) + 1
    ref = {k: sum(x[2] for x in v) for k, v in C.items()}
    return dict(equal=cnt == ref, n_keys_file=len(cnt), n_keys_conn=len(ref), unmapped=int((pre < 0).sum() + (post < 0).sum()), file_version=fs['version'])

c = L.connect(port); sims = {}
for seed in SEEDS:
    txt, src, mp, tsha = modeltext(seed)
    sc = NES.Simulation.Configuration(); sc.Name = 'r1r-%s-grow-%s-%s' % (arm, NAME[seed], stamp); sc.Seed = 0; sim = c.CreateSimulation(sc)
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
    od, err = sim.Netmorph_Start(txt, _NeuronClass='LIFC')
    R['seeds'][str(seed)] = dict(name=NAME[seed], modeltext=mp, modeltext_sha256=tsha, derived_from=src, netmorph_dir=od, start_err=err, t_start=time.time())
    sims[seed] = sim; log('started', NAME[seed], od, err)
dump()
pending = set(s for s in SEEDS if R['seeds'][str(s)]['start_err'] == 0)
while pending:
    time.sleep(20)
    for seed in sorted(pending):
        pct, st = sims[seed].Netmorph_GetStatus()
        if st in ('Done',) or (isinstance(st, str) and ('Error' in st or 'Fail' in st)):
            R['seeds'][str(seed)].update(status=st, grow_s=round(time.time() - R['seeds'][str(seed)]['t_start'], 1)); pending.discard(seed); log(NAME[seed], st); dump()
for seed in SEEDS:
    S = R['seeds'][str(seed)]; nm = NAME[seed]
    if S.get('status') != 'Done': log(nm, 'growth not done:', S.get('status'), S.get('start_err')); continue
    try:
        sim = sims[seed]; d = S['netmorph_dir']; assert d.startswith(OWNER_DIR), 'Netmorph output not under johnjose: %s' % d
        syn = glob.glob(os.path.join(d, '*_net.txt.synapses')); neu = glob.glob(os.path.join(d, '*_net.txt.neurons'))
        C0, n_neu = conn(sim)
        S['completion'] = dict(synapses_file=syn[0] if syn else None, synapses_bytes=os.path.getsize(syn[0]) if syn else 0, neurons_file=neu[0] if neu else None, n_neurons_connectome=n_neu)
        gname = 'R1R%s-%s-grown-%s' % (arm, nm, stamp); sim.ModelSave(gname); gp = model_path(gname); S['model_grown'] = gp
        assert gp.startswith(OWNER_DIR), 'model not under johnjose: %s' % gp
        n_file = X.recs(gp)[4]; S['completion']['n_neurons_model'] = n_file
        S['completion']['ok'] = bool(syn and S['completion']['synapses_bytes'] > 0 and n_neu == 146 and n_file == 146)
        S['mapping_check_grown'] = same_counts(gp, C0)
        S['weights_grown'] = {t: wstats(C0, t) for t in ('AMPA', 'GABA', 'NMDA')}
        gaba = [(k, sum(x[1] for x in v)) for k, v in C0.items() if k[2] == 'GABA']
        t0 = time.time(); resp = sim.BatchSetPrePostStrength([k[0] for k, g in gaba], [k[1] for k, g in gaba], [g for k, g in gaba], 'GABA')
        C1, _ = conn(sim)
        S['live_route'] = dict(route='BatchSetPrePostStrength(GABA, g_peak_sum) [R0 check i]', response=str(resp), s=round(time.time() - t0, 2), gaba_after=wstats(C1, 'GABA'),
                               ampa_unchanged=all(C1[k] == v for k, v in C0.items() if k[2] == 'AMPA'), nmda_unchanged=all(C1[k] == v for k, v in C0.items() if k[2] == 'NMDA'))
        wname = 'R1R%s-%s_w1-%s' % (arm, nm, stamp); wp = os.path.join(os.path.dirname(gp), wname); shutil.copyfile(gp, wp)
        r, off, _, _, _, _ = X.recs(wp); mm = np.memmap(wp, dtype=X.io_nes.REC, mode='r+', offset=off, shape=(len(r),))
        g = mm['NT'] == 1; mm['W'][g] = 1.0; mm.flush(); del mm
        S['model_w1'] = wp; S['patch'] = dict(gaba_receptors_set_w1=int(g.sum()), route='offline patch of saved copy, W=1 where NT==GABA (as R1)')
        sc = NES.Simulation.Configuration(); sc.Name = 'r1r-%s-load-%s-%s' % (arm, nm, stamp); sc.Seed = 0; s2 = c.CreateSimulation(sc); s2.ModelLoad(wname)
        C2, _ = conn(s2)
        S['w1_readback'] = dict(gaba=wstats(C2, 'GABA'), ampa_unchanged=all(C2[k] == v for k, v in C0.items() if k[2] == 'AMPA'),
                                nmda_unchanged=all(C2[k] == v for k, v in C0.items() if k[2] == 'NMDA'),
                                gaba_gpeak_unchanged=all(abs(sum(x[1] for x in C2[k]) - sum(x[1] for x in v)) < 1e-4 for k, v in C0.items() if k[2] == 'GABA'),
                                mapping=same_counts(wp, C0))
        S['w1_readback']['ok'] = (set(S['w1_readback']['gaba']['values']) == {'1.0'} and S['w1_readback']['ampa_unchanged'] and S['w1_readback']['nmda_unchanged'])
        for s_ in (sim, s2):
            try: s_.DeleteResidentByID()
            except Exception as e: log('delete failed', repr(e))
        log(nm, 'grown', gp, 'w1', wp, 'readback ok', S['w1_readback']['ok'])
    except Exception as e:
        S['error'] = repr(e); log(nm, 'ERROR', repr(e))
    dump()
R['done'] = True; dump(); log('OUT', OUT)
