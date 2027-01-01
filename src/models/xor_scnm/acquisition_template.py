#!../../../venv/bin/python

# This template was created by Kayla Stafford by simplifying
# xor_scnm_acquisition_direct.py.
#
# The template is focused on functional testing for the development
# of functional metrics. No structural data is generated.
#
# It loads the ground-truth model, runs the XOR trials, and stores the recording
# in the shared NES storage. It prints the ID with which the analysis gets the
# recording. What the XOR scripts have in common is in xor_recording.py.
#
# To use, please copy the template to your own script and adapt
# as needed for your experimental stimulation trials.

import xor_recording as xor

scriptversion='0.2.0'

Args = xor.Arguments("Record an XOR network").parse_args()
DBdata, MySim, IOIDs = xor.Load(Args, scriptversion)

# To record a changed network, change it here. See sub1_acquisition.py.

# For your own trials, make these three yourself. Spikes are (t_ms, neuron ID) pairs,
# Trials and Metadata are described in PythonClient, BrainGenix/NES/Tools/Recording.py.
Spikes, Trials, Metadata = xor.Stimulation(IOIDs, Args)

xor.RunAndStore(DBdata, MySim, IOIDs, Args, Spikes, Trials, Metadata)
