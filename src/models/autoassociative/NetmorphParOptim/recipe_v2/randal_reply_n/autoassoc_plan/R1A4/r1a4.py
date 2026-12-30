"""R1A4 growth (PREREG_R1A4.md): R1's config and seeds (H' = H + D_synmax.interneuron.pyramidal 0.40, seeds 63121-63123) on stack a4
(NES eef6f1819, Netmorph 2bba628) with `netmorph_compat=2026.11;` added, under John's login, with stored-item metadata (a4_stack/bgx_meta.py).
Same steps as R1R/r1r.py (itself R1/r1.py): Netmorph growths -> completion checks -> ModelSave grown (with metadata) -> live GABA route check
-> stored w1 model = offline patch of a copy (W = 1 where NT == GABA), reloaded and read back. Metadata read back from the stored items.
mode 'concurrent': 3 growths at once on one NES (as R1/R1R). mode 'sequential': one growth at a time (determinism diagnosis, PREREG_R1A4 s5).
Usage: r1a4.py <round r1|r2|s1|s2> <port> <concurrent|sequential>  -> <round>/runs/r1a4_<round>_<stamp>.json"""
import sys, os, json, time, glob, shutil, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(1, os.path.join(H, '..', 'R1R'))   # r1r_io (R1R, frozen): model files v0/v1 via REALISM_TESTER_DIR's io_nes
import numpy as np
import nes_lib_r1a4 as L
NES = L.NES
import r1r_io as X
RN = H.split('/randal_reply_n/')[0] + '/randal_reply_n'
arm, port, MODE = sys.argv[1], int(sys.argv[2]), sys.argv[3]; assert MODE in ('concurrent', 'sequential') and os.environ.get('BGX_STACK') == 'a4'
sys.path.insert(0, os.environ['BGX_STACK_DIR']); import bgx_meta as BM
BATCH = 'autoassoc-R1A4'; COMPAT = '# R1A4: Netmorph rules of 2026.11 (center-line synapse distance, no fibre avoidance, no default diameter model); order in the file does not matter.\nnetmorph_compat=2026.11;\n'
SEEDS = [63121, 63122, 63123]
NAME = {63121: 'Hp1', 63122: 'Hp2', 63123: 'Hp3'}; SRC = {63121: 'H1', 63122: 'H2', 63123: 'H3'}; CT = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}
OWNER_DIR = '/var/lib/BrainGenix/NES/johnjose/'
stamp = time.strftime('%Y%m%d-%H%M%S'); D = os.path.join(H, arm); os.makedirs(os.path.join(D, 'runs'), exist_ok=True); os.makedirs(os.path.join(D, 'models'), exist_ok=True)
OUT = os.path.join(D, 'runs', 'r1a4_%s_%s.json' % (arm, stamp))
R = dict(arm=arm, mode=MODE, stamp=stamp, port=port, prereg='../PREREG_R1A4.md', pyclient=os.environ['BGX_PYCLIENT'], stack=dict(BGX_STACK=os.environ['BGX_STACK'], nes_bin=os.environ.get('BGX_NES_BIN'), api_bin=os.environ.get('BGX_API_BIN')), seeds={})
def dump(): json.dump(R, open(OUT, 'w'), indent=1, default=str)
def log(*a): print(time.strftime('%H:%M:%S'), arm, *a, flush=True)

def modeltext(seed):
    src = os.path.join(RN, 'combo_h/grow/%s/design/sheets/effective/s0000.netmorph' % SRC[seed]); t = open(src).read()
    old = 'D_synmax.interneuron.pyramidal=0.15;'; assert t.count(old) == 1 and ('randomseed=%d;' % seed) in t
    t2 = t.replace(old, 'D_synmax.interneuron.pyramidal=0.40;')
    r1 = open(os.path.join(H, '..', 'R1', 'models', '%s.netmorph' % NAME[seed])).read(); assert t2 == r1, 'model text differs from R1'
    anchor = 'fibrediameter=true;'; assert t2.count(anchor) == 1 and 'netmorph_compat' not in t2; t2 = t2.replace(anchor, COMPAT + anchor)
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
def start(seed):
    txt, src, mp, tsha = modeltext(seed)
    sc = NES.Simulation.Configuration(); sc.Name = 'r1a4-%s-grow-%s-%s' % (arm, NAME[seed], stamp); sc.Seed = 0; sim = c.CreateSimulation(sc)
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
    mk = BM.kw(BATCH, seed, NAME[seed], recipe_text=txt, parameters=dict(stamp=stamp, round=arm, mode=MODE, stage='netmorph', derived_from='R1 ' + NAME[seed])); assert mk, 'bgx_meta off'
    od, err = sim.Netmorph_Start(txt, _NeuronClass='LIFC', **mk)
    R['seeds'][str(seed)] = dict(name=NAME[seed], modeltext=mp, modeltext_sha256=tsha, derived_from=src, netmorph_dir=od, start_err=err, t_start=time.time(), rules=BM.rules(txt), metadata_sent=mk['metadata'])
    sims[seed] = sim; log('started', NAME[seed], od, err); dump()
