"""c02 NES run: build all detector builds side by side, drive inputs with SetSpecificAPTimes, write trials/spikes JSON.
usage: run_nes.py SEED OUTDIR [--ntrials N] [--dt 0.1] [--port 8650] [--G 13.75] [--GN 28]
Network and input times follow protocol.py exactly (the stand-in uses the same generator), so results compare per trial."""
import sys, os, json, time, argparse
import numpy as np
sys.path.insert(0, '/home/johnjose/BrainGenix/wt/bec-pong/PythonClient')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BrainGenix.NES as NES
from protocol import make_trials, BUILDS, TRIAL_MS, NOISE, all_noise, cond_name

ap = argparse.ArgumentParser()
ap.add_argument('seed', type=int); ap.add_argument('out')
ap.add_argument('--ntrials', type=int, default=0); ap.add_argument('--dt', type=float, default=0.1)
ap.add_argument('--port', type=int, default=8650); ap.add_argument('--G', type=float, default=13.75)
ap.add_argument('--GN', type=float, default=28.0); ap.add_argument('--chunk', type=int, default=50)
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
CELL = dict(R_MOhm=25.0, C_pF=100.0)          # detector cell (D1); input/noise cells use the same values (never driven)
AMPA = dict(E=0.0, rise=0.5, decay=3.0)


def _login(host, port):
    """Username and password at run time, in the order of PythonClient's Credentials.Lookup (newer clients):
    1. BRAINGENIX_USER and BRAINGENIX_PASSWORD; 2. the credentials file (BRAINGENIX_CREDENTIALS, else
    ~/.config/braingenix/credentials.json): the entry for host:port, else its default entry. Never printed."""
    u, p = os.environ.get('BRAINGENIX_USER', ''), os.environ.get('BRAINGENIX_PASSWORD', '')
    if u and p:
        return u, p
    path = os.path.expanduser(os.environ.get('BRAINGENIX_CREDENTIALS') or os.path.join(
        os.environ.get('XDG_CONFIG_HOME') or os.path.join(os.path.expanduser('~'), '.config'), 'braingenix', 'credentials.json'))
    try:
        import json as _json
        data = _json.load(open(path))
    except (OSError, ValueError):
        data = {}
    servers = data.get('servers', {})
    for key in ('%s:%d' % (host, int(port)), data.get('default')):
        e = servers.get(key) if key else None
        if e and e.get('username') and e.get('password'):
            return e['username'], e['password']
    raise SystemExit('No BrainGenix login: set BRAINGENIX_USER and BRAINGENIX_PASSWORD, or create %s '
                     '(PythonClient/setup-credentials.sh)' % path)


def connect():
    cfg = NES.Client.Configuration(); cfg.Mode = NES.Client.Modes.Remote; cfg.Host = 'localhost'; cfg.Port = A.port
    cfg.UseHTTPS = False; cfg.AuthenticationMethod = NES.Client.Authentication.Password
    cfg.Username, cfg.Password = _login(cfg.Host, cfg.Port)   # run time: env, else credentials file
    c = NES.Client.Client(cfg); assert c.IsReady(), 'client not ready'; return c


client = connect()
sc = NES.Simulation.Configuration(); sc.Name = 'c02_reichardt_s%d' % A.seed; sc.Seed = A.seed
sim = client.CreateSimulation(sc)
sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True)
sim.SetSTDP(_DoSTDP=False)
pos_i = [0]


def shape_pair(name):
    p = [pos_i[0] * 30.0, 0.0, 0.0]; pos_i[0] += 1
    s = NES.Shapes.Sphere.Configuration(); s.Name, s.Radius_um, s.Center_um = name + '_Soma', 5.0, p; s = sim.AddSphere(s)
    a = NES.Shapes.Cylinder.Configuration(); a.Name = name + '_Axon'
    a.Point1Position_um, a.Point2Position_um, a.Point1Radius_um, a.Point2Radius_um = p, [p[0] + 20, p[1], p[2]], 2, 1
    a = sim.AddCylinder(a); return p, s, a


