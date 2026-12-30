"""ND (PREREG_ND.md §2): grow new-defaults networks on one NES instance, all specs at once, then per growth: completion checks,
ModelSave (metadata batch autoassoc-ND), and the tester-only weight-1 copy (offline patch: W = 1 on every GABA receptor, the R1/R0 route).
Usage: nd_grow.py <port> <out.json> <name:seed:ip:pp> [...]"""
import sys, os, json, time, glob, shutil
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A4 = '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack'
sys.path.insert(0, A4); sys.path.insert(0, A4 + '/tools'); sys.path.insert(0, H)
import nes_lib as L, bgx_meta as BM, netmorph_rules as NR, model_file as MF, nd_recipe
import BrainGenix.NES as NES
from model_delays import REC

port, OUT = int(sys.argv[1]), sys.argv[2]; SPECS = [s.split(':') for s in sys.argv[3:]]
stamp = time.strftime('%Y%m%d-%H%M%S'); os.makedirs(os.path.join(H, 'models'), exist_ok=True)
R = dict(stamp=stamp, port=port, prereg='PREREG_ND.md', growths={})
def dump(): json.dump(R, open(OUT, 'w'), indent=1, default=str)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def model_path(name):
    for _ in range(300):
        hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name)
        if hits and os.path.getsize(hits[0]) > 0: return hits[0]
        time.sleep(1)
    raise RuntimeError('saved model %s not found' % name)

c = L.connect(port); sims = {}
for name, seed, ip, pp in SPECS:
    seed, ip, pp = int(seed), float(ip), float(pp)
    t0, src = nd_recipe.build(seed, ip, pp); txt, rules = NR.apply(t0, 'newdefaults'); assert txt == t0 and rules == 'newdefaults'
    mp = os.path.join(H, 'models', '%s-%s.netmorph' % (name, stamp)); open(mp, 'w').write(txt)
    sc = NES.Simulation.Configuration(); sc.Name = 'nd-grow-%s-%s' % (name, stamp); sc.Seed = 0; sim = c.CreateSimulation(sc)
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
    meta = BM.kw('autoassoc-ND', seed, name, recipe_text=txt, parameters=dict(stamp=stamp, ip=ip, pp=pp, derived_from=os.path.relpath(src, nd_recipe.RN)))
    od, err = sim.Netmorph_Start(txt, _NeuronClass='LIFC', **meta)
    R['growths'][name] = dict(seed=seed, ip=ip, pp=pp, rules=rules, modeltext=mp, derived_from=src, metadata=meta, netmorph_dir=od, start_err=err, t_start=time.time())
    sims[name] = sim; log('started', name, seed, ip, pp, od, err)
dump()
pending = {n for n, g in R['growths'].items() if g['start_err'] == 0}
while pending:
    time.sleep(20)
    for n in sorted(pending):
        pct, st = sims[n].Netmorph_GetStatus()
        if st == 'Done' or (isinstance(st, str) and ('Error' in st or 'Fail' in st)):
            R['growths'][n].update(status=st, grow_s=round(time.time() - R['growths'][n]['t_start'], 1)); pending.discard(n); log(n, st); dump()
for n, S in R['growths'].items():
    if S.get('status') != 'Done': log(n, 'growth not done', S.get('status'), S.get('start_err')); continue
    try:
        d = S['netmorph_dir']; syn = glob.glob(os.path.join(d, '*_net.txt.synapses')); neu = glob.glob(os.path.join(d, '*_net.txt.neurons'))
        warn = glob.glob(os.path.join(d, '*_warnings')); wtxt = open(warn[0]).read() if warn else ''
        n_neu = sum(1 for l in open(neu[0]) if l.strip() and l[0] != '#') if neu else 0
        gname = 'ND-%s-%s' % (n, stamp)
        sims[n].ModelSave(gname, **BM.kw('autoassoc-ND', S['seed'], n, rules=S['rules'], parameters=dict(stamp=stamp, ip=S['ip'], pp=S['pp'], stage='grown')))
        gp = model_path(gname); h, off, _ = MF.layout(gp); fl = MF.neurons(gp, h, off)
        bad = [l for l in wtxt.splitlines() if ('Unused command' in l or 'Unknown' in l or 'can not be used' in l or 'rror' in l) and
               any(k in l for k in ('attraction', 'D_synmax', 'hexagon', 'shape', 'diameter', 'avoid', 'synapse_distance'))]
        S['completion'] = dict(synapses_file=syn[0] if syn else None, synapses_bytes=os.path.getsize(syn[0]) if syn else 0, n_neurons_file=n_neu,
                               n_neurons_model=len(fl), model_grown=gp, warnings_file=warn[0] if warn else None, warnings_on_our_lines=bad)
        S['completion']['ok'] = bool(syn and S['completion']['synapses_bytes'] > 0 and n_neu == 146 and len(fl) == 146 and not bad)
        wp = os.path.join(H, 'models', gname + '_w1'); shutil.copyfile(gp, wp)   # tester-only copy, not registered in NES
        mm = np.memmap(wp, dtype=REC, mode='r+', offset=off, shape=(h['Rec'],)); g = mm['NT'] == 1; mm['W'][g] = 1.0; mm.flush()
        S['model_w1'] = wp; S['w1'] = dict(gaba_set=int(g.sum()), gaba_W=sorted(set(np.round(mm['W'][g], 4).tolist())), other_W=sorted(set(np.round(mm['W'][~g], 4).tolist()))); del mm
        log(n, 'ok' if S['completion']['ok'] else 'NOT OK', gp, len(fl), bad[:3])
    except Exception as e:
        S['error'] = repr(e); log(n, 'ERROR', repr(e))
    dump()
R['done'] = True; dump(); log('OUT', OUT)
