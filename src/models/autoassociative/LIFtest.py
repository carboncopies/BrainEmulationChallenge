#!../../../venv/bin/python
# LIFtest.py
# Randal A. Koene, 20250724

'''
This script tests the LIFCNeuron NES class.
The intention is to achieve the same functional response as in the
components/IF_with_stdp.py script.

With -Autoassociative it builds a small autoassociative network, saves it as a model,
and records how the network learns its patterns:

  cue, encode, cue, encode, cue, ...

Each cue stimulates half of the neurons of a pattern. The first one comes before any
encoding, so the recording shows recall before, during and after encoding. STDP is on
during encoding (with -STDP) and off during the cues, so that testing the memory does not
change it. The recording is stored in the shared NES storage, and its ID is printed.
README.md describes how to get it back for analysis.

  ./LIFtest.py -Autoassociative -STDP              build, save and record
  ./LIFtest.py -Autoassociative -STDP -Reload      record the saved model again
'''

scriptversion='0.2.0'

#import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
#from time import sleep
import argparse
import math
import json
import os

import vbpcommon as vbp
#from BrainGenix.BG_API import BG_API_Setup
#from NES_interfaces.KGTRecords import plot_recorded
import BrainGenix.NES as NES
import BrainGenix

Parser = argparse.ArgumentParser(description="LIFCNeuron test script")
Parser.add_argument("-Host", default="localhost", type=str, help="Host to connect to")
Parser.add_argument("-Port", default=8000, type=int, help="Port number to connect to")
Parser.add_argument("-UseHTTPS", default=False, type=bool, help="Enable or disable HTTPS")
Parser.add_argument("-ExpsDB", default="./ExpsDB.json", type=str, help="Path to experiments database JSON file")
Parser.add_argument("-STDP", action="store_true", help="Enable STDP")
Parser.add_argument("-Seed", default=0, type=int, help="Set random seed")
Parser.add_argument("-Reload", action="store_true", help="Reload saved model")
Parser.add_argument("-Burst", action="store_true", help="Burst input")
Parser.add_argument("-Long", action="store_true", help="Long burst driver")
Parser.add_argument("-Autoassociative", action="store_true", help="Autoassociative network")
Parser.add_argument("-Patterns", default=1, type=int, help="Number of patterns")
Parser.add_argument("-Dt", default=1.0, type=float, help="Simulation step size in ms")
Parser.add_argument("-T", type=float, help="Simulation time in ms")
Parser.add_argument("-modelname", default="LIFtest", type=str, help="Name under which the model is saved and reloaded")
Parser.add_argument("-Rounds", default=30, type=int, help="Autoassociative: number of encoding rounds, each followed by cues (-T overrides it). One pattern is recalled from about round 19")
Parser.add_argument("-CueSTDP", action="store_true", help="Autoassociative: leave STDP on during the cues")
Parser.add_argument("-Batch", default="", type=str, help="Autoassociative: name for recordings that belong together")
vbp.AddLoginArgs(Parser)
Args = Parser.parse_args()

# Initialize data collection for entry in DB file
DBdata = vbp.InitExpDB(
    Args.ExpsDB,
    'LIFCtest',
    scriptversion,
    _initIN = {
    },
    _initOUT = {
    })

ClientCfg, ClientInstance = vbp.ClientFromArgs(DBdata, Args)

def NewSim():
    SimulationCfg, Sim = vbp.NewSimulation(DBdata, ClientInstance, 'LIFCtest', Seed=Args.Seed)
    print('Simulation created')

    Sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True) # needs to be called before building LIFC receptors
    Sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=(Args.Dt > 0.2))
    Sim.SetSTDP(_DoSTDP=Args.STDP)
    print('Options specified')
    return Sim

MySim = NewSim()

PyrIn = {}
IntIn = {}
PyrOut = {}

# For Autoassociative option
numpatterns = Args.Patterns
numneurons = 8*numpatterns
numinterneurons = 3

if Args.Reload:

    MySim.ModelLoad(Args.modelname)
    print('Reloaded LIFC Receptors')

    class NeuronStub:
        def __init__(self, _ID):
            self.ID = _ID
    
    PyrIn['neuron'] = NeuronStub(0)
    IntIn['neuron'] = NeuronStub(1)
    PyrOut['neuron'] = NeuronStub(2)

