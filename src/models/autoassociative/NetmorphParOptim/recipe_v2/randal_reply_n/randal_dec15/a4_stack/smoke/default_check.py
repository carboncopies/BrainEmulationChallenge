"""a4 default check (2026-12-30): the a3 smoke recipe through netmorph_rules.apply() with NO arguments/env (the default path the
runners take), grown on a4 with bgx_meta metadata; compared per pair with a3 (runs/stats_a3.json). Usage: default_check.py <port>"""
import sys, os, json, time, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__)); A4 = os.path.dirname(H); sys.path.insert(0, A4)
import nes_lib as L, bgx_meta as BM, netmorph_rules as NR
import BrainGenix.NES as NES
import growth_order as GO; GO.choose(sys.argv)   # sequential growth per NES (standard from 2026-12-30): lock per port; --concurrent-growth opts out
port = int(sys.argv[1]); stamp = time.strftime('%Y%m%d-%H%M%S'); name = 'a4default-check-' + stamp
txt, rules = NR.apply(open(os.path.join(A4, '..', 'a3_stack', 'smoke', 'nesvbp-xor-res-sep-targets')).read())
res = dict(stamp=stamp, rules=rules, compat_at_end=txt.rstrip().endswith('netmorph_compat=2026.11;'), meta=BM.info('a4-default-check', 0, 'xor-res-sep-targets', recipe_text=txt))
c = L.connect(port); sc = NES.Simulation.Configuration(); sc.Name = name; sc.Seed = 0; sim = c.CreateSimulation(sc)
t0 = time.time()
with GO.nes_lock(port): r = sim.Netmorph_RunAndWait(txt, _NeuronClass='LIFC', **BM.kw('a4-default-check', 0, 'xor-res-sep-targets', recipe_text=txt))
res['grow_s'] = round(time.time() - t0, 1)
sim.ModelSave(name, **BM.kw('a4-default-check', 0, 'xor-res-sep-targets', recipe_text=txt))
for _ in range(60):
    hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name)
    if hits: break
    time.sleep(1)
out = os.path.join(H, 'runs', 'stats_default_check.json')
subprocess.run([sys.executable, os.path.join(A4, 'tools', 'model_stats.py'), hits[0], out], check=True, stdout=subprocess.DEVNULL)
a = json.load(open(os.path.join(H, 'runs', 'stats_a3.json'))); b = json.load(open(out))
res.update(model=hits[0], netmorph_dir=r.get('NetmorphOutputDirectory') if isinstance(r, dict) else str(r),
           stored_meta=c.Storage_GetMetadata('Model', name).get('user'),
           identical_pairs=a['per_pair_contacts'] == b['per_pair_contacts'], identical_receptors=a['per_pair_receptors'] == b['per_pair_receptors'],
           contacts=b['contacts']['n'], pairs=b['contacts']['connected_pairs'], receptors=b['receptors']['n'], delays=b['delays_ms']['values'])
json.dump(res, open(os.path.join(H, 'runs', 'default_check_%s.json' % stamp), 'w'), indent=1); print(json.dumps(res, indent=1))
