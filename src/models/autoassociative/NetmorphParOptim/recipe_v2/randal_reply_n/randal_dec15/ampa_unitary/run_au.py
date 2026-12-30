"""ampa-unitary-I: unitary EPSP of one CA3 pyramid pair in NES (new stack), recipe conversion template. See PREREG.md (frozen).
Usage: run_au.py <port> <outdir>. Writes <outdir>/result.json and vm.npz; saves the NES model as au-unitary-<stamp>."""
import sys, os, json, time, glob
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack')
import nes_lib as L
sys.path.append('/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack'); import bgx_meta as BM  # stored-item metadata, a4 only (no-op on a3)
import BrainGenix.NES as NES

port, outdir = int(sys.argv[1]), sys.argv[2]; os.makedirs(outdir, exist_ok=True)
stamp = time.strftime('%Y%m%d-%H%M%S'); T_SPIKE, T_RUN, DT = 20.0, 300.0, 0.1
# converter 'principal' defaults (NetmorphManagerThread.cpp LIFCNeuronPars, NES ba758ff6a)
P = dict(Vrest=-70., Vreset=-55., Vth=-50., R_MOhm=100., C_pF=100., tref=2.)
AMPA = dict(nt='AMPA', E=0., rise=0.5, decay=3.0, vg=False, q=49, g1=20e-3)
NMDA = dict(nt='NMDA', E=0., rise=2.0, decay=100., vg=True, q=11, g1=50e-3)

def neuron(B, name, p):
    s = B.sphere(name + '_Soma', p); a = B.cyl(name + '_Axon', p, [p[0] + 10, p[1], p[2]], 1, 1)
    sc_, ac_ = B.comp(name + '_Soma_LIFC', s.ID, P), B.comp(name + '_Axon_LIFC', a.ID, P)
    c = NES.Models.Neurons.LIFC.Configuration(); c.Name = name
    c.SomaIDs, c.DendriteIDs, c.AxonIDs = [sc_.ID], [], [ac_.ID]
    c.RestingPotential_mV, c.ResetPotential_mV, c.SpikeThreshold_mV = P['Vrest'], P['Vreset'], P['Vth']
    c.MembraneResistance_MOhm, c.MembraneCapacitance_pF = P['R_MOhm'], P['C_pF']
    c.RefractoryPeriod_ms = P['tref']; c.SpikeDepolarization_mV = 30
    c.UpdateMethod, c.ResetMethod = 'ExpEulerCm', 'ToVm'
    c.AfterHyperpolarizationReversalPotential_mV = -90
    c.FastAfterHyperpolarizationRise_ms, c.FastAfterHyperpolarizationDecay_ms = 2.5, 30
    c.FastAfterHyperpolarizationPeakConductance_nS, c.FastAfterHyperpolarizationMaxPeakConductance_nS = 3.0, 5.0
    c.FastAfterHyperpolarizationHalfActConstant = 1.5
    c.SlowAfterHyperpolarizationRise_ms, c.SlowAfterHyperpolarizationDecay_ms = 30, 300
    c.SlowAfterHyperpolarizationPeakConductance_nS, c.SlowAfterHyperpolarizationMaxPeakConductance_nS = 1.0, 2.0
    c.SlowAfterHyperpolarizationHalfActConstant = 0.3; c.AfterHyperpolarizationSaturationModel = 'clip'
    c.FatigueThreshold, c.FatigueRecoveryTime_ms = 300, 1000
    c.AfterDepolarizationReversalPotential_mV, c.AfterDepolarizationRise_ms, c.AfterDepolarizationDecay_ms = -20, 20, 200
    c.AfterDepolarizationPeakConductance_nS, c.AfterDepolarizationSaturationMultiplier = 0.3, 2.0
    c.AfterDepolarizationRecoveryTime_ms, c.AfterDepolarizationDepletion = 300, 0.3; c.AfterDepolarizationSaturationModel = 'clip'
    c.AdaptiveThresholdDiffPerSpike, c.AdaptiveTresholdRecoveryTime_ms, c.AdaptiveThresholdDiffPotential_mV = 0.2, 50, 10
    c.AdaptiveThresholdFloor_mV, c.AdaptiveThresholdFloorDeltaPerSpike_mV, c.AdaptiveThresholdFloorRecoveryTime_ms = P['Vth'], 1.0, 500
    n = B.sim.AddLIFCNeuron(c); return dict(id=n.ID, soma=sc_.ID, axon=ac_.ID, pos=list(map(float, p)), name=name)

