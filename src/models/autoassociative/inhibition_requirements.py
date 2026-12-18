#!../../../venv/bin/python
'''
Measures, in NES, the conductances that the interneuron pathways of the
autoassociative example must deliver. They turn the pathways' jobs into numbers
that labels can test on a grown Netmorph connectome, as RETRIEVALPEAKCONDUCTANCEATMAXWEIGHT
(27.44 nS, from LIFtest.py) does for Pyr->Pyr.

Experiment "threshold": the smallest total AMPA peak conductance, at weight 1.0, that
makes a target cell spike after one synchronous presynaptic volley. Measured for the
interneuron and the principal (pyramidal) cell, with the LIFC parameters NES gives
Netmorph-grown cells (NetmorphManagerThread.cpp, LIFCNeuronPars).

Experiment "suppression": a principal cell receives an AMPA volley of g_E at t0 and a
GABA volley of g_I at t0+dt. The smallest g_I that keeps it from spiking, for several
g_E (multiples of its own threshold) and delays dt. dt > 0 means inhibition arrives later.

Each test unit is a source cell (spiked by SetSpecificAPTimes) and a target cell joined
by one NetmorphLIFCReceptor whose receptor quantity sets the conductance: units do not
interact, so one simulation holds all of them. Receptor constants are NES's Netmorph
defaults: AMPA 0.02 nS per receptor (49 per synapse = 0.98 nS), GABA 0.08 nS per
receptor (10 per synapse = 0.8 nS), hillock distance 100 um, 1 m/s, 1 ms synaptic delay.

Run from src/models/autoassociative (needs NES; uses the saved BrainGenix login):
    ./inhibition_requirements.py -exp threshold -out <folder>
    ./inhibition_requirements.py -exp suppression -gthr <principal threshold nS> -out <folder>
'''

scriptversion = '0.1.0'

import argparse
import json
import os
import subprocess
from datetime import datetime

import numpy as np

import vbpcommon as vbp
import BrainGenix.NES as NES

Parser = argparse.ArgumentParser(description='Conductance requirements of the interneuron pathways')
Parser.add_argument('-Host', default='localhost', type=str, help='Host to connect to')
Parser.add_argument('-Port', default=8000, type=int, help='Port number to connect to')
Parser.add_argument('-UseHTTPS', default=False, type=bool, help='Enable or disable HTTPS')
Parser.add_argument('-ExpsDB', default='./ExpsDB.json', type=str, help='Path to experiments database JSON file')
vbp.AddLoginArgs(Parser)
Parser.add_argument('-exp', required=True, choices=['threshold', 'suppression'], help='Which experiment')
Parser.add_argument('-out', required=True, type=str, help='Folder for the results (made if missing)')
Parser.add_argument('-Dt', default=0.1, type=float, help='Simulation step in ms')
Parser.add_argument('-T', default=80.0, type=float, help='Simulated time in ms')
Parser.add_argument('-t0', default=20.0, type=float, help='Time of the excitatory volley in ms')
Parser.add_argument('-gmax', default=60.0, type=float, help='threshold: largest AMPA conductance tried, nS')
Parser.add_argument('-gstep', default=0.5, type=float, help='threshold: conductance step, nS')
Parser.add_argument('-gthr', default=0.0, type=float, help='suppression: principal-cell threshold in nS (from the threshold experiment)')
Parser.add_argument('-Emult', default='1.0,1.5,2.0,3.0', type=str, help='suppression: g_E as multiples of -gthr')
Parser.add_argument('-dts', default='-4,-2,0,1,2,3,5', type=str, help='suppression: GABA volley delays after t0, ms')
Parser.add_argument('-gImax', default=100.0, type=float, help='suppression: largest GABA conductance tried, nS')
Parser.add_argument('-gIstep', default=4.0, type=float, help='suppression: GABA conductance step, nS')
Args = Parser.parse_args()