def compartment(name, shape):
    c = NES.Models.Compartments.LIFC.Configuration(); c.Name = name
    c.RestingPotential_mV, c.ResetPotential_mV, c.SpikeThreshold_mV = -70, -55, -50
    c.MembraneResistance_MOhm, c.MembraneCapacitance_pF = CELL['R_MOhm'], CELL['C_pF']
    c.AfterHyperpolarizationAmplitude_mV = -90; c.Shape = shape; return sim.AddLIFCCompartment(c)


def neuron(name):
    p, s, a = shape_pair(name)
    sc_, ac_ = compartment(name + '_Soma_LIFC', s.ID), compartment(name + '_Axon_LIFC', a.ID)
    c = NES.Models.Neurons.LIFC.Configuration(); c.Name = name
    c.SomaIDs, c.DendriteIDs, c.AxonIDs = [sc_.ID], [], [ac_.ID]
    c.RestingPotential_mV, c.ResetPotential_mV, c.SpikeThreshold_mV = -70, -55, -50
    c.MembraneResistance_MOhm, c.MembraneCapacitance_pF = CELL['R_MOhm'], CELL['C_pF']
    c.RefractoryPeriod_ms = 2; c.SpikeDepolarization_mV = 30
    c.UpdateMethod, c.ResetMethod = 'ExpEulerCm', 'Onset'
    c.AfterHyperpolarizationReversalPotential_mV = -90
    c.FastAfterHyperpolarizationRise_ms = 2.5; c.FastAfterHyperpolarizationDecay_ms = 30
    c.FastAfterHyperpolarizationPeakConductance_nS = 0; c.FastAfterHyperpolarizationMaxPeakConductance_nS = 0
    c.FastAfterHyperpolarizationHalfActConstant = 1.5
    c.SlowAfterHyperpolarizationRise_ms = 30; c.SlowAfterHyperpolarizationDecay_ms = 300
    c.SlowAfterHyperpolarizationPeakConductance_nS = 0; c.SlowAfterHyperpolarizationMaxPeakConductance_nS = 0
    c.SlowAfterHyperpolarizationHalfActConstant = 0.3; c.AfterHyperpolarizationSaturationModel = 'clip'
    c.FatigueThreshold = 0; c.FatigueRecoveryTime_ms = 1000
    c.AfterDepolarizationReversalPotential_mV = -20; c.AfterDepolarizationRise_ms = 20; c.AfterDepolarizationDecay_ms = 200
    c.AfterDepolarizationPeakConductance_nS = 0; c.AfterDepolarizationSaturationMultiplier = 2.0
    c.AfterDepolarizationRecoveryTime_ms = 300; c.AfterDepolarizationDepletion = 0.3; c.AfterDepolarizationSaturationModel = 'clip'
    c.AdaptiveThresholdDiffPerSpike = 0.0; c.AdaptiveTresholdRecoveryTime_ms = 50; c.AdaptiveThresholdDiffPotential_mV = 10
    c.AdaptiveThresholdFloor_mV = -50; c.AdaptiveThresholdFloorDeltaPerSpike_mV = 0; c.AdaptiveThresholdFloorRecoveryTime_ms = 500
    n = sim.AddLIFCNeuron(c); return dict(id=n.ID, soma=sc_.ID, axon=ac_.ID, pos=p, name=name)


def receptor(src, dst, g, delay):
    b = NES.Shapes.Box.Configuration(); b.Name = '%s_%s_box' % (src['name'], dst['name'])
    b.CenterPosition_um, b.Dimensions_um, b.Rotation_rad = dst['pos'], [0.1, 0.1, 0.1], [0, 0, 0]; b = sim.AddBox(b)
    c = NES.Models.Connections.LIFCReceptor.Configuration(); c.Name = '%s_%s_AMPA' % (src['name'], dst['name'])
    c.SourceCompartment, c.DestinationCompartment = src['axon'], dst['soma']
    c.Neurotransmitter = 'AMPA'; c.ReversalPotential_mV = AMPA['E']; c.PSPRise_ms, c.PSPDecay_ms = AMPA['rise'], AMPA['decay']
    c.PeakConductance_nS = float(g); c.Weight = 1.0; c.OnsetDelay_ms = float(delay)
    c.STDP_Method = 'None'; c.STDP_A_pos = c.STDP_A_neg = c.STDP_Tau_pos = c.STDP_Tau_neg = 0; c.STDP_Shift = 0.01
    c.voltage_gated = False; c.ReceptorMorphology = b.ID; sim.AddLIFCReceptor(c)
    return dict(src=src['name'], dst=dst['name'], g=float(g), delay=float(delay))


