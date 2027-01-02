#!../../../venv/bin/python

# This script was creaed by copying acquisition_template.py.
#
# This script creates a model that diverges slightly from the ground-truth.
# Features:
# - Structure is unchanged, identical to GT.
# - SC neuron parameters modified to remove/reduce refractory period.
#
# Note that the modified model is not saved. Each time this script is run
# we use the API to reload the GT model and we apply modifications to turn
# it into a divergent SUB.
# (Using the API to save the modified model may be useful if we need to
# rerun it frequently.)

import vbpcommon as vbp
import xor_recording as xor

scriptversion='0.2.0'

Parser = xor.Arguments("Record an XOR submission that differs in its dynamics")
Parser.add_argument("-groundtruth", action='store_true', help="Run as ground-truth for comparative output")
Args = Parser.parse_args()
DBdata, MySim, IOIDs = xor.Load(Args, scriptversion)

### ========================================= ###
### Modify Model to create divergent SUB      ###
### ========================================= ###

Changed = ''
if not Args.groundtruth:

    Changed = 'AfterHyperpolarizationAmplitude_mV set to 0 in all neurons'

    editpars = {
        #"MembranePotential_mV": ,
        #"RestingPotential_mV": ,
        #"SpikeThreshold_mV": ,
        #"DecayTime_ms": ,
        "AfterHyperpolarizationAmplitude_mV": 0.0, # see default value neuron_Vahp_mV in README.md
    }

    try:
        res_modify = MySim.EditSCNeuron(_NeuronIDs=[], _EditPars=editpars) # empty list of neuron IDs means all neurons
        print("Modified model into divergent submitted emulation by changing dynamic parameters.")
        print('')
    except Exception as e:
        vbp.ErrorExit(DBdata, 'NES error: failed to edit model '+str(e))

### ========================================= ###
### Record                                    ###
### ========================================= ###

Spikes, Trials, Metadata = xor.Stimulation(IOIDs, Args)
xor.RunAndStore(DBdata, MySim, IOIDs, Args, Spikes, Trials, Metadata, Changed)