# ---- NES defaults for Netmorph-grown networks (BrainGenix-NES NetmorphManagerThread.cpp)
AMPA_G_PER_RECEPTOR = 0.02  # nS
GABA_G_PER_RECEPTOR = 0.08  # nS
HILLOCK_UM = 100.0
VELOCITY_MPS = 1.0
SYN_DELAY_MS = 1.0

def neuron_pars(celltype: str) -> dict:
    p = dict(
        Vrest=-70, Vreset=-55, Vth=-50, R_m=100, C_m=100, refractory=2, spikedep=30,
        E_AHP=-90,
        fAHP=(2.5, 30, 3.0, 5.0, 1.5),
        sAHP=(30, 300, 1.0, 2.0, 0.3),
        fatigue=(300, 1000),
        ADP=(-20, 20, 200, 0.3, 2, 300, 0.3),
    )
    if celltype == 'interneuron':  # NES: interneuron = principal without sAHP and ADP
        p['sAHP'] = (30, 300, 0.0, 0.0, 0.3)
        a = list(p['ADP']); a[3] = 0.0; p['ADP'] = tuple(a)
    return p

def git_commit(path: str) -> str:
    try:
        return subprocess.run(['git', '-C', path, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    except Exception:
        return ''

DBdata = vbp.InitExpDB(Args.ExpsDB, 'InhibitionRequirements', scriptversion, _initIN={}, _initOUT={})
ClientCfg, ClientInstance = vbp.ClientFromArgs(DBdata, Args)
SimulationCfg, MySim = vbp.NewSimulation(DBdata, ClientInstance, 'InhibitionRequirements-'+Args.exp)
MySim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True)  # as gen_autonm_labels.py does
MySim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=(Args.Dt > 0.2))
MySim.SetSTDP(_DoSTDP=False)

# ---- Builders. Shapes and compartments go in batches; neurons and receptors one by one.

class Cell:
    pass

