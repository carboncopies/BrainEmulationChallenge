"""Short repeatability check for the sequential-growth standard (a4_stack/growth_order.py, from 2026-12-30).
Grows ONE recipe N times (default 2) one after another on ONE NES instance (growth_order.run, sequential, per-port lock),
saves each grown model (metadata batch autoassoc-SEQ, parameters.growth_order=sequential), then seq_compare.py compares
the copies with R1A4's determinism comparer (r1a4_compare.seedcmp/identical: Netmorph files with pointer labels masked,
pair table, receptor digest, cylinder positions and radii).

Default recipe: R1A4/s1/models/Hp1.netmorph (R1's Hp1 config, seed 63121, + netmorph_compat=2026.11), so copy 1 can also be
compared with R1A4's s1/s2 Hp1 (grown on other NES lifetimes).
Usage: seq_repeat.py <port> [recipe.netmorph] [n]   -> runs/seq_<name>_<stamp>.json"""
import sys, os, json, time, glob, re
A4 = '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack'; sys.path.insert(0, A4)
import growth_order as GO
ORDER = GO.choose(sys.argv); assert ORDER == 'sequential', 'this check is for sequential growth only'
import nes_lib as L, bgx_meta as BM
import BrainGenix.NES as NES
H = os.path.dirname(os.path.abspath(__file__))
port = int(sys.argv[1]); recipe = sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, '..', 'R1A4', 's1', 'models', 'Hp1.netmorph')
N = int(sys.argv[3]) if len(sys.argv) > 3 else 2
recipe = os.path.abspath(recipe); txt = open(recipe).read(); name = os.path.splitext(os.path.basename(recipe))[0]
ms = re.findall(r'^[ \t]*randomseed\s*=\s*(\d+)\s*;', txt, re.M); seed = int(ms[-1]) if ms else 0   # last assignment (Hp1: 20240628 at l.393 is overridden by 63121 at l.520; the 07:19 run labelled sample 20240628)
OWNER_DIR = '/var/lib/BrainGenix/NES/johnjose/'
stamp = time.strftime('%Y%m%d-%H%M%S'); os.makedirs(os.path.join(H, 'runs'), exist_ok=True)
OUT = os.path.join(H, 'runs', 'seq_%s_%s.json' % (name, stamp))
R = dict(stamp=stamp, port=port, recipe=recipe, seed=seed, n=N, growth_order=ORDER, rules=BM.rules(txt), copies={})
def dump(): json.dump(R, open(OUT, 'w'), indent=1, default=str)
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def model_path(nm):
    for _ in range(300):
        hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + nm)
        if hits and os.path.getsize(hits[0]) > 0: return hits[0]
        time.sleep(1)
    raise RuntimeError('saved model %s not found' % nm)

c = L.connect(port); sims = {}
def start(k):
    sc = NES.Simulation.Configuration(); sc.Name = 'seq-%s-%d-%s' % (name, k, stamp); sc.Seed = 0; sim = c.CreateSimulation(sc)
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
    mk = BM.kw('autoassoc-SEQ', seed, name, recipe_text=txt, parameters=dict(stamp=stamp, copy=k, stage='netmorph'))
    od, err = sim.Netmorph_Start(txt, _NeuronClass='LIFC', **mk)
    R['copies'][str(k)] = dict(name='%s#%d' % (name, k), netmorph_dir=od, start_err=err, t_start=time.time(), metadata_sent=mk.get('metadata'))
    sims[k] = sim; log('started copy', k, od, err); dump(); return err == 0
def poll(k):
    pct, st = sims[k].Netmorph_GetStatus()
    if not GO.finished(st): return None
    S = R['copies'][str(k)]; S.update(status=st, grow_s=round(time.time() - S['t_start'], 1)); log('copy', k, st, S['grow_s'], 's')
    if st == 'Done':   # save now, before the next growth starts
        gname = 'SEQ-%s-%d-grown-%s' % (name, k, stamp)
        sims[k].ModelSave(gname, **BM.kw('autoassoc-SEQ', seed, name, rules=R['rules'], parameters=dict(stamp=stamp, copy=k, stage='grown')))
        S['model_grown'] = model_path(gname); assert S['model_grown'].startswith(OWNER_DIR), S['model_grown']; log('saved', S['model_grown'])
    dump(); return st
R['status'] = GO.run(range(1, N + 1), start, poll, port, ORDER, interval=10, log=log)
R['done'] = all(v == 'Done' for v in R['status'].values()); dump(); log('OUT', OUT, 'all done', R['done'])
sys.exit(0 if R['done'] else 4)
