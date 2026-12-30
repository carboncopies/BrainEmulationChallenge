"""c03 NES run: Barlow-Levick builds side by side (protocol.py OUTPUTS), arms A/B/C forced with SetSpecificAPTimes,
interneurons IN_B/IN_C driven by AMPA, outputs get AMPA (excitation) + GABA (veto) + AMPA noise.
usage: run_nes.py SEED OUTDIR [--ntrials N] [--dt 0.1] [--port 8660] [--vm]
--vm: C6 Vm sim: fixed trial list (10 B-only, 5 A-only, 5 dt=-8, 5 dt=+8), no jitter, no noise events, Vm recorded."""
import sys, os, json, time, argparse
import numpy as np
sys.path.insert(0, '/home/johnjose/BrainGenix/wt/bec-pong/PythonClient')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BrainGenix.NES as NES
from protocol import make_trials, OUTPUTS, INTERNEURONS, ARMS, TRIAL_MS, NOISE, all_noise, cond_name, design, T0

ap = argparse.ArgumentParser()
ap.add_argument('seed', type=int); ap.add_argument('out')
ap.add_argument('--ntrials', type=int, default=0); ap.add_argument('--dt', type=float, default=0.1)
ap.add_argument('--port', type=int, default=8660); ap.add_argument('--chunk', type=int, default=50)
ap.add_argument('--vm', action='store_true')
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
D = design()
CELL = dict(R_MOhm=D['cell']['R_MOhm'], C_pF=D['cell']['C_pF'])
KIN = dict(AMPA=dict(E=0.0, rise=0.5, decay=3.0), GABA=dict(E=D['E_GABA'], rise=0.5, decay=10.0))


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


def receptor(src, dst, g, delay, nt='AMPA'):
    k = KIN[nt]
    b = NES.Shapes.Box.Configuration(); b.Name = '%s_%s_%s_box' % (src['name'], dst['name'], nt)
    b.CenterPosition_um, b.Dimensions_um, b.Rotation_rad = dst['pos'], [0.1, 0.1, 0.1], [0, 0, 0]; b = sim.AddBox(b)
    c = NES.Models.Connections.LIFCReceptor.Configuration(); c.Name = '%s_%s_%s' % (src['name'], dst['name'], nt)
    c.SourceCompartment, c.DestinationCompartment = src['axon'], dst['soma']
    c.Neurotransmitter = nt; c.ReversalPotential_mV = k['E']; c.PSPRise_ms, c.PSPDecay_ms = k['rise'], k['decay']
    c.PeakConductance_nS = float(g); c.Weight = 1.0; c.OnsetDelay_ms = float(delay)
    c.STDP_Method = 'None'; c.STDP_A_pos = c.STDP_A_neg = c.STDP_Tau_pos = c.STDP_Tau_neg = 0; c.STDP_Shift = 0.01
    c.voltage_gated = False; c.ReceptorMorphology = b.ID; sim.AddLIFCReceptor(c)
    return dict(src=src['name'], dst=dst['name'], nt=nt, g=float(g), delay=float(delay), E=k['E'])


def vm_trials():
    L = [('B', None)] * 10 + [('A', None)] * 5 + [('pair', -8)] * 5 + [('pair', 8)] * 5; tr = []
    for k, dt in L:
        t = dict(kind=k, dt=dt)
        nom = {'A': (T0, np.nan, np.nan), 'B': (np.nan, T0, np.nan)}.get(k) or (T0, T0 + dt, np.nan)
        for a, x in zip(ARMS, nom): t['t' + a] = float(x)
        tr.append(t)
    return tr