def make_cells(specs: list) -> list:
    '''specs: list of (name, celltype, x_um). Returns Cell objects with .neuron (NES object).'''
    spheres, cyls_d, cyls_a = [], [], []
    for name, celltype, x in specs:
        S = NES.Shapes.Sphere.Configuration(); S.Name = name+'_Soma'
        S.Radius_um = 10 if celltype == 'principal' else 5
        S.Center_um = [x, 0, 0]
        spheres.append(S)
        D = NES.Shapes.Cylinder.Configuration(); D.Name = name+'_Dendrite'
        D.Point1Position_um = [x, 15, 0]; D.Point2Position_um = [x, 60, 0]
        D.Point1Radius_um = 3; D.Point2Radius_um = 2
        cyls_d.append(D)
        A = NES.Shapes.Cylinder.Configuration(); A.Name = name+'_Axon'
        A.Point1Position_um = [x, -15, 0]; A.Point2Position_um = [x, -60, 0]
        A.Point1Radius_um = 2; A.Point2Radius_um = 1
        cyls_a.append(A)
    sph_ids = [o.ID for o in MySim.AddSpheres(spheres)]
    d_ids = [o.ID for o in MySim.AddCylinders(cyls_d)]
    a_ids = [o.ID for o in MySim.AddCylinders(cyls_a)]

    comps = []
    for i, (name, celltype, x) in enumerate(specs):
        p = neuron_pars(celltype)
        for part, shape in (('Soma', sph_ids[i]), ('Dendrite', d_ids[i]), ('Axon', a_ids[i])):
            C = NES.Models.Compartments.LIFC.Configuration(); C.Name = name+'_'+part+'_LIFC'
            C.RestingPotential_mV = p['Vrest']; C.ResetPotential_mV = p['Vreset']; C.SpikeThreshold_mV = p['Vth']
            C.MembraneResistance_MOhm = p['R_m']; C.MembraneCapacitance_pF = p['C_m']
            C.AfterHyperpolarizationAmplitude_mV = p['E_AHP']; C.Shape = shape
            comps.append(C)
    comp_ids = [o.ID for o in MySim.AddLIFCCompartments(comps)]

    cells = []
    for i, (name, celltype, x) in enumerate(specs):
        p = neuron_pars(celltype)
        soma, dend, axon = comp_ids[3*i:3*i+3]
        N = NES.Models.Neurons.LIFC.Configuration(); N.Name = name
        N.SomaIDs = [soma]; N.DendriteIDs = [dend]; N.AxonIDs = [axon]
        N.RestingPotential_mV = p['Vrest']; N.ResetPotential_mV = p['Vreset']; N.SpikeThreshold_mV = p['Vth']
        N.MembraneResistance_MOhm = p['R_m']; N.MembraneCapacitance_pF = p['C_m']
        N.RefractoryPeriod_ms = p['refractory']; N.SpikeDepolarization_mV = p['spikedep']
        N.UpdateMethod = 'ExpEulerCm'; N.ResetMethod = 'ToVm'
        N.AfterHyperpolarizationReversalPotential_mV = p['E_AHP']
        (N.FastAfterHyperpolarizationRise_ms, N.FastAfterHyperpolarizationDecay_ms, N.FastAfterHyperpolarizationPeakConductance_nS,
         N.FastAfterHyperpolarizationMaxPeakConductance_nS, N.FastAfterHyperpolarizationHalfActConstant) = p['fAHP']
        (N.SlowAfterHyperpolarizationRise_ms, N.SlowAfterHyperpolarizationDecay_ms, N.SlowAfterHyperpolarizationPeakConductance_nS,
         N.SlowAfterHyperpolarizationMaxPeakConductance_nS, N.SlowAfterHyperpolarizationHalfActConstant) = p['sAHP']
        N.AfterHyperpolarizationSaturationModel = 'clip'
        N.FatigueThreshold, N.FatigueRecoveryTime_ms = p['fatigue']
        (N.AfterDepolarizationReversalPotential_mV, N.AfterDepolarizationRise_ms, N.AfterDepolarizationDecay_ms,
         N.AfterDepolarizationPeakConductance_nS, N.AfterDepolarizationSaturationMultiplier,
         N.AfterDepolarizationRecoveryTime_ms, N.AfterDepolarizationDepletion) = p['ADP']
        N.AfterDepolarizationSaturationModel = 'clip'
        N.AdaptiveThresholdDiffPerSpike = 0.2; N.AdaptiveTresholdRecoveryTime_ms = 50
        N.AdaptiveThresholdDiffPotential_mV = 10; N.AdaptiveThresholdFloor_mV = p['Vth']
        N.AdaptiveThresholdFloorDeltaPerSpike_mV = 1.0; N.AdaptiveThresholdFloorRecoveryTime_ms = 500
        c = Cell(); c.name = name; c.celltype = celltype; c.x = x
        c.soma, c.dend, c.axon = soma, dend, axon
        c.neuron = MySim.AddLIFCNeuron(N)
        cells.append(c)
    return cells

box_count = 0
def connect(src: Cell, dst: Cell, transmitter: str, quantity: int):
    global box_count
    B = NES.Shapes.Box.Configuration(); B.Name = 'syn%d' % box_count; box_count += 1
    B.CenterPosition_um = [dst.x, 40, 0]; B.Dimensions_um = [0.5, 0.5, 0.5]; B.Rotation_rad = [0, 0, 0]
    box = MySim.AddBox(B).ID
    R = NES.Models.Connections.NetmorphLIFCReceptor.Configuration()
    R.Name = '%s_%s_%s' % (src.name, dst.name, transmitter)
    R.SourceCompartment = src.axon; R.DestinationCompartment = dst.dend
    R.Neurotransmitter = transmitter
    if transmitter == 'AMPA':
        R.ReversalPotential_mV = 0; R.PSPRise_ms = 0.5; R.PSPDecay_ms = 3.0; R.ReceptorPeakConductance_nS = AMPA_G_PER_RECEPTOR
    else:
        R.ReversalPotential_mV = -70; R.PSPRise_ms = 0.5; R.PSPDecay_ms = 10.0; R.ReceptorPeakConductance_nS = GABA_G_PER_RECEPTOR
    R.ReceptorQuantity = int(quantity)
    R.HillocDistance_um = HILLOCK_UM; R.Velocity_mps = VELOCITY_MPS; R.SynapticDelay_ms = SYN_DELAY_MS
    R.voltage_gated = False
    R.Weight = 1.0
    R.STDP_Method = 'None'; R.STDP_A_pos = 0; R.STDP_A_neg = 0; R.STDP_Tau_pos = 0; R.STDP_Tau_neg = 0; R.STDP_Shift = 0
    R.ReceptorMorphology = box
    return MySim.AddNetmorphLIFCReceptor(R)

