"""Infrastructure probe (not a c04 circuit run): does NES's NetmorphLIFCReceptor delay come out in ms?
Simulation.cpp:305 computes OnsetDelay_ms = SynapticDelay_ms + HillocDistance_um*1e-6/Velocity_mps (= seconds?).
Targets: T0 stamped OnsetDelay 0.25 ms; T1 netmorph 1000 um @ 4 m/s, syn 0; T2 netmorph 1000 um @ 0.004 (=4 m/s if seconds-bug),
syn 0; T3 netmorph 0 um, syn 0.25 ms. Each target has its own forced source. Also times 20 ms of a 64-neuron net at dt 0.01."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nes_lib as L
CELL = dict(Vrest=-70, Vreset=-55, Vth=-50, R_MOhm=10.0, C_pF=20.0, tref=1.0)
KIN = dict(E=0.0, rise=0.05, decay=0.2)
c = L.connect(8690)
import BrainGenix.NES as NES
sc = NES.Simulation.Configuration(); sc.Name = 'units_probe'; sc.Seed = 0; sim = c.CreateSimulation(sc)
sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetSTDP(_DoSTDP=False)
B = L.Builder(sim, CELL); src, tgt, info = [], [], []
for i in range(4):
    s = B.neuron('src%d' % i, [0, 40 * i, 0]); t = B.neuron('tgt%d' % i, [100, 40 * i, 0]); src.append(s); tgt.append(t)
G = 200.0
info.append(B.receptor(src[0], tgt[0], G, 0.25, KIN))
info.append(B.nm_receptor(src[1], tgt[1], G, 1000.0, 4.0, 0.0, KIN))
info.append(B.nm_receptor(src[2], tgt[2], G, 1000.0, 0.004, 0.0, KIN))
info.append(B.nm_receptor(src[3], tgt[3], G, 0.0, 4.0, 0.25, KIN))
extra = [B.neuron('x%d' % i, [300, 10 * i, 0]) for i in range(56)]    # speed test filler, driven by src0
for e in extra: B.receptor(src[0], e, 5.0, 0.5, KIN)
sim.RecordAll(-1)
T_IN = 10.0
sim.SetSpecificAPTimes([[T_IN, s['id']] for s in src])
t0 = time.time(); sim.RunFor(20.0, 0.01); L.wait_idle(sim); wall = time.time() - t0
sp = sim.GetSpikeTimes()['SpikeTimes'] or {}
def first(n):
    ts = sp.get(str(n['id']), []); ts = ts.get('tSpike_ms', []) if isinstance(ts, dict) else ts; return [float(x) for x in ts]
res = dict(wall_s_20ms_64neurons_dt0p01=wall, src=[first(s) for s in src], tgt=[first(t) for t in tgt], receptors=info)
pos = sim.GetSomaPositions(); res['soma_positions_sample'] = str(pos)[:300]
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs', 'probe_units_reverify.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'receptors'}, indent=1))
