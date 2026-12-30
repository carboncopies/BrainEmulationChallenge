"""R1 (PREREG_R1.md, frozen 2735328adc78): grow H' = H + D_synmax.interneuron.pyramidal 0.40, seeds 63121-63123, on the new stack.
Per seed: Netmorph growth (one at a time on one NES, the standard since 2026-12-30: a4_stack/growth_order.py; the original R1 run of
Dec 2026 grew 3 at once, now only with --concurrent-growth, which logs a nondeterministic warning) -> completion checks -> ModelSave grown -> GABA weight 1:
  live route from R0 (BatchSetPrePostStrength, Neurotransmitter='GABA', Conductance_nS = g_peak_sum), read back;
  SaveModel does not keep edited weights (R0 check iii FAIL), so the stored w1 model is R0's workaround: an offline-patched
  copy of the grown model (W = 1 on every GABA receptor), reloaded and read back (GABA groups all 1, AMPA/NMDA unchanged).
Usage: r1.py <port> [seed ...] [--concurrent-growth]   (default all three, sequential). Writes runs/r1_<stamp>.json."""
import sys, os, json, time, glob, shutil, struct
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack'); import growth_order as GO; ORDER = GO.choose(sys.argv)  # before argv is read
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RN = H.split('/randal_reply_n/')[0] + '/randal_reply_n'
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack'); sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/tools')
import nes_lib as L
sys.path.append('/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack'); import bgx_meta as BM; import netmorph_rules as NR  # a4: metadata; Netmorph rules (compat default, BGX_NETMORPH_RULES)
import BrainGenix.NES as NES
from model_delays import REC
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/tools'); import model_file as MF; sys.path.insert(0, MF.RTDIR)  # stack a4 (default from 2026-12-30; a3 before): rt.io_nes of rt_dir (BEC main 0a70345c); was wt/bec-autoassoc
from rt import io_nes

port = int(sys.argv[1]); SEEDS = [int(s) for s in sys.argv[2:]] or [63121, 63122, 63123]
NAME = {63121: 'Hp1', 63122: 'Hp2', 63123: 'Hp3'}; SRC = {63121: 'H1', 63122: 'H2', 63123: 'H3'}
stamp = time.strftime('%Y%m%d-%H%M%S'); os.makedirs(os.path.join(H, 'runs'), exist_ok=True); os.makedirs(os.path.join(H, 'models'), exist_ok=True)
OUT = os.path.join(H, 'runs', 'r1_%s.json' % stamp)
R = dict(stamp=stamp, port=port, prereg='../PREREG_R1.md', seeds={}, timing={}, growth_order=ORDER)
CT = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}; FILE_NT = {0: 'AMPA', 1: 'GABA', 2: 'NMDA'}  # connectome codes are 1-based (fixed after run 161104; R0 used the same)
def dump(): json.dump(R, open(OUT, 'w'), indent=1, default=str)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

def modeltext(seed):
    src = os.path.join(RN, 'combo_h/grow/%s/design/sheets/effective/s0000.netmorph' % SRC[seed]); t = open(src).read()
    old = 'D_synmax.interneuron.pyramidal=0.15;'; assert t.count(old) == 1 and ('randomseed=%d;' % seed) in t
    t2 = t.replace(old, 'D_synmax.interneuron.pyramidal=0.40;')
    t2, R['netmorph_rules'] = NR.apply(t2)   # a4 (2026-12-30): compat unless BGX_NETMORPH_RULES says otherwise
    p = os.path.join(H, 'models', '%s.netmorph' % NAME[seed]); open(p, 'w').write(t2); return t2, src, p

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
def recs(path):
    h, off, _ = MF.layout(path)   # model file version 0 or 1
    r = np.array(np.memmap(path, dtype=REC, mode='r', offset=off, shape=(h['Rec'],)))
    fl = MF.neurons(path, h, off)
    c2n = {}
    for i, n in enumerate(fl):
        for k in ('soma', 'dend', 'axon'):
            for cid in n[k]: c2n[int(cid)] = i
    pre = np.array([c2n.get(int(x), -1) for x in r['Src']]); post = np.array([c2n.get(int(x), -1) for x in r['Dst']])
    return r, pre, post, off, len(fl)
def same_counts(path, C):
    r, pre, post, _, _ = recs(path); cnt = {}
    for a, b, t in zip(pre, post, r['NT']): k = (int(a), int(b), FILE_NT[int(t)]); cnt[k] = cnt.get(k, 0) + 1
    ref = {k: sum(x[2] for x in v) for k, v in C.items()}
    return dict(equal=cnt == ref, n_keys_file=len(cnt), n_keys_conn=len(ref), unmapped=int((pre < 0).sum() + (post < 0).sum()))