else:

    def makeSphere(name, radius, center):
        SphereCfg = NES.Shapes.Sphere.Configuration()
        SphereCfg.Name = name
        SphereCfg.Radius_um = radius
        SphereCfg.Center_um = center
        return MySim.AddSphere(SphereCfg)

    def makeSphereConfig(name, radius, center):
        SphereCfg = NES.Shapes.Sphere.Configuration()
        SphereCfg.Name = name
        SphereCfg.Radius_um = radius
        SphereCfg.Center_um = center
        return SphereCfg

    def makeCylinder(name, point1, point2, radius1, radius2):
        CylinderCfg = NES.Shapes.Cylinder.Configuration()
        CylinderCfg.Name = name
        CylinderCfg.Point1Position_um = point1
        CylinderCfg.Point2Position_um = point2
        CylinderCfg.Point1Radius_um = radius1
        CylinderCfg.Point2Radius_um = radius2
        return MySim.AddCylinder(CylinderCfg)

    def makeBox(name, center, dimensions, rotation):
        BoxCfg = NES.Shapes.Box.Configuration()
        BoxCfg.Name = name
        BoxCfg.CenterPosition_um = center
        BoxCfg.Dimensions_um = dimensions
        BoxCfg.Rotation_rad = rotation
        return MySim.AddBox(BoxCfg)

    # NOTE: A number of parameters inherited from SCNeuron are automatically set in NES for LIFCNeuron.
    def makeCompartment(name, Vrest, Vreset, Vth, R_m, C_m, E_AHP, shapeID):
        Cfg = NES.Models.Compartments.LIFC.Configuration()
        Cfg.Name = name
        Cfg.RestingPotential_mV = Vrest
        Cfg.ResetPotential_mV = Vreset
        Cfg.SpikeThreshold_mV = Vth
        Cfg.MembraneResistance_MOhm = R_m
        Cfg.MembraneCapacitance_pF = C_m
        Cfg.AfterHyperpolarizationAmplitude_mV = E_AHP
        Cfg.Shape = shapeID
        return MySim.AddLIFCCompartment(Cfg)

    def makeCompartmentConfig(name, Vrest, Vreset, Vth, R_m, C_m, E_AHP, shapeID):
        Cfg = NES.Models.Compartments.LIFC.Configuration()
        Cfg.Name = name
        Cfg.RestingPotential_mV = Vrest
        Cfg.ResetPotential_mV = Vreset
        Cfg.SpikeThreshold_mV = Vth
        Cfg.MembraneResistance_MOhm = R_m
        Cfg.MembraneCapacitance_pF = C_m
        Cfg.AfterHyperpolarizationAmplitude_mV = E_AHP
        Cfg.Shape = shapeID
        return MySim.AddLIFCCompartment(Cfg)

    def makeNeuron(
        name, SomaIDs, DendriteIDs, AxonIDs,
        Vrest, Vreset, Vth, R_m, C_m,
        E_AHP,
        tau_rise_fAHP, tau_decay_fAHP, g_peak_fAHP, g_peak_fAHP_max, Kd_fAHP,
        tau_rise_sAHP, tau_decay_sAHP, g_peak_sAHP, g_peak_sAHP_max, Kd_sAHP,
        E_ADP, tau_rise_ADP, tau_decay_ADP, g_peak_ADP,
        ):
        Cfg = NES.Models.Neurons.LIFC.Configuration()
        Cfg.Name = name

        Cfg.SomaIDs = SomaIDs
        Cfg.DendriteIDs = DendriteIDs
        Cfg.AxonIDs = AxonIDs

        Cfg.RestingPotential_mV = Vrest
        Cfg.ResetPotential_mV = Vreset
        Cfg.SpikeThreshold_mV = Vth
        Cfg.MembraneResistance_MOhm = R_m
        Cfg.MembraneCapacitance_pF = C_m
        Cfg.RefractoryPeriod_ms = 2
        Cfg.SpikeDepolarization_mV = 30

        Cfg.UpdateMethod = 'ExpEulerCm'
        Cfg.ResetMethod = 'After' # Both 'ToVm' and 'After' work well here # 'ToVm', 'Onset', 'After'

        Cfg.AfterHyperpolarizationReversalPotential_mV = E_AHP

        Cfg.FastAfterHyperpolarizationRise_ms = tau_rise_fAHP
        Cfg.FastAfterHyperpolarizationDecay_ms = tau_decay_fAHP
        Cfg.FastAfterHyperpolarizationPeakConductance_nS = g_peak_fAHP
        Cfg.FastAfterHyperpolarizationMaxPeakConductance_nS = g_peak_fAHP_max
        Cfg.FastAfterHyperpolarizationHalfActConstant = Kd_fAHP

        Cfg.SlowAfterHyperpolarizationRise_ms = tau_rise_sAHP
        Cfg.SlowAfterHyperpolarizationDecay_ms = tau_decay_sAHP
        Cfg.SlowAfterHyperpolarizationPeakConductance_nS = g_peak_sAHP
        Cfg.SlowAfterHyperpolarizationMaxPeakConductance_nS = g_peak_sAHP_max
        Cfg.SlowAfterHyperpolarizationHalfActConstant = Kd_sAHP

        Cfg.AfterHyperpolarizationSaturationModel = 'clip' # 'clip', 'sigmoidal'

        Cfg.FatigueThreshold = 300 # 0 means not applied
        Cfg.FatigueRecoveryTime_ms = 70 # 150 # 1000

        Cfg.AfterDepolarizationReversalPotential_mV = E_ADP
        Cfg.AfterDepolarizationRise_ms = tau_rise_ADP
        Cfg.AfterDepolarizationDecay_ms = tau_decay_ADP
        Cfg.AfterDepolarizationPeakConductance_nS = g_peak_ADP
        Cfg.AfterDepolarizationSaturationMultiplier = 2.0
        Cfg.AfterDepolarizationRecoveryTime_ms = 300
        Cfg.AfterDepolarizationDepletion = 0.3
        Cfg.AfterDepolarizationSaturationModel = 'clip' # 'clip', 'resource'

        Cfg.AdaptiveThresholdDiffPerSpike = 0.2
        Cfg.AdaptiveTresholdRecoveryTime_ms = 50
        Cfg.AdaptiveThresholdDiffPotential_mV = 10
        Cfg.AdaptiveThresholdFloor_mV = Vth # 0 means not applied
        Cfg.AdaptiveThresholdFloorDeltaPerSpike_mV = 1.0
        Cfg.AdaptiveThresholdFloorRecoveryTime_ms = 500

        return MySim.AddLIFCNeuron(Cfg)

    def makePreSynReceptor(
        name, sourcecompID, destcompID, receptortype,
        E, tau_rise, tau_decay, g_peak, weight, onset_delay,
        STDP_type, A_pos, A_neg, tau_pos, tau_neg,
        voltage_gated,
        shapeID):
        Cfg = NES.Models.Connections.LIFCReceptor.Configuration()
        Cfg.Name = name
        Cfg.SourceCompartment = sourcecompID
        Cfg.DestinationCompartment = destcompID

        Cfg.Neurotransmitter = receptortype

        Cfg.ReversalPotential_mV = E
        Cfg.PSPRise_ms = tau_rise
        Cfg.PSPDecay_ms = tau_decay
        Cfg.PeakConductance_nS = g_peak
        Cfg.Weight = weight
        Cfg.OnsetDelay_ms = onset_delay

        Cfg.STDP_Method = STDP_type # 'Hebbian', 'Anti-Hebbian', 'None'
        Cfg.STDP_A_pos = A_pos
        Cfg.STDP_A_neg = A_neg
        Cfg.STDP_Tau_pos = tau_pos
        Cfg.STDP_Tau_neg = tau_neg
        Cfg.STDP_Shift = -4.0

        Cfg.voltage_gated = voltage_gated

        Cfg.ReceptorMorphology = shapeID
        return MySim.AddLIFCReceptor(Cfg)

    def makeNetmorphPreSynReceptor(
        name, sourcecompID, destcompID, receptortype, E,
        tau_rise, tau_decay, g_rec_peak, quantity,
        hilloc_distance, velocity, syn_delay, voltage_gated,
        weight, STDP_type, A_pos, A_neg, tau_pos, tau_neg,
        shapeID):
        Cfg = NES.Models.Connections.NetmorphLIFCReceptor.Configuration()
        Cfg.Name = name
        Cfg.SourceCompartment = sourcecompID
        Cfg.DestinationCompartment = destcompID

        Cfg.Neurotransmitter = receptortype
        Cfg.ReversalPotential_mV = E
        Cfg.PSPRise_ms = tau_rise
        Cfg.PSPDecay_ms = tau_decay
        Cfg.ReceptorPeakConductance_nS = g_rec_peak
        Cfg.ReceptorQuantity = quantity

        Cfg.HillocDistance_um = hilloc_distance
        Cfg.Velocity_mps = velocity
        Cfg.SynapticDelay_ms = syn_delay
        Cfg.voltage_gated = voltage_gated

        Cfg.Weight = weight
        Cfg.STDP_Method = STDP_type # 'Hebbian', 'Anti-Hebbian', 'None'
        Cfg.STDP_A_pos = A_pos
        Cfg.STDP_A_neg = A_neg
        Cfg.STDP_Tau_pos = tau_pos
        Cfg.STDP_Tau_neg = tau_neg
        Cfg.STDP_Shift = -4.0

        Cfg.ReceptorMorphology = shapeID
        return MySim.AddNetmorphLIFCReceptor(Cfg)

    # Steps that typically happen in Netmorph to NES conversion
    #   These can happen in a number of ways.
    #   Morphology info: Should correspond to PSD area at Netmorph generated synapse
    PyrInPyrOut_Area_um2 = 60*0.0086
    IntInPyrOut_Area_um2 = 10*0.0086

    PyrInPyrOut_Hilloc_Distance_um = 100
    IntInPyrOut_Hilloc_Distance_um = 100

    #   Functional info: Proportions of receptor channels where they coreside at a synapse
    AMPAChannelsProportion = 0.83
    NMDAChannelsProportion = 0.17
    GABAChannelsProportion = 1.00

    g_rec_peak_AMPA = 20e-3 # nS
    g_rec_peak_NMDA = 50e-3 # nS
    g_rec_peak_GABA = 80e-3 # nS

    propagation_velocity = 1.0 # m/s
    PyrInPyrOut_syndelay = 1.0 # ms
    IntInPyrOut_syndelay = 1.0 # ms

    #   This conversion should precede calling AddNetmorphLIFCReceptor
    AMPAQuantityPerSynapse = int(AMPAChannelsProportion*PyrInPyrOut_Area_um2/0.0086)
    NMDAQuantityPerSynapse = int(NMDAChannelsProportion*PyrInPyrOut_Area_um2/0.0086)
    GABAQuantityPerSynapse = int(GABAChannelsProportion*IntInPyrOut_Area_um2/0.0086)

    if Args.Autoassociative:

        Neurons = {}
        Interneurons = {}
        for n in range(numneurons):
            Neurons[n] = {}
        for n in range(numinterneurons):
            Interneurons[n] = {}

        # Remember: Shapes are just 3D objects.
        #           They do not specify an associated cell.
        #           Compartments are linked to a shape, but they also
        #           do not specify an associated cell yet when created.
        # Make cell body spheres and compartments
        for n in range(numneurons):
            Neurons[n]['xyz'] = [0, n*60, 0]
            Neurons[n]['soma'] = makeSphere('%d_Soma' % n, 10, Neurons[n]['xyz'])
            Neurons[n]['soma_comp'] = makeCompartment('%d_Soma_LIFC' % n, -70, -55, -50, 100, 100, -90, Neurons[n]['soma'].ID)

        # configs = []
        # for n in range(numneurons):
        #     Neurons[n]['xyz'] = [0, n*60, 0]
        #     configs.append(makeSphereConfig('%d_Soma' % n, 10, Neurons[n]['xyz']))
        # response = MySim.AddSpheres(configs)
        # for n in range(numneurons):
        #     Neurons[n]['soma'] = response[n].ID
        # configs = []
        # for n in range(numneurons):
        #     configs.append(makeCompartmentConfig('%d_Soma_LIFC' % n, -70, -55, -50, 100, 100, -90, Neurons[n]['soma'].ID))
        # response = MySim.AddLIFCCompartments(configs)
        # for n in range(numneurons):
        #     Neurons[n]['soma_comp'] = response[n].ID
        print('Made cell body spheres and compartments')

        for n in range(numinterneurons):
            Interneurons[n]['xyz'] = [100, n*60, 0]
            Interneurons[n]['soma'] = makeSphere('%d_Soma' % n, 5, Interneurons[n]['xyz'])
            Interneurons[n]['soma_comp'] = makeCompartment('%d_Soma_LIFC' % n, -70, -55, -50, 100, 100, -90, Interneurons[n]['soma'].ID)
        print('Made interneuron body spheres and compartments')

        # Make apical dendrite cylinders and compartments
        for n in range(numneurons):
            Neurons[n]['dendrite'] = makeCylinder('%d_Dendrite' % n, [-50, Neurons[n]['xyz'][1], 0], [-5, Neurons[n]['xyz'][1], 0], 2, 3)
            Neurons[n]['dendrite_comp'] = makeCompartment('%d_Dendrite_LIFC' % n, -70, -55, -50, 100, 100, -90, Neurons[n]['dendrite'].ID)
        print('Made apical dendrite cylinders and compartments')

        # Make interneuron dendrite cylinders and compartments
        for n in range(numinterneurons):
            Interneurons[n]['dendrite'] = makeCylinder('%d_Dendrite' % n, [50, Interneurons[n]['xyz'][1], 0], [97.5, Interneurons[n]['xyz'][1], 0], 2, 3)
            Interneurons[n]['dendrite_comp'] = makeCompartment('%d_Dendrite_LIFC' % n, -70, -55, -50, 100, 100, -90, Interneurons[n]['dendrite'].ID)
        print('Made interneuron dendrite cylinders and compartments')

        # Make axon cylinders and compartments
        for n in range(numneurons):
            Neurons[n]['axon'] = []
            Neurons[n]['axon_comp'] = []
            for m in range(numneurons):
                if n != m:
                    cyl = makeCylinder('%d_%d_Axon' % (n, m), [5, Neurons[n]['xyz'][1], 0], [-50, Neurons[m]['xyz'][1], 0], 3, 2)
                    comp = makeCompartment('%d_%d_Axon_LIFC' % (n, m), -70, -55, -50, 100, 100, -90, cyl.ID)
                    Neurons[n]['axon'].append(cyl)
                    Neurons[n]['axon_comp'].append(comp)
                else: # Adding these so that we can reference by (n, m) neuron indices.
                    Neurons[n]['axon'].append(None)
                    Neurons[n]['axon_comp'].append(None)
        print('Made axon cylinders and compartments')

        # Make interneuron axon cylinders and compartments from interneurons to principal neurons
        for n in range(numinterneurons):
            Interneurons[n]['axon'] = []
            Interneurons[n]['axon_comp'] = []
            for m in range(numneurons):
                cyl = makeCylinder('%d_%d_Axon' % (n, m), [102.5, Interneurons[n]['xyz'][1], 0], [-50, Neurons[m]['xyz'][1], 0], 3, 2)
                comp = makeCompartment('%d_%d_Axon_LIFC' % (n, m), -70, -55, -50, 100, 100, -90, cyl.ID)
                Interneurons[n]['axon'].append(cyl)
                Interneurons[n]['axon_comp'].append(comp)
        print('Made interneuron axon cylinders and compartments to principal neurons')

        # Make internueron axon cylinders and compartments from interneurons to interneurons
        for n in range(numinterneurons):
            Interneurons[n]['axontoInt'] = []
            Interneurons[n]['axon_comptoInt'] = []
            for m in range(numinterneurons):
                if n != m:
                    cyl = makeCylinder('%d_%d_Axon' % (n, m), [102.5, Interneurons[n]['xyz'][1], 0], [50, Interneurons[m]['xyz'][1], 0], 3, 2)
                    comp = makeCompartment('%d_%d_Axon_LIFC' % (n, m), -70, -55, -50, 100, 100, -90, cyl.ID)
                    Interneurons[n]['axontoInt'].append(cyl)
                    Interneurons[n]['axon_comptoInt'].append(comp)
                else:
                    Interneurons[n]['axontoInt'].append(None)
                    Interneurons[n]['axon_comptoInt'].append(None)
        print('Made interneuron axon cylinders and compartments to interneurons')

        # Make interneuron axon cylinders and compartments from principal neurons to interneurons
        for n in range(numneurons):
            Neurons[n]['axontoInt'] = []
            Neurons[n]['axon_comptoInt'] = []
            for m in range(numinterneurons):
                cyl = makeCylinder('%d_%d_Axon' % (n, m), [5, Neurons[n]['xyz'][1], 0], [50, Interneurons[m]['xyz'][1], 0], 3, 2)
                comp = makeCompartment('%d_%d_Axon_LIFC' % (n, m), -70, -55, -50, 100, 100, -90, cyl.ID)
                Neurons[n]['axontoInt'].append(cyl)
                Neurons[n]['axon_comptoInt'].append(comp)
        print('Made axon cylinders and compartments to interneurons')

        # Remember: Here, compartments become associted with cells, but
        #           these are for 3D object association and do not yet
        #           specify functional connections.
        # Create neurons
        for n in range(numneurons):
            axons_compartments = []
            for axon_comp in Neurons[n]['axon_comp']:
                if axon_comp:
                    axons_compartments.append(axon_comp.ID)
            for axon_comp in Neurons[n]['axon_comptoInt']:
                if axon_comp:
                    axons_compartments.append(axon_comp.ID)
            Neurons[n]['neuron'] = makeNeuron(
                    '%d_Neuron' % n, [ Neurons[n]['soma_comp'].ID ], [ Neurons[n]['dendrite_comp'].ID ], axons_compartments,
                    -70, -55, -50, 100, 100,
                    -90,
                    2.5, 30, 3.0, 5.0, 1.5,
                    30, 300, 1.0, 2.0, 0.3,
                    -20, 20, 200, 0.3)
        print('Made LIFC Neurons')

        for n in range(numinterneurons):
            axons_compartments = []
            for axon_comp in Interneurons[n]['axon_comp']:
                if axon_comp:
                    axons_compartments.append(axon_comp.ID)
            for axon_comp in Interneurons[n]['axon_comptoInt']:
                if axon_comp:
                    axons_compartments.append(axon_comp.ID)
            Interneurons[n]['neuron'] = makeNeuron(
                    '%d_Neuron' % n, [ Interneurons[n]['soma_comp'].ID ], [ Interneurons[n]['dendrite_comp'].ID ], axons_compartments,
                    -70, -55, -50, 100, 100,
                    -90,
                    2.5, 30, 3.0, 5.0, 1.5,
                    30, 300, 0, 0, 0.3,
                    -20, 20, 200, 0)
        print('Made LIFC Interneurons')

        INITIALAMPAWEIGHT=0.1
        # The "SUPERSYNAPSES*" can be interpreted as having multiple synapses between pre- and post-synaptic pairs.
        SUPERSYNAPSES=7
        SUPERSYNAPSESONINT=8
        SUPERSYNAPSESFROMINT=20

        Synapses = {}
        for n in range(numneurons):
            Synapses[n] = {}

        # Remember: This is where actual functional connections are established.
        # Create boxes and receptors
        for source in range(numneurons):
            Synapses[source]['synapse'] = []
            Synapses[source]['AMPA'] = []
            Synapses[source]['NMDA'] = []
            for destination in range(numneurons):
                if source != destination:
                    syn = makeBox('%d_%d_Synapse' % (source, destination), [-50, Neurons[destination]['xyz'][1], 0], [0.1,0.1,0.1], [0,0,0])
                    source_comp_id = Neurons[source]['axon_comp'][destination].ID # requires full matrix
                    dest_comp_id = Neurons[destination]['dendrite_comp'].ID # requires full matrix
                    ampa = makeNetmorphPreSynReceptor(
                        '%d_%d_AMPA' % (source, destination), source_comp_id, dest_comp_id, 'AMPA', 0,
                        0.5, 3.0, g_rec_peak_AMPA, AMPAQuantityPerSynapse*SUPERSYNAPSES,
                        PyrInPyrOut_Hilloc_Distance_um, propagation_velocity, PyrInPyrOut_syndelay, False,
                        INITIALAMPAWEIGHT, 'Hebbian', 0.027, 0.02, 7.0, 7.0,
                        syn.ID)
                    
                    nmda = makeNetmorphPreSynReceptor(
                        '%d_%d_NMDA' % (source, destination), source_comp_id, dest_comp_id, 'NMDA', 0,
                        2.0, 100, g_rec_peak_NMDA, NMDAQuantityPerSynapse*SUPERSYNAPSES,
                        PyrInPyrOut_Hilloc_Distance_um, propagation_velocity, PyrInPyrOut_syndelay, True,
                        0.5, 'None', 0, 0, 0, 0,
                        syn.ID)
                    Synapses[source]['synapse'].append(syn)
                    Synapses[source]['AMPA'].append(ampa)
                    Synapses[source]['NMDA'].append(nmda)
                else: # Adding these so that we can reference by (n, m) neuron indices.
                    Synapses[source]['synapse'].append(None)
                    Synapses[source]['AMPA'].append(None)
                    Synapses[source]['NMDA'].append(None)

        print('Made boxes and LIFC Receptors')

        IntSynapses = {}
        for n in range(numinterneurons):
            IntSynapses[n] = {}

        # Interneurons are connected from every principal neuron and to every principal neuron
        for source in range(numinterneurons):
            IntSynapses[source]['synapse'] = []
            IntSynapses[source]['GABA'] = []
            for destination in range(numneurons):
                syn = makeBox('%d_%d_Synapse' % (source, destination), [-50, Neurons[destination]['xyz'][1], 0], [0.1,0.1,0.1], [0,0,0])
                source_comp_id = Interneurons[source]['axon_comp'][destination].ID # requires full matrix
                dest_comp_id = Neurons[destination]['dendrite_comp'].ID # requires full matrix
                gaba = makeNetmorphPreSynReceptor(
                    '%d_%d_GABA' % (source, destination), source_comp_id, dest_comp_id, 'GABA', -70,
                    0.5, 10.0, g_rec_peak_GABA, GABAQuantityPerSynapse*SUPERSYNAPSESFROMINT,
                    IntInPyrOut_Hilloc_Distance_um, propagation_velocity, IntInPyrOut_syndelay, False,
                    0.5, 'None', 0, 0, 0, 0,
                    syn.ID)
                IntSynapses[source]['synapse'].append(syn)
                IntSynapses[source]['GABA'].append(gaba)
        print('Made Interneuron synapse boxes and LIFC Receptors onto principal neurons')

        for source in range(numinterneurons):
            IntSynapses[source]['synapseonInt'] = []
            IntSynapses[source]['GABAonInt'] = []
            for destination in range(numinterneurons):
                if source != destination:
                    syn = makeBox('%d_%d_Synapse' % (source, destination), [50, Interneurons[destination]['xyz'][1], 0], [0.1,0.1,0.1], [0,0,0])
                    source_comp_id = Interneurons[source]['axon_comptoInt'][destination].ID # requires full matrix
                    dest_comp_id = Interneurons[destination]['dendrite_comp'].ID # requires full matrix
                    gaba = makeNetmorphPreSynReceptor(
                        '%d_%d_GABA' % (source, destination), source_comp_id, dest_comp_id, 'GABA', -70,
                        0.5, 10.0, g_rec_peak_GABA, GABAQuantityPerSynapse*SUPERSYNAPSESFROMINT,
                        IntInPyrOut_Hilloc_Distance_um, propagation_velocity, IntInPyrOut_syndelay, False,
                        0.5, 'None', 0, 0, 0, 0,
                        syn.ID)
                    IntSynapses[source]['synapseonInt'].append(syn)
                    IntSynapses[source]['GABAonInt'].append(gaba)
        print('Made Interneuron synapse boxes and LIFC Receptors onto interneurons')

        for source in range(numneurons):
            Synapses[source]['synapseonInt'] = []
            Synapses[source]['AMPAonInt'] = []
            for destination in range(numinterneurons):
                syn = makeBox('%d_%d_Synapse' % (source, destination), [50, Interneurons[destination]['xyz'][1], 0], [0.1,0.1,0.1], [0,0,0])
                source_comp_id = Neurons[source]['axon_comptoInt'][destination].ID # requires full matrix
                dest_comp_id = Interneurons[destination]['dendrite_comp'].ID # requires full matrix
                ampa = makeNetmorphPreSynReceptor(
                    '%d_%d_AMPA' % (source, destination), source_comp_id, dest_comp_id, 'AMPA', 0,
                    0.5, 3.0, g_rec_peak_AMPA, AMPAQuantityPerSynapse*SUPERSYNAPSESONINT,
                    PyrInPyrOut_Hilloc_Distance_um, propagation_velocity, PyrInPyrOut_syndelay, False,
                    1.0, 'None', 0, 0, 0, 0,
                    syn.ID)
            Synapses[source]['synapseonInt'].append(syn)
            Synapses[source]['AMPAonInt'].append(ampa)
        print('Made synapse boxes and LIFC Receptors from principal neurons onto interneurons')


        MySim.ModelSave(Args.modelname)
        print('Model saved')

        # Record from the saved model, so that the recording is linked to it.
        MySim = NewSim()
        MySim.ModelLoad(Args.modelname)
        print('Saved model loaded')

    else:

        # Create spheres for 2 principal neurons and 1 interneuron
        PyrIn['soma'] = makeSphere('PyrIn_Soma', 10, [0, -30, 0])
        IntIn['soma'] = makeSphere('IntIn_Soma', 5, [0, 30, 0])
        PyrOut['soma'] = makeSphere('PyrOut_Soma', 10, [100, 0, 0])
        print('Made Spheres')

        # Create cylinders for dendrite and axons
        PyrOut['dendrite'] = makeCylinder('PyrOut_Dendrite', [50, 0, 0], [95, 0, 0], 2, 3)
        PyrIn['axon'] = makeCylinder('PyrIn_Axon', [5, -30, 0], [50, 0, 0], 3, 2)
        IntIn['axon'] = makeCylinder('IntIn_Axon', [2.5, 30, 0], [50, 0, 0], 3, 2)
        print('Made Cylinders')

        # Create compartments for somas, dendrites and axons
        PyrIn['soma_comp'] = makeCompartment('PyrIn_Soma_LIFC', -70, -55, -50, 100, 100, -90, PyrIn['soma'].ID)
        PyrIn['axon_comp'] = makeCompartment('PyrIn_Axon_LIFC', -70, -55, -50, 100, 100, -90, PyrIn['axon'].ID)
        IntIn['soma_comp'] = makeCompartment('IntIn_Soma_LIFC', -70, -55, -50, 100, 100, -90, IntIn['soma'].ID)
        IntIn['axon_comp'] = makeCompartment('IntIn_Axon_LIFC', -70, -55, -50, 100, 100, -90, IntIn['axon'].ID)
        PyrOut['soma_comp'] = makeCompartment('PyrOut_Soma_LIFC', -70, -55, -50, 100, 100, -90, PyrOut['soma'].ID)
        PyrOut['dendrite_comp'] = makeCompartment('PyrOut_Dendrite_LIFC', -70, -55, -50, 100, 100, -90, PyrOut['dendrite'].ID)
        print('Made Compartments')

        # Create neurons
        PyrIn['neuron'] = makeNeuron(
            'PyrIn_Neuron', [PyrIn['soma_comp'].ID], [], [PyrIn['axon_comp'].ID],
            -70, -55, -50, 100, 100,
            -90,
            2.5, 30, 3.0, 5.0, 1.5,
            30, 300, 1.0, 2.0, 0.3,
            -20, 20, 200, 0.3)
        IntIn['neuron'] = makeNeuron(
            'IntIn_Neuron', [IntIn['soma_comp'].ID], [], [IntIn['axon_comp'].ID],
            -70, -55, -50, 100, 100,
            -90,
            2.5, 30, 3.0, 5.0, 1.5,
            30, 300, 0, 0, 0.3,
            -20, 20, 200, 0)
        PyrOut['neuron'] = makeNeuron(
            'PyrOut_Neuron', [PyrOut['soma_comp'].ID], [PyrOut['dendrite_comp'].ID], [],
            -70, -55, -50, 100, 100,
            -90,
            2.5, 30, 3.0, 5.0, 1.5,
            30, 300, 1.0, 2.0, 0.3,
            -20, 20, 200, 0.3)
        print('Made LIFC Neurons')

        Synapses = {}
        # Create receptors as determined in IF_with_stdp.py
        Synapses['PyrInPyrOut'] = makeBox('PyrInPyrOut', [50, 0, 0], [0.1,0.1,0.1], [0,0,0])
        Synapses['IntInPyrOut'] = makeBox('IntInPyrOut', [50, 0, 0], [0.1,0.1,0.1], [0,0,0])
        print('Made Boxes')

        # Morphology info: Number of synapses, e.g. typically generated in Netmorph
        NUMPyrInPyrOut = 32
        NUMIntInPyrOut = 21

        Synapses['PyrInPyrOut_AMPA'] = []
        Synapses['PyrInPyrOut_NMDA'] = []
        Synapses['IntInPyrOut_GABA'] = []

        use_Netmorphlike_data = True
        if use_Netmorphlike_data:
            for s in range(NUMPyrInPyrOut):
                Synapses['PyrInPyrOut_AMPA'].append(
                    makeNetmorphPreSynReceptor(
                        'PyrInPyrOut_AMPA_%2d' % s, PyrIn['axon_comp'].ID, PyrOut['dendrite_comp'].ID, 'AMPA', 0,
                        0.5, 3.0, g_rec_peak_AMPA, AMPAQuantityPerSynapse,
                        PyrInPyrOut_Hilloc_Distance_um, propagation_velocity, PyrInPyrOut_syndelay, False,
                        0.5, 'Hebbian', 0.027, 0.02, 7.0, 7.0,
                        Synapses['PyrInPyrOut'].ID)
                    )
                Synapses['PyrInPyrOut_NMDA'].append(
                    makeNetmorphPreSynReceptor(
                        'PyrInPyrOut_NMDA_%2d' % s, PyrIn['axon_comp'].ID, PyrOut['dendrite_comp'].ID, 'NMDA', 0,
                        2.0, 100, g_rec_peak_NMDA, NMDAQuantityPerSynapse,
                        PyrInPyrOut_Hilloc_Distance_um, propagation_velocity, PyrInPyrOut_syndelay, True,
                        0.5, 'None', 0, 0, 0, 0,
                        Synapses['PyrInPyrOut'].ID)
                    )

            for s in range(NUMIntInPyrOut):
                Synapses['IntInPyrOut_GABA'].append(
                    makeNetmorphPreSynReceptor(
                        'IntInPyrOut_GABA_%2d' % s, IntIn['axon_comp'].ID, PyrOut['dendrite_comp'].ID, 'GABA', -70,
                        0.5, 10, g_rec_peak_GABA, GABAQuantityPerSynapse,
                        IntInPyrOut_Hilloc_Distance_um, propagation_velocity, IntInPyrOut_syndelay, False,
                        0.5, 'None', 0, 0, 0, 0,
                        Synapses['IntInPyrOut'].ID)
                    )
        else:
            # Calculated in AddNetmorphLIFCReceptor
            g_peak_AMPA = AMPAQuantityPerSynapse*g_rec_peak_AMPA
            g_peak_NMDA = NMDAQuantityPerSynapse*g_rec_peak_NMDA
            g_peak_GABA = GABAQuantityPerSynapse*g_rec_peak_GABA
            onset_delay_AMPA = PyrInPyrOut_syndelay + (PyrInPyrOut_Hilloc_Distance_um*1e-3/propagation_velocity) # um/(m/s) = 1e-3 ms
            onset_delay_NMDA = PyrInPyrOut_syndelay + (PyrInPyrOut_Hilloc_Distance_um*1e-3/propagation_velocity)
            onset_delay_GABA = IntInPyrOut_syndelay + (IntInPyrOut_Hilloc_Distance_um*1e-3/propagation_velocity)
            for s in range(NUMPyrInPyrOut):
                Synapses['PyrInPyrOut_AMPA'].append(
                    makePreSynReceptor(
                        'PyrInPyrOut_AMPA_%2d' % s, PyrIn['axon_comp'].ID, PyrOut['dendrite_comp'].ID,
                        'AMPA',
                        0, 0.5, 3.0, g_peak_AMPA, 0.5, onset_delay_AMPA,
                        'Hebbian', 0.027, 0.02, 7.0, 7.0,
                        False,
                        Synapses['PyrInPyrOut'].ID)
                    )
                Synapses['PyrInPyrOut_NMDA'].append(
                    makePreSynReceptor(
                        'PyrInPyrOut_NMDA_%2d' % s, PyrIn['axon_comp'].ID, PyrOut['dendrite_comp'].ID,
                        'NMDA',
                        0, 2.0, 100, g_peak_NMDA, 0.5, onset_delay_NMDA,
                        'None', 0, 0, 0, 0,
                        True,
                        Synapses['PyrInPyrOut'].ID)
                    )

            for s in range(NUMIntInPyrOut):
                Synapses['IntInPyrOut_GABA'].append(
                    makePreSynReceptor(
                        'IntInPyrOut_GABA_%2d' % s, IntIn['axon_comp'].ID, PyrOut['dendrite_comp'].ID,
                        'GABA',
                        -70, 0.5, 10, g_peak_GABA, 0.5, onset_delay_GABA,
                        'None', 0, 0, 0, 0,
                        False,
                        Synapses['IntInPyrOut'].ID)
                    )

        print('Made LIFC Receptors')

        MySim.ModelSave(Args.modelname)
        print('Model saved')


