#!../../../venv/bin/python

# This script was creaed by copying sub1_acquisition.py.
#
# This script creates a model that diverges slightly from the ground-truth.
# Features:
# - Structure is modified by effectively deleting neuron(s), by setting connections to 0.
#
# Note that the modified model is not saved. Each time this script is run
# we use the API to reload the GT model and we apply modifications to turn
# it into a divergent SUB.
# (Using the API to save the modified model may be useful if we need to
# rerun it frequently.)

import vbpcommon as vbp
import xor_recording as xor

scriptversion='0.2.0'

Parser = xor.Arguments("Record an XOR submission that lacks neurons")
Parser.add_argument("-groundtruth", action='store_true', help="Run as ground-truth for comparative output")
Args = Parser.parse_args()
DBdata, MySim, IOIDs = xor.Load(Args, scriptversion)

### ========================================= ###
### Modify Model to create divergent SUB      ###
### ========================================= ###

Changed = ''
if not Args.groundtruth:

    # Pick the neurons to isolate and thereby effectively eliminate
    isolate = [ 9 ]

    # Fetch abstract connectome to identify full list of neurons
    try:
        response = MySim.GetAbstractConnectome(Sparse=True)
    except:
        vbp.ErrorExit(DBdata, 'NES error: failed to receive model connectome')

    # Here, we'll make do with the 'Types' list to identify the neuron IDs
    if 'Types' not in response:
        print("Error: Missing 'Types' list.")
        exit(1)
    num_neurons = len(response['Types'])

    def connection_exists(pre:int, post:int, PrePostNumReceptors:list)->bool:
        for connection in PrePostNumReceptors:
            if connection[0]==pre and connection[1]==post and connection[2]>0:
                return True
        return False

    PrePostNumReceptors = response['PrePostNumReceptors']

    # New effective conductances are set to 0 for each pre-post neuron
    # pair specified. Specify in both directions to sever effective
    # connection regardless of direction of causal signal path.
    # We have to be careful to use information collected about the
    # connectome, because the modification API request fails if you
    # attempt to change connections that do not exist.
    PreSynList = []
    PostSynList = []
    all_neurons = [ idx for idx in range(num_neurons) ]
    for isolate_idx in isolate:
        for i in range(num_neurons):
            if connection_exists(isolate_idx, i, PrePostNumReceptors):
                PreSynList.append( isolate_idx )
                PostSynList.append( i )
            if connection_exists(i, isolate_idx, PrePostNumReceptors):
                PreSynList.append( i )
                PostSynList.append( isolate_idx)

    ConductanceList = [ 0.0 for i in range(len(PreSynList)) ]

    print('Isolating: '+str(isolate))

    for i in range(len(PreSynList)):
        print('(%d -> %d = %d)' % (PreSynList[i], PostSynList[i], ConductanceList[i]), end=" ")
    print('')

    try:
        setresponse = MySim.BatchSetPrePostStrength(PreSynList, PostSynList, ConductanceList)
        print("\nModified model into divergent submitted emulation by effectively removing neuron(s).")
    except:
        vbp.ErrorExit(DBdata, 'NES error: Failed to set connection strengths in simulation')
    if 'StatusCode' not in setresponse:
        print('Error: Batch setting connections failed, no status code')
        exit(1)
    if setresponse['StatusCode'] != 0:
        print('Error: Batch setting returned error code')
        exit(1)

    # Double-check if isolated neurons are now isolated
    try:
        response = MySim.GetAbstractConnectome(Sparse=True, NonZero=True)
    except:
        vbp.ErrorExit(DBdata, 'NES error: failed to receive model connectome')
    PrePostNumReceptors = response['PrePostNumReceptors']
    print('PrePostNumReceptors: '+str(PrePostNumReceptors))
    Changed = 'isolated neurons: '+', '.join(str(n) for n in isolate)

### ========================================= ###
### Record                                    ###
### ========================================= ###

Spikes, Trials, Metadata = xor.Stimulation(IOIDs, Args)
xor.RunAndStore(DBdata, MySim, IOIDs, Args, Spikes, Trials, Metadata, Changed)
