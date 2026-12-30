"""a4 smoke growth (2026-12-29): the a3 smoke recipe (nesvbp-xor-res-sep-targets, as a3_stack/smoke) grown on stack a4, LIFC, Seed 0,
ModelSave, then tools/model_stats.py. Usage: grow.py <port> compat|new|newfull   (compat = recipe + netmorph_compat=2026.11; new = recipe as is; newfull = recipe without neurite_diameter_model=rall)."""
import sys, os, json, time, glob, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
import nes_lib as L
import bgx_meta as BM
import BrainGenix.NES as NES
import growth_order as GO; GO.choose(sys.argv)   # sequential growth per NES (standard from 2026-12-30): lock per port; --concurrent-growth opts out
port, var = int(sys.argv[1]), sys.argv[2]; assert var in ('compat', 'new', 'newfull')
c = L.connect(port); user = getattr(getattr(c, 'Configuration', None), 'Username', '?')
stamp = time.strftime('%Y%m%d-%H%M%S'); name = 'a4smoke-%s-%s' % (var, stamp)
res = dict(port=port, variant=var, stamp=stamp, user=user, client=NES.__file__, recipe=os.path.join(H, 'recipe_' + var))
sc = NES.Simulation.Configuration(); sc.Name = name; sc.Seed = 0; sim = c.CreateSimulation(sc)
txt = open(res['recipe']).read(); res['metadata'] = BM.info('a4-smoke', 0, 'xor-res-sep-targets', recipe_text=txt, parameters=dict(variant=var))
t0 = time.time()
with GO.nes_lock(port): r = sim.Netmorph_RunAndWait(txt, _NeuronClass='LIFC', **BM.kw('a4-smoke', 0, 'xor-res-sep-targets', recipe_text=txt, parameters=dict(variant=var)))
res['grow_wall_s'] = time.time() - t0
res['netmorph_response'] = {k: v for k, v in r.items() if k != 'NetmorphOutputFiles'} if isinstance(r, dict) else str(r)
res['modelsave'] = str(sim.ModelSave(name, **BM.kw('a4-smoke', 0, 'xor-res-sep-targets', recipe_text=txt, parameters=dict(variant=var))))
for _ in range(60):
    hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name)
    if hits: break
    time.sleep(1)
else: raise SystemExit('saved model %s not found' % name)
res['model_path'] = hits[0]; out = os.path.join(H, 'runs', 'stats_%s.json' % var)
subprocess.run([sys.executable, os.path.join(os.path.dirname(H), 'tools', 'model_stats.py'), res['model_path'], out], check=True, stdout=subprocess.DEVNULL)
res['stats'] = out
json.dump(res, open(os.path.join(H, 'runs', 'grow_%s_%s.json' % (var, stamp)), 'w'), indent=1); print(json.dumps(res, indent=1))
