#!../../../venv/bin/python
# test_submission_acquisition.py
# Randal A. Koene, 20270101

'''
Records test submissions: the ground truth model with a change of known size. They show
whether the scores of an analysis fall as a submission differs more.

A, one property changed in steps:      -weight_factor 0.9   all connections at 90% strength
B, connections shuffled, also in steps: -rewire 8            8 connections move to another pair of neurons

-rewire picks a random pair of neurons that has synapses but no active connection, and gives
it the strength. -rewire_seed gives another draw.
'''

import random

import vbpcommon as vbp
import xor_recording as xor

scriptversion='0.1.0'

Parser = xor.Arguments("Record an XOR test submission with a change of known size")
Parser.add_argument("-weight_factor", default=1.0, type=float, help="Multiply the strength of all connections by this")
Parser.add_argument("-rewire", default=0, type=int, help="Move this many connections to another pair of neurons")
Parser.add_argument("-rewire_seed", default=0, type=int, help="Random seed of -rewire")
Args = Parser.parse_args()
DBdata, MySim, IOIDs = xor.Load(Args, scriptversion)

Changed = []
try:
    # The strength of each pair of neurons that has synapses. In a tuned model one receptor has all of it.
    Strength = {}
    Connectome = MySim.GetConnectome()
    for Pre, (Targets, Weights) in enumerate(zip(Connectome['ConnectionTargets'], Connectome['ConnectionWeights'])):
        for Post, Weight in zip(Targets, Weights):
            Strength[Pre, Post] = Strength.get((Pre, Post), 0.0) + Weight
    Active = [Pair for Pair, Weight in Strength.items() if Weight != 0.0]
    New = {Pair: Strength[Pair]*Args.weight_factor for Pair in Active}
    if Args.weight_factor != 1.0:
        Changed.append('all connection strengths x %g' % Args.weight_factor)
    if Args.rewire > len(Active):
        vbp.ErrorExit(DBdata, 'The model has only %d active connections' % len(Active))
    if Args.rewire:
        Random = random.Random(Args.rewire_seed)
        Free = [Pair for Pair in Strength if Pair not in New]
        for Old, To in zip(Random.sample(Active, Args.rewire), Random.sample(Free, Args.rewire)):
            New[To], New[Old] = New[Old], 0.0
            print('%d -> %d moves to %d -> %d' % (Old+To))
        Changed.append('%d of %d connections moved to another pair of neurons (seed %d)' % (Args.rewire, len(Active), Args.rewire_seed))
    if Changed:
        Response = MySim.BatchSetPrePostStrength([Pre for Pre, _ in New], [Post for _, Post in New], list(New.values()))
        if Response.get('StatusCode') != 0:
            vbp.ErrorExit(DBdata, 'NES error: the connection strengths were not set')
except Exception as e:
    vbp.ErrorExit(DBdata, 'NES error: failed to change the model: '+str(e))

Spikes, Trials, Metadata = xor.Stimulation(IOIDs, Args)
xor.RunAndStore(DBdata, MySim, IOIDs, Args, Spikes, Trials, Metadata, ', '.join(Changed))
