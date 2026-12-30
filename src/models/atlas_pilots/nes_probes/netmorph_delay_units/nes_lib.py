"""c04 NES helpers (pattern from c03 run_nes.py): LIFC neurons with soma + axon shapes, stamped LIFCReceptors and
NetmorphLIFCReceptors (delay = SynapticDelay + HillocDistance / Velocity, computed by NES, Simulation.cpp:305)."""
import sys, os, time
sys.path.insert(0, '/home/johnjose/BrainGenix/wt/bec-pong/PythonClient')
import BrainGenix.NES as NES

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


def connect(port):
    cfg = NES.Client.Configuration(); cfg.Mode = NES.Client.Modes.Remote; cfg.Host = 'localhost'; cfg.Port = port
    cfg.UseHTTPS = False; cfg.AuthenticationMethod = NES.Client.Authentication.Password
    cfg.Username, cfg.Password = _login(cfg.Host, cfg.Port)   # run time: env, else credentials file
    c = NES.Client.Client(cfg); assert c.IsReady(), 'client not ready'; return c

class Builder:
    def __init__(self, sim, cell):
        self.sim, self.cell = sim, cell
    def sphere(self, name, p, r=5.0):
        s = NES.Shapes.Sphere.Configuration(); s.Name, s.Radius_um, s.Center_um = name, r, list(map(float, p)); return self.sim.AddSphere(s)
    def cyl(self, name, p1, p2, r1=1.0, r2=1.0):
        a = NES.Shapes.Cylinder.Configuration(); a.Name = name
        a.Point1Position_um, a.Point2Position_um, a.Point1Radius_um, a.Point2Radius_um = list(map(float, p1)), list(map(float, p2)), r1, r2
        return self.sim.AddCylinder(a)
    def comp(self, name, shape, cell):
        c = NES.Models.Compartments.LIFC.Configuration(); c.Name = name
        c.RestingPotential_mV, c.ResetPotential_mV, c.SpikeThreshold_mV = cell['Vrest'], cell['Vreset'], cell['Vth']
        c.MembraneResistance_MOhm, c.MembraneCapacitance_pF = cell['R_MOhm'], cell['C_pF']
        c.AfterHyperpolarizationAmplitude_mV = -90; c.Shape = shape; return self.sim.AddLIFCCompartment(c)
    def neuron(self, name, p, axon_to=None, cell=None):
        cell = cell or self.cell
        s = self.sphere(name + '_Soma', p)
        a = self.cyl(name + '_Axon', p, axon_to or [p[0] + 10, p[1], p[2]], 1, 1)
        sc_, ac_ = self.comp(name + '_Soma_LIFC', s.ID, cell), self.comp(name + '_Axon_LIFC', a.ID, cell)
        c = NES.Models.Neurons.LIFC.Configuration(); c.Name = name
        c.SomaIDs, c.DendriteIDs, c.AxonIDs = [sc_.ID], [], [ac_.ID]
        c.RestingPotential_mV, c.ResetPotential_mV, c.SpikeThreshold_mV = cell['Vrest'], cell['Vreset'], cell['Vth']
        c.MembraneResistance_MOhm, c.MembraneCapacitance_pF = cell['R_MOhm'], cell['C_pF']
        c.RefractoryPeriod_ms = cell['tref']; c.SpikeDepolarization_mV = 30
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
        n = self.sim.AddLIFCNeuron(c); return dict(id=n.ID, soma=sc_.ID, axon=ac_.ID, pos=list(map(float, p)), name=name)
    def _box(self, name, p):
        b = NES.Shapes.Box.Configuration(); b.Name = name
        b.CenterPosition_um, b.Dimensions_um, b.Rotation_rad = p, [0.1, 0.1, 0.1], [0, 0, 0]; return self.sim.AddBox(b)
    def receptor(self, src, dst, g, delay, kin, tag=''):
        b = self._box('%s_%s%s_box' % (src['name'], dst['name'], tag), dst['pos'])
        c = NES.Models.Connections.LIFCReceptor.Configuration(); c.Name = '%s_%s%s' % (src['name'], dst['name'], tag)
        c.SourceCompartment, c.DestinationCompartment = src['axon'], dst['soma']
        c.Neurotransmitter = 'AMPA'; c.ReversalPotential_mV = kin['E']; c.PSPRise_ms, c.PSPDecay_ms = kin['rise'], kin['decay']
        c.PeakConductance_nS = float(g); c.Weight = 1.0; c.OnsetDelay_ms = float(delay)
        c.STDP_Method = 'None'; c.STDP_A_pos = c.STDP_A_neg = c.STDP_Tau_pos = c.STDP_Tau_neg = 0; c.STDP_Shift = 0.01
        c.voltage_gated = False; c.ReceptorMorphology = b.ID; self.sim.AddLIFCReceptor(c)
        return dict(kind='stamped', src=src['name'], dst=dst['name'], g=float(g), delay=float(delay))
    def nm_receptor(self, src, dst, g, hillock_um, velocity_param, syn_delay, kin, tag=''):
        b = self._box('%s_%s%s_box' % (src['name'], dst['name'], tag), dst['pos'])
        c = NES.Models.Connections.NetmorphLIFCReceptor.Configuration(); c.Name = '%s_%s%s' % (src['name'], dst['name'], tag)
        c.SourceCompartment, c.DestinationCompartment = src['axon'], dst['soma']
        c.Neurotransmitter = 'AMPA'; c.ReversalPotential_mV = kin['E']; c.PSPRise_ms, c.PSPDecay_ms = kin['rise'], kin['decay']
        c.ReceptorPeakConductance_nS = float(g); c.ReceptorQuantity = 1
        c.HillocDistance_um = float(hillock_um); c.Velocity_mps = float(velocity_param); c.SynapticDelay_ms = float(syn_delay)
        c.voltage_gated = False; c.Weight = 1.0
        c.STDP_Method = 'None'; c.STDP_A_pos = c.STDP_A_neg = c.STDP_Tau_pos = c.STDP_Tau_neg = 0; c.STDP_Shift = 0.01
        c.ReceptorMorphology = b.ID; self.sim.AddNetmorphLIFCReceptor(c)
        return dict(kind='netmorph', src=src['name'], dst=dst['name'], g=float(g), hillock_um=float(hillock_um), velocity_param=float(velocity_param), syn_delay=float(syn_delay))

def wait_idle(sim):
    while sim.GetStatus()['IsSimulating']: time.sleep(0.05)