def wait(pending):
    while pending:
        time.sleep(10)
        for seed in sorted(pending):
            pct, st = sims[seed].Netmorph_GetStatus()
            if st in ('Done',) or (isinstance(st, str) and ('Error' in st or 'Fail' in st)):
                R['seeds'][str(seed)].update(status=st, grow_s=round(time.time() - R['seeds'][str(seed)]['t_start'], 1)); pending.discard(seed); log(NAME[seed], st); dump()
if MODE == 'concurrent':
    for seed in SEEDS: start(seed)
    wait(set(s for s in SEEDS if R['seeds'][str(s)]['start_err'] == 0))
else:
    for seed in SEEDS:
        start(seed)
        if R['seeds'][str(seed)]['start_err'] == 0: wait({seed})
for seed in SEEDS:
    S = R['seeds'][str(seed)]; nm = NAME[seed]
    if S.get('status') != 'Done': log(nm, 'growth not done:', S.get('status'), S.get('start_err')); continue
    try:
        sim = sims[seed]; d = S['netmorph_dir']; assert d.startswith(OWNER_DIR), 'Netmorph output not under johnjose: %s' % d
        syn = glob.glob(os.path.join(d, '*_net.txt.synapses')); neu = glob.glob(os.path.join(d, '*_net.txt.neurons'))
        C0, n_neu = conn(sim)
        S['completion'] = dict(synapses_file=syn[0] if syn else None, synapses_bytes=os.path.getsize(syn[0]) if syn else 0, neurons_file=neu[0] if neu else None, n_neurons_connectome=n_neu)
        gname = 'R1A4%s-%s-grown-%s' % (arm, nm, stamp); mk = BM.kw(BATCH, seed, nm, rules=S['rules'], parameters=dict(stamp=stamp, round=arm, mode=MODE, stage='grown', netmorph_output=os.path.basename(d.rstrip('/'))))
        sim.ModelSave(gname, **mk); gp = model_path(gname); S['model_grown'] = gp; S['metadata_sent_grown'] = mk['metadata']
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
        wname = 'R1A4%s-%s_w1-%s' % (arm, nm, stamp); wp = os.path.join(os.path.dirname(gp), wname); shutil.copyfile(gp, wp)
        r, off, _, _, _, _ = X.recs(wp); mm = np.memmap(wp, dtype=X.io_nes.REC, mode='r+', offset=off, shape=(len(r),))
        g = mm['NT'] == 1; mm['W'][g] = 1.0; mm.flush(); del mm
        S['model_w1'] = wp; S['patch'] = dict(gaba_receptors_set_w1=int(g.sum()), route='offline patch of saved copy, W=1 where NT==GABA (as R1)')
        sc = NES.Simulation.Configuration(); sc.Name = 'r1a4-%s-load-%s-%s' % (arm, nm, stamp); sc.Seed = 0; s2 = c.CreateSimulation(sc); s2.ModelLoad(wname)
        C2, _ = conn(s2)
        S['w1_readback'] = dict(gaba=wstats(C2, 'GABA'), ampa_unchanged=all(C2[k] == v for k, v in C0.items() if k[2] == 'AMPA'),
                                nmda_unchanged=all(C2[k] == v for k, v in C0.items() if k[2] == 'NMDA'),
                                gaba_gpeak_unchanged=all(abs(sum(x[1] for x in C2[k]) - sum(x[1] for x in v)) < 1e-4 for k, v in C0.items() if k[2] == 'GABA'),
                                mapping=same_counts(wp, C0))
        S['w1_readback']['ok'] = (set(S['w1_readback']['gaba']['values']) == {'1.0'} and S['w1_readback']['ampa_unchanged'] and S['w1_readback']['nmda_unchanged'])
        md = {}
        for kind, iid in (('NetmorphOutput', os.path.basename(d.rstrip('/'))), ('Model', gname)):
            try: md[kind] = c.Storage_GetMetadata(kind, iid)
            except Exception as e: md[kind] = 'FAILED %r' % e
        try: md['Model_w1_set'] = c.Storage_SetMetadata('Model', wname, **dict(BM.info(BATCH, seed, nm, rules_=S['rules'], parameters=dict(stamp=stamp, round=arm, mode=MODE, stage='w1', derived_from=gname, patch='offline W=1 where NT==GABA'))))
        except Exception as e: md['Model_w1_set'] = 'FAILED %r' % e
        S['metadata_readback'] = md
        u = lambda x: (x.get('user') or x) if isinstance(x, dict) else {}
        S['metadata_ok'] = all(u(md.get(k)).get('batch') == BATCH and u(md.get(k)).get('sample') == seed and 'compat' in (u(md.get(k)).get('tags') or []) for k in ('NetmorphOutput', 'Model'))
        for s_ in (sim, s2):
            try: s_.DeleteResidentByID()
            except Exception as e: log('delete failed', repr(e))
        log(nm, 'grown', gp, 'w1', wp, 'readback ok', S['w1_readback']['ok'])
    except Exception as e:
        S['error'] = repr(e); log(nm, 'ERROR', repr(e))
    dump()
R['done'] = True; dump(); log('OUT', OUT)