if Args.Autoassociative:

    STIMINTERVAL = 70.0
    REPEATSPERBATCH = 4

    pattern_neurons = []
    for p in range(numpatterns):
        patt_n = [ 8*p + n for n in range(8) ]
        pattern_neurons.append(patt_n)
    print('Pattern neurons:')
    print(pattern_neurons)

    cue_neurons = []
    for p in range(numpatterns):
        cue_n = [ 8*p + n for n in range(4) ]
        cue_neurons.append(cue_n)
    print('Cue neurons:')
    print(cue_neurons)

    # A batch presents every pattern REPEATSPERBATCH times, in turn
    batchduration = STIMINTERVAL*numpatterns*REPEATSPERBATCH
    batchinterval = batchduration + 100
    rounds = Args.Rounds
    if Args.T:
        rounds = max(0, int((Args.T/batchinterval - 1) // 2))

    # Set stimulation times
    phases = ['retrieve'] + ['encode', 'retrieve']*rounds
    T = batchinterval*len(phases)
    stdp_in = { 'encode': Args.STDP, 'retrieve': Args.STDP and Args.CueSTDP }

    timeneuronpairs_list = []
    trials = []
    presented = {}
    for b, phase in enumerate(phases):
        for s in range(numpatterns*REPEATSPERBATCH):
            p = s % numpatterns
            t = b*batchinterval + s*STIMINTERVAL
            for n in (pattern_neurons if phase=='encode' else cue_neurons)[p]:
                timeneuronpairs_list.append( (t, n) )
            case = ('train_P%d' if phase=='encode' else 'cue_P%d') % p
            rep = presented.get(case, 0)
            presented[case] = rep + 1
            trials.append({ 't_start': t, 't_end': t+STIMINTERVAL, 'case': case, 'phase': phase,
                            'pattern': p, 'rep': rep, 'stdp': stdp_in[phase] })

    MySim.SetSpecificAPTimes(timeneuronpairs_list)
    print('Simulation stimulation specified: %d encoding rounds, %.0f ms' % (rounds, T))

else:

    # Set stimulation times
    T = 8000
    if Args.T:
        T = int(Args.T)

    tau_sim_rec_inhibition = 3
    regular_spacing_ms = 100

    compact_driver_spikes = 10
    compact_spacing_ms = 5
    long_driver_spikes = 200
    non_compact_spacing_ms = 10

    if Args.Burst:
        if Args.Long:
            PyrIn_t_in = np.array([(t+1)*non_compact_spacing_ms for t in range(long_driver_spikes)])
        else:
            PyrIn_t_in = np.array([(t+1)*compact_spacing_ms for t in range(compact_driver_spikes)])
    else:
        PyrIn_t_in = np.array([(t+1)*regular_spacing_ms for t in range(int(0.75*T/regular_spacing_ms))])
    IntIn_t_in = PyrIn_t_in+tau_sim_rec_inhibition

    timeneuronpairs_list = [(t, PyrIn['neuron'].ID) for t in PyrIn_t_in.tolist()]
    timeneuronpairs_list += [(t, IntIn['neuron'].ID) for t in IntIn_t_in.tolist()]
    MySim.SetSpecificAPTimes(timeneuronpairs_list)
    print('Simulation stimulation specified')

connections_before_dict = MySim.GetConnectome()
if not vbp.PlotAndStoreConnections(connections_before_dict, 'output', 'before', { 'figsize': (6,6), 'linewidth': 0.5, 'figext': 'pdf', }):
    vbp.ErrorToDB(DBdata, 'File error: Failed to store plots of connectivity')
if not vbp.PlotAndStoreConnections(connections_before_dict, 'output', 'before_conductance', { 'figsize': (6,6), 'linewidth': 0.5, 'figext': 'pdf', }, usematrix='conductance'):
    vbp.ErrorToDB(DBdata, 'File error: Failed to store plots of connectivity conductance')

# Run simulation and record membrane potential
MySim.RecordAll(-1)
if Args.Autoassociative:
    # Run batch by batch, to switch STDP and to follow the weights
    weights = [('start', 0.0, connections_before_dict)]
    for b, phase in enumerate(phases):
        MySim.SetSTDP(_DoSTDP=stdp_in[phase])
        MySim.RunAndWait(Runtime_ms=batchinterval, Dt_ms=Args.Dt, timeout_s=100.0)
        if stdp_in[phase]:
            weights.append(('after %s %d' % (phase, (b+1)//2), (b+1)*batchinterval, MySim.GetConnectome()))
else:
    MySim.RunAndWait(Runtime_ms=T, Dt_ms=Args.Dt, timeout_s=100.0)
print('Functional stimulation completed')

recording_dict = MySim.GetRecording()
print('Recorded data retrieved')
spikes_dict = MySim.GetSpikeTimes()
print('Spike times retrieved')

#with open('output/raw.json', 'w') as f:
#    json.dump(recording_dict, f)
#with open('output/spikes.json', 'w') as f:
#    json.dump(spikes_dict, f)

if not vbp.PlotAndStoreRecordedActivity(recording_dict, 'output', { 'figsize': (6,6), 'linewidth': 0.5, 'figext': 'pdf', }, spikes_dict):
    vbp.ErrorToDB(DBdata, 'File error: Failed to store plots of recorded activity')
print('Data plot saved as PDF')

connections_after_dict = MySim.GetConnectome()
if not vbp.PlotAndStoreConnections(connections_after_dict, 'output', 'after', { 'figsize': (6,6), 'linewidth': 0.5, 'figext': 'pdf', }):
    vbp.ErrorToDB(DBdata, 'File error: Failed to store plots of connectivity')
if not vbp.PlotAndStoreConnections(connections_after_dict, 'output', 'after_conductance', { 'figsize': (6,6), 'linewidth': 0.5, 'figext': 'pdf', }, usematrix='conductance'):
    vbp.ErrorToDB(DBdata, 'File error: Failed to store plots of connectivity conductance')

if Args.Autoassociative:
    # Store the recording in the shared NES storage, for analysis
    neurons = [{ 'neuron_id': n, 'label': 'Pyr_%d' % n, 'role': 'principal', 'pattern': n//8 } for n in range(numneurons)]
    neurons += [{ 'neuron_id': numneurons+n, 'label': 'Int_%d' % n, 'role': 'interneuron' } for n in range(numinterneurons)]
    metadata = {
        'example': 'autoassociative',
        'condition': 'in-domain',
        'stimulation': {
            'name': 'cue-and-encode',
            'settings': { 'rounds': rounds, 'patterns': numpatterns, 'repeats_per_batch': REPEATSPERBATCH, 'interval_ms': STIMINTERVAL },
            'seed': Args.Seed,
        },
        'network_state': { 'stdp': { k: bool(v) for k, v in stdp_in.items() } },
    }
    if Args.Batch:
        metadata['batch'] = Args.Batch
    recording_id = MySim.SaveRecording(neurons, trials, timeneuronpairs_list, metadata, weights)
    print('Stored the recording: '+recording_id)

print('Done')