# ---- build
trials = make_trials(A.seed)
n_all = len(trials); NZ = all_noise(A.seed, n_all)
n = A.ntrials or n_all
armA, armB = neuron('armA'), neuron('armB')
cells, recs, noise_cells = {}, [], []
for b, cl in BUILDS.items():
    for ci, cell in enumerate(cl):
        d = neuron('%s_c%d' % (b, ci)); cells[(b, ci)] = d
        g = A.GN if cell['g'] == 'GN' else A.G
        if cell['dA'] is not None: recs.append(receptor(armA, d, g, cell['dA']))
        if cell['dB'] is not None: recs.append(receptor(armB, d, g, cell['dB']))
        for k, arr in enumerate(NZ[(b, ci)]):
            nzc = neuron('%s_c%d_nz%d' % (b, ci, k)); noise_cells.append((nzc, arr))
            recs.append(receptor(nzc, d, NOISE['g_nS'], NOISE['delay_ms']))
print('built %d neurons, %d receptors' % (2 + len(cells) + len(noise_cells), len(recs)), flush=True)
sim.RecordAll(-1)

# ---- input schedule (absolute ms), chunked so each SetSpecificAPTimes call stays small
def events(i0, i1):
    ev = []
    for i in range(i0, i1):
        t0 = i * TRIAL_MS; tr = trials[i]
        if np.isfinite(tr['tA']): ev.append((t0 + tr['tA'], armA['id']))
        if np.isfinite(tr['tB']): ev.append((t0 + tr['tB'], armB['id']))
        for nzc, arr in noise_cells:
            for x in arr[i]:
                if np.isfinite(x): ev.append((t0 + float(x), nzc['id']))
    ev.sort(); return ev


def wait_idle():
    while sim.GetStatus()['IsSimulating']: time.sleep(0.05)


t_wall = time.time(); n_ev = 0
for i0 in range(0, n, A.chunk):
    i1 = min(n, i0 + A.chunk); ev = events(i0, i1); n_ev += len(ev)
    r = sim.SetSpecificAPTimes([[float(t), int(nid)] for t, nid in ev]); assert r.get('StatusCode', 0) == 0, r
    r = sim.RunFor((i1 - i0) * TRIAL_MS, A.dt); assert r.get('StatusCode', 0) == 0, r
    wait_idle()
    print('trials %d-%d done, wall %.1f s' % (i0, i1, time.time() - t_wall), flush=True)
data = sim.GetSpikeTimes()['SpikeTimes'] or {}

# ---- outputs in fscore format: readout of a build = its cells; plus raw per-neuron spikes
idmap = {str(d['id']): '%s_c%d' % k for k, d in cells.items()}
idmap.update({str(armA['id']): 'armA', str(armB['id']): 'armB'})
spk = {}
for nid, ts in data.items():
    if isinstance(ts, dict): ts = ts.get('tSpike_ms', [])
    if nid in idmap: spk[idmap[nid]] = [float(t) for t in ts]
tj = [dict(id=i, t_on_ms=i * TRIAL_MS, arm=b, condition=cond_name(trials[i]), expected=None,
           readout=['%s_c%d' % (b, ci) for ci in range(len(BUILDS[b]))], meta=dict(tA=trials[i]['tA'], tB=trials[i]['tB']))
      for i in range(n) for b in BUILDS]
json.dump(dict(trials=tj), open(os.path.join(A.out, 'trials.json'), 'w'))
json.dump(spk, open(os.path.join(A.out, 'spikes.json'), 'w'))
json.dump(dict(seed=A.seed, ntrials=n, dt=A.dt, G=A.G, GN=A.GN, cell=CELL, noise=NOISE, receptors=recs, n_events=n_ev,
               wall_s=time.time() - t_wall, sim_ms=n * TRIAL_MS,
               arm_spikes=dict(A=len(spk.get('armA', [])), B=len(spk.get('armB', [])))),
          open(os.path.join(A.out, 'run_meta.json'), 'w'), indent=1)
print('done: wall %.1f s, %d input events, armA %d armB %d spikes' % (time.time() - t_wall, n_ev, len(spk.get('armA', [])), len(spk.get('armB', []))))
