#!/usr/bin/env python3
"""dev/G128 check (not a counted sim): does AMPA programmed above the pair's own G read back exactly? usage: ampa_clip_check.py SPEC PORT. Creates one sim, deleted in finally. No run."""
import sys, json
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm'); sys.path.insert(0, RN + 'std_nes')
import run_exp as X
import std_run as SR; SR.add_route()
spec = json.load(open(sys.argv[1])); X.PORT = int(sys.argv[2]); NES = X.NES
client = X.connect(); cf = NES.Simulation.Configuration(); cf.Name = 'ampa-clip-check'; cf.Seed = 0
sim = client.CreateSimulation(cf); sid = sim.ID
try:
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.ModelLoad(spec['model'])
    c0 = X.read_conn(sim); P = set(spec['pyr'])
    low = sorted([(g, p, q) for (p, q), (w, g) in c0[1].items() if p in P and q in P and 0 < g < 5.0])[:6]
    print('pairs (G,pre,post):', low)
    for tgt in (6.86,):
        X.batch(sim, [(p, q, tgt) for g, p, q in low], 'AMPA'); c1 = X.read_conn(sim)
        for g, p, q in low: print('G %.3f target %.2f -> weight %.4f, w*G %.3f, min(1,w)*G %.3f' % (g, tgt, c1[1][(p, q)][0], c1[1][(p, q)][0] * c1[1][(p, q)][1], min(1, c1[1][(p, q)][0]) * c1[1][(p, q)][1]))
finally:
    print('deleted', sid, sim.DeleteResidentByID())