def spikes_by_neuron(spikes_dict: dict) -> dict:
    '''NES GetSpikeTimes -> {neuron ID: [t_ms, ...]}'''
    st = spikes_dict['SpikeTimes']
    out = {}
    if isinstance(st, dict) and 't_ms' in st and 'neuron_id' in st:
        for t, n in zip(st['t_ms'], st['neuron_id']):
            out.setdefault(int(n), []).append(float(t))
    elif isinstance(st, dict):
        for k, v in st.items():  # {"<neuron ID>": {"tSpike_ms": [...]}}
            ts = v['tSpike_ms'] if isinstance(v, dict) else v
            out[int(k)] = [float(t) for t in ts]
    else:
        raise RuntimeError('Unknown SpikeTimes format: '+str(type(st)))
    return out

# ---- Build the experiment

units = []  # one dict per target: its parameters and, after the run, its spikes
stim = []   # (t_ms, neuron ID)

if Args.exp == 'threshold':
    gvals = np.round(np.arange(Args.gstep, Args.gmax+1e-9, Args.gstep), 3)
    src_spec = [('SrcE', 'principal', 0)]
    tgt_spec = []
    for celltype in ('interneuron', 'principal'):
        for g in gvals:
            tgt_spec.append(('T_%s_%g' % (celltype, g), celltype, 200*(len(tgt_spec)+1)))
    cells = make_cells(src_spec+tgt_spec)
    src, targets = cells[0], cells[1:]
    print('Made %d cells' % len(cells))
    for c, (name, celltype, x) in zip(targets, tgt_spec):
        g = float(name.split('_')[-1])
        q = int(round(g/AMPA_G_PER_RECEPTOR))
        connect(src, c, 'AMPA', q)
        units.append({'celltype': celltype, 'g_E_nS': q*AMPA_G_PER_RECEPTOR, 'id': c.neuron.ID})
    stim.append((Args.t0, src.neuron.ID))

else:
    if Args.gthr <= 0:
        raise SystemExit('-gthr (principal threshold, nS) is needed for the suppression experiment')
    Emults = [float(v) for v in Args.Emult.split(',')]
    dts = [float(v) for v in Args.dts.split(',')]
    gIvals = np.round(np.arange(0, Args.gImax+1e-9, Args.gIstep), 3)
    src_spec = [('SrcE', 'principal', 0)] + [('SrcI_%g' % dt, 'interneuron', -200*(i+1)) for i, dt in enumerate(dts)]
    tgt_spec, tgt_par = [], []
    for m in Emults:
        for dt in dts:
            for gI in gIvals:
                tgt_spec.append(('T_%g_%g_%g' % (m, dt, gI), 'principal', 200*(len(tgt_spec)+1)))
                tgt_par.append((m, dt, gI))
    cells = make_cells(src_spec+tgt_spec)
    srcE, srcI, targets = cells[0], cells[1:1+len(dts)], cells[1+len(dts):]
    print('Made %d cells' % len(cells))
    for c, (m, dt, gI) in zip(targets, tgt_par):
        qE = int(round(m*Args.gthr/AMPA_G_PER_RECEPTOR))
        connect(srcE, c, 'AMPA', qE)
        qI = int(round(gI/GABA_G_PER_RECEPTOR))
        if qI > 0:
            connect(srcI[dts.index(dt)], c, 'GABA', qI)
        units.append({'E_mult': m, 'g_E_nS': qE*AMPA_G_PER_RECEPTOR, 'dt_ms': dt,
                      'g_I_nS': qI*GABA_G_PER_RECEPTOR, 'id': c.neuron.ID})
    stim.append((Args.t0, srcE.neuron.ID))
    for i, dt in enumerate(dts):
        stim.append((Args.t0+dt, srcI[i].neuron.ID))