c = L.connect(port); sims = {}; RULES = {}
def start(seed):
    txt, src, mp = modeltext(seed)
    sc = NES.Simulation.Configuration(); sc.Name = 'r1-grow-%s-%s' % (NAME[seed], stamp); sc.Seed = 0; sim = c.CreateSimulation(sc)
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)  # as gen_mt2_p1000 (Dt 1.0, no -STDP)
    od, err = sim.Netmorph_Start(txt, _NeuronClass='LIFC', **BM.kw('autoassoc-R1', seed, NAME[seed], recipe_text=txt, parameters=dict(stamp=stamp, derived_from=src))); RULES[seed] = BM.rules(txt)
    R['seeds'][str(seed)] = dict(name=NAME[seed], modeltext=mp, derived_from=src, netmorph_dir=od, start_err=err, t_start=time.time())
    sims[seed] = sim; log('started', NAME[seed], od, err); dump(); return err == 0
def poll(seed):
    pct, st = sims[seed].Netmorph_GetStatus()
    if not GO.finished(st): return None
    R['seeds'][str(seed)].update(status=st, grow_s=round(time.time() - R['seeds'][str(seed)]['t_start'], 1)); log(NAME[seed], st); dump(); return st
GO.run(SEEDS, start, poll, port, ORDER, interval=20, log=log); dump()
for seed in SEEDS:
    S = R['seeds'][str(seed)]; nm = NAME[seed]
    if S.get('status') != 'Done': log(nm, 'growth not done:', S.get('status'), S.get('start_err')); continue
    try:
        sim = sims[seed]; d = S['netmorph_dir']
        syn = glob.glob(os.path.join(d, '*_net.txt.synapses')); neu = glob.glob(os.path.join(d, '*_net.txt.neurons'))
        C0, n_neu = conn(sim)
        S['completion'] = dict(synapses_file=syn[0] if syn else None, synapses_bytes=os.path.getsize(syn[0]) if syn else 0,
                               neurons_file=neu[0] if neu else None, n_neurons_connectome=n_neu)
        gname = '%s-grown-%s' % (nm, stamp); sim.ModelSave(gname, **BM.kw('autoassoc-R1', seed, nm, rules=RULES[seed], parameters=dict(stamp=stamp, stage='grown'))); gp = model_path(gname); S['model_grown'] = gp
        _, _, _, _, n_file = recs(gp); S['completion']['n_neurons_model'] = n_file
        S['completion']['ok'] = bool(syn and S['completion']['synapses_bytes'] > 0 and n_neu == 146 and n_file == 146)
        S['mapping_check_grown'] = same_counts(gp, C0)
        S['weights_grown'] = {t: wstats(C0, t) for t in ('AMPA', 'GABA', 'NMDA')}
        gaba = [(k, sum(x[1] for x in v)) for k, v in C0.items() if k[2] == 'GABA']
        t0 = time.time(); resp = sim.BatchSetPrePostStrength([k[0] for k, g in gaba], [k[1] for k, g in gaba], [g for k, g in gaba], 'GABA')
        C1, _ = conn(sim)
        S['live_route'] = dict(route='BatchSetPrePostStrength(GABA, g_peak_sum) [R0 check i]', response=str(resp), s=round(time.time() - t0, 2),
                               gaba_after={**wstats(C1, 'GABA')}, ampa_unchanged=all(C1[k] == v for k, v in C0.items() if k[2] == 'AMPA'),
                               nmda_unchanged=all(C1[k] == v for k, v in C0.items() if k[2] == 'NMDA'))
        # stored w1 model: R0 workaround (offline patch of a copy; SaveModel drops edited weights)
        wname = '%s_w1-%s' % (nm, stamp); wp = os.path.join(os.path.dirname(gp), wname); shutil.copyfile(gp, wp)
        r, pre, post, off, _ = recs(wp); mm = np.memmap(wp, dtype=REC, mode='r+', offset=off, shape=(len(r),))
        g = mm['NT'] == 1; mm['W'][g] = 1.0; mm.flush(); del mm
        S['model_w1'] = wp; S['patch'] = dict(gaba_receptors_set_w1=int(g.sum()), route='offline patch of saved copy, W=1 where NT==GABA [R0 workaround for check iii]')
        sc = NES.Simulation.Configuration(); sc.Name = 'r1-load-%s-%s' % (nm, stamp); sc.Seed = 0; s2 = c.CreateSimulation(sc); s2.ModelLoad(wname)
        C2, _ = conn(s2)
        S['w1_readback'] = dict(gaba=wstats(C2, 'GABA'), ampa_unchanged=all(C2[k] == v for k, v in C0.items() if k[2] == 'AMPA'),
                                nmda_unchanged=all(C2[k] == v for k, v in C0.items() if k[2] == 'NMDA'),
                                gaba_gpeak_unchanged=all(abs(sum(x[1] for x in C2[k]) - sum(x[1] for x in v)) < 1e-4 for k, v in C0.items() if k[2] == 'GABA'),
                                mapping=same_counts(wp, C0))
        S['w1_readback']['ok'] = (set(S['w1_readback']['gaba']['values']) == {'1.0'} and S['w1_readback']['ampa_unchanged'] and S['w1_readback']['nmda_unchanged'])
        log(nm, 'grown', gp, 'w1', wp, 'readback ok', S['w1_readback']['ok'])
    except Exception as e:
        S['error'] = repr(e); log(nm, 'ERROR', repr(e))
    dump()
R['done'] = True; dump(); log('OUT', OUT)