# ---- build
trials = vm_trials() if A.vm else make_trials(A.seed)
n_all = len(trials); NZ = all_noise(A.seed, n_all)
n = A.ntrials or n_all
client = connect()
sc = NES.Simulation.Configuration(); sc.Name = 'c03_bl_s%d%s' % (A.seed, '_vm' if A.vm else ''); sc.Seed = A.seed
sim = client.CreateSimulation(sc)
sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True)
sim.SetSTDP(_DoSTDP=False)
pos_i = [0]
arm = {a: neuron('arm' + a) for a in ARMS}
inn, recs = {}, []
for name, a in INTERNEURONS.items():
    inn[name] = neuron(name); recs.append(receptor(arm[a], inn[name], D['GIN'], D['dIN'], 'AMPA'))
cells, noise_cells = {}, []
for b, cl in OUTPUTS.items():
    for ci, c in enumerate(cl):
        d = neuron('%s_c%d' % (b, ci)); cells[(b, ci)] = d
        recs.append(receptor(arm[c['E']], d, D['GE'], D['dE'], 'AMPA'))
        if c['I']: recs.append(receptor(inn[c['I']], d, D[c['gI']], D[c['dI']], 'GABA'))
        for k, arr in enumerate(NZ[(b, ci)]):
            nzc = neuron('%s_c%d_nz%d' % (b, ci, k)); noise_cells.append((nzc, arr))
            recs.append(receptor(nzc, d, NOISE['g_nS'], NOISE['delay_ms'], 'AMPA'))
print('built %d neurons, %d receptors' % (len(arm) + len(inn) + len(cells) + len(noise_cells), len(recs)), flush=True)
sim.RecordAll(-1)


def events(i0, i1):
    ev = []
    for i in range(i0, i1):
        t0 = i * TRIAL_MS; tr = trials[i]
        for a in ARMS:
            if np.isfinite(tr['t' + a]): ev.append((t0 + tr['t' + a], arm[a]['id']))
        if A.vm: continue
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

idmap = {str(d['id']): '%s_c%d' % k for k, d in cells.items()}
idmap.update({str(d['id']): 'arm' + a for a, d in arm.items()}); idmap.update({str(d['id']): k for k, d in inn.items()})
spk = {}
for nid, ts in data.items():
    if isinstance(ts, dict): ts = ts.get('tSpike_ms', [])
    if nid in idmap: spk[idmap[nid]] = [float(t) for t in ts]
tj = [dict(id=i, t_on_ms=i * TRIAL_MS, arm=b, condition=cond_name(trials[i]), expected=None,
           readout=['%s_c%d' % (b, ci) for ci in range(len(OUTPUTS[b]))], meta={a: trials[i]['t' + a] for a in ARMS})
      for i in range(n) for b in OUTPUTS]
json.dump(dict(trials=tj), open(os.path.join(A.out, 'trials.json'), 'w'))
json.dump(spk, open(os.path.join(A.out, 'spikes.json'), 'w'))
if A.vm:
    rr = sim.GetRecording(); R = rr.get('Recording', rr)
    keep = {str(d['id']): nm for nm, d in [(('%s_c%d' % k), d) for k, d in cells.items()] + list(inn.items())}
    vm = {keep[i]: v.get('Vm_mV') for i, v in R['neurons'].items() if i in keep}
    json.dump(dict(t_ms=R['t_ms'], vm=vm), open(os.path.join(A.out, 'vm.json'), 'w'))
    print('Vm recorded: %d samples, %d cells' % (len(R['t_ms']), len(vm)))
json.dump(dict(seed=A.seed, vm_mode=A.vm, ntrials=n, dt=A.dt, design=D, cell=CELL, noise=NOISE, receptors=recs, n_events=n_ev,
               wall_s=time.time() - t_wall, sim_ms=n * TRIAL_MS, arm_spikes={a: len(spk.get('arm' + a, [])) for a in ARMS},
               in_spikes={k: len(spk.get(k, [])) for k in inn}),
          open(os.path.join(A.out, 'run_meta.json'), 'w'), indent=1)
print('done: wall %.1f s, %d input events, arms %s' % (time.time() - t_wall, n_ev, {a: len(spk.get('arm' + a, [])) for a in ARMS}))