print('Made %d receptors' % box_count)
MySim.SetSpecificAPTimes(stim)
MySim.RecordAll(-1)
MySim.RunAndWait(Runtime_ms=Args.T, Dt_ms=Args.Dt, timeout_s=600.0)
spikes = spikes_by_neuron(MySim.GetSpikeTimes())

for u in units:
    ts = spikes.get(u['id'], [])
    u['spikes_ms'] = ts
    u['spiked'] = len(ts) > 0
src_spikes = {k: v for k, v in spikes.items() if k not in {u['id'] for u in units}}

# ---- Summaries

summary = {}
if Args.exp == 'threshold':
    for celltype in ('interneuron', 'principal'):
        us = sorted([u for u in units if u['celltype'] == celltype], key=lambda u: u['g_E_nS'])
        fired = [u['g_E_nS'] for u in us if u['spiked']]
        thr = min(fired) if fired else None
        # monotonic check: every conductance above the threshold should fire
        nonmono = [u['g_E_nS'] for u in us if thr is not None and u['g_E_nS'] >= thr and not u['spiked']]
        first = next((u for u in us if u['spiked']), None)
        summary[celltype] = {'threshold_nS': thr, 'nonmonotonic_nS': nonmono,
                             'latency_ms_at_threshold': (first['spikes_ms'][0]-Args.t0) if first else None,
                             'latency_ms_at_2x': next(((u['spikes_ms'][0]-Args.t0) for u in us if thr and u['g_E_nS'] >= 2*thr and u['spiked']), None)}
else:
    rows = []
    for m in sorted(set(u['E_mult'] for u in units)):
        for dt in sorted(set(u['dt_ms'] for u in units)):
            us = sorted([u for u in units if u['E_mult'] == m and u['dt_ms'] == dt], key=lambda u: u['g_I_nS'])
            silent = [u['g_I_nS'] for u in us if not u['spiked']]
            need = min(silent) if silent else None
            nonmono = [u['g_I_nS'] for u in us if need is not None and u['g_I_nS'] >= need and u['spiked']]
            rows.append({'E_mult': m, 'g_E_nS': us[0]['g_E_nS'], 'dt_ms': dt, 'g_I_needed_nS': need,
                         'fires_without_inhibition': us[0]['spiked'], 'nonmonotonic_nS': nonmono})
    summary['table'] = rows

os.makedirs(Args.out, exist_ok=True)
stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
record = {
    'script': 'inhibition_requirements.py', 'version': scriptversion, 'run': stamp,
    'args': {k: v for k, v in vars(Args).items() if k not in ('password',)},
    'bec_commit': git_commit('.'), 'nes_commit': git_commit(os.path.expanduser('~/src/BrainGenix-NES')),
    'constants': {'AMPA_nS_per_receptor': AMPA_G_PER_RECEPTOR, 'GABA_nS_per_receptor': GABA_G_PER_RECEPTOR,
                  'hillock_um': HILLOCK_UM, 'velocity_mps': VELOCITY_MPS, 'syn_delay_ms': SYN_DELAY_MS,
                  'neuron_pars': {t: neuron_pars(t) for t in ('principal', 'interneuron')}},
    'source_spikes': src_spikes, 'summary': summary, 'units': units,
}
outfile = os.path.join(Args.out, '%s-%s.json' % (Args.exp, stamp))
with open(outfile, 'w') as f:
    json.dump(record, f, indent=1)
print(json.dumps(summary, indent=1))
print('Written: '+outfile)