def synapse(B, src, dst, kin, w, g1, tag):
    b = B._box('%s_%s%s_box' % (src['name'], dst['name'], tag), dst['pos'])
    c = NES.Models.Connections.NetmorphLIFCReceptor.Configuration(); c.Name = '%s_%s%s' % (src['name'], dst['name'], tag)
    c.SourceCompartment, c.DestinationCompartment = src['axon'], dst['soma']
    c.Neurotransmitter = kin['nt']; c.ReversalPotential_mV = kin['E']; c.PSPRise_ms, c.PSPDecay_ms = kin['rise'], kin['decay']
    c.ReceptorPeakConductance_nS = float(g1); c.ReceptorQuantity = int(kin['q'])
    c.HillocDistance_um, c.Velocity_mps, c.SynapticDelay_ms = 100.0, 1.0, 1.0   # new stack: no v/1000 workaround
    c.voltage_gated = kin['vg']; c.Weight = float(w)
    c.STDP_Method = 'None'; c.STDP_A_pos = c.STDP_A_neg = c.STDP_Tau_pos = c.STDP_Tau_neg = 0; c.STDP_Shift = 0.01
    c.ReceptorMorphology = b.ID; return B.sim.AddNetmorphLIFCReceptor(c)

# pair table: (n_syn, weight, with_nmda, ampa_g1, nmda_g1, label)
W = [0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0]
PAIRS = [(n, w, nm, AMPA['g1'], NMDA['g1'], 'n%d_w%g_%s' % (n, w, 'AN' if nm else 'A')) for n in (1, 2) for w in W for nm in (True, False)]
PAIRS += [(1, 1.0, True, 4e-3, 10e-3, 'equiv_n1_w1_g4pS_AN'), (1, 1.0, False, 4e-3, 10e-3, 'equiv_n1_w1_g4pS_A')]

c = L.connect(port)
sc = NES.Simulation.Configuration(); sc.Name = 'au-unitary-' + stamp; sc.Seed = 0; sim = c.CreateSimulation(sc)
sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
B = L.Builder(sim, P); info = []
for i, (n, w, nm, ga, gn, lab) in enumerate(PAIRS):
    pre = neuron(B, 'pre%02d' % i, [0, 60 * i, 0]); post = neuron(B, 'post%02d' % i, [300, 60 * i, 0])
    for k in range(n):
        synapse(B, pre, post, AMPA, w, ga, '_A%d' % k)
        if nm: synapse(B, pre, post, NMDA, w, gn, '_N%d' % k)
    info.append(dict(label=lab, n=n, w=w, nmda=nm, ampa_g_syn_nS=ga * AMPA['q'], nmda_g_syn_nS=gn * NMDA['q'], pre=pre['id'], post=post['id']))
sim.RecordAll(-1)   # every step
r = sim.SetSpecificAPTimes([[T_SPIKE, x['pre']] for x in info]); t0 = time.time()
sim.RunAndWait(Runtime_ms=T_RUN, Dt_ms=DT, timeout_s=3600.0); run_s = time.time() - t0
sp = sim.GetSpikeTimes()['SpikeTimes'] or {}
def spikes(nid):
    ts = sp.get(str(nid), []); ts = ts.get('tSpike_ms', []) if isinstance(ts, dict) else ts; return [float(x) for x in ts]
R = sim.GetRecording(); rec = R.get('Recording', R); neu = rec['neurons']; tt = np.array(rec['t_ms'], float)
vm = {}
for x in info:
    v = np.array(neu[str(x['post'])]['Vm_mV'], float); vm[x['label']] = v
    base = float(np.median(v[(tt > 5) & (tt < T_SPIKE)])); dv = v - base; m = tt > T_SPIKE; k = int(np.argmax(np.where(m, dv, -1e9))); A = float(dv[k])
    i10 = int(np.argmax(m & (dv >= 0.1 * A))); i90 = int(np.argmax(m & (dv >= 0.9 * A))); tail = np.where(dv[k:] <= A / np.e)[0]
    x.update(base_mV=base, amp_mV=A, t_peak_from_spike_ms=float(tt[k] - T_SPIKE), rise10_90_ms=float(tt[i90] - tt[i10]),
             decay_1e_ms=float(tt[k + tail[0]] - tt[k]) if tail.size else None, post_spikes=spikes(x['post']), pre_spikes=spikes(x['pre']))
name = 'au-unitary-' + stamp; ms = sim.ModelSave(name, **BM.kw('ampa-unitary', 0, 'au-unitary', parameters=dict(stamp=stamp)))
hits = []
for _ in range(60):
    hits = glob.glob('/var/lib/BrainGenix/NES/*/Models/' + name)
    if hits: break
    time.sleep(1)
res = dict(stamp=stamp, port=port, dt_ms=DT, t_spike_ms=T_SPIKE, run_ms=T_RUN, run_s=run_s, n_t=int(tt.size), setspecific=str(r),
           modelsave=str(ms), model_path=hits[0] if hits else None, pairs=info)
json.dump(res, open(os.path.join(outdir, 'result.json'), 'w'), indent=1)
np.savez_compressed(os.path.join(outdir, 'vm.npz'), t_ms=tt, **vm)
for x in info: print('%-24s amp %.4f mV  tpk %.2f  rise %.2f  decay %s  post_spk %d  pre_spk %d' % (x['label'], x['amp_mV'], x['t_peak_from_spike_ms'], x['rise10_90_ms'], x['decay_1e_ms'], len(x['post_spikes']), len(x['pre_spikes'])))
print('model', res['model_path'], 'run_s', round(run_s, 1))
