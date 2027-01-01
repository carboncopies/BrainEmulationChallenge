# xor_recording.py
# Randal A. Koene, 20270101

'''
What the scripts that record an XOR (xor_scnm) network have in common: loading the
model, the stimulation, and storing the recording in the shared NES storage.
Used by acquisition_template.py, sub1_acquisition.py, sub2_acquisition.py and
xor_scnm_acquisition_direct.py.

The analysis gets the recordings from NES by their ID. See "Recordings" in README.md.
'''

import argparse
import random

import vbpcommon as vbp
import BrainGenix.NES as NES

WINDOW_MS = 100.0  # the length of a trial

# When the inputs fire, in ms from the start of the trial. In the name of a case the
# first digit is input A and the second is input B.
CASES = {
    '00': {},
    '01': {'InB': [0.0]},
    '10': {'InA': [0.0]},
    '11': {'InA': [0.0], 'InB': [0.0]},
}
NOVEL_CASES = {
    'A_twice': {'InA': [0.0, 20.0]},
    'B_twice': {'InB': [0.0, 20.0]},
    'A_then_B': {'InA': [0.0], 'InB': [30.0]},
    'B_then_A': {'InB': [0.0], 'InA': [30.0]},
}


def Arguments(Description:str):
    '''The command line of an XOR recording script. Add your own arguments to what this returns.'''
    Parser = argparse.ArgumentParser(description=Description)
    Parser.add_argument("-modelname", default="xor_scnm-tuned", type=str, help="Name of neuronal circuit model previously saved")
    Parser.add_argument("-Host", default="localhost", type=str, help="Host to connect to")
    Parser.add_argument("-Port", default=8000, type=int, help="Port number to connect to")
    Parser.add_argument("-UseHTTPS", default=False, type=bool, help="Enable or disable HTTPS")
    Parser.add_argument("-ExpsDB", default="./ExpsDB.json", type=str, help="Path to experiments database JSON file")
    Parser.add_argument("-timeout_s", default=120.0, type=float, help="RunAndWait timeout (s)")
    Parser.add_argument("-stimulation", default="regular", choices=["regular", "jitter", "noise", "novel"],
        help="regular is in-domain. Out-of-domain are: jitter (input spikes shifted in time), noise (extra input spikes) "
             "and novel (after the regular trials, inputs that fire twice or one after the other)")
    Parser.add_argument("-repetitions", default=10, type=int, help="How often each case is tested")
    Parser.add_argument("-jitter_ms", default=10.0, type=float, help="For jitter: shift input spikes by at most this much")
    Parser.add_argument("-noise_rate_hz", default=5.0, type=float, help="For noise: rate of the extra spikes of each input neuron")
    Parser.add_argument("-stim_seed", default=0, type=int, help="Random seed of jitter and noise. Ground truth and submission need the same one")
    Parser.add_argument("-batch", default="", type=str, help="Name for recordings that belong together")
    vbp.AddLoginArgs(Parser)
    return Parser


def Load(Args, scriptversion:str)->tuple:
    '''Loads the model into a new simulation. Returns DBdata, the simulation and the IDs of the
    input and output neurons.'''
    DBdata = vbp.InitExpDB(Args.ExpsDB, 'acquisition', scriptversion, _initIN={'modelname': Args.modelname}, _initOUT={})

    # Find I/O IDs corresponding with the modelname
    DBconnectome = vbp.GetMostRecentDBEntryOUT(DBdata, 'connectome', False, Args.modelname, exit_on_error=True)
    if 'IOIDs' not in DBconnectome:
        vbp.ErrorExit(DBdata, 'Experiments database error: Missing IOIDs in most recent entry for modelname '+str(Args.modelname))
    IOIDs = DBconnectome['IOIDs']
    print('XOR input and output neurons: '+str(IOIDs))

    ClientCfg = NES.Client.Configuration()
    ClientCfg.Mode = NES.Client.Modes.Remote
    ClientCfg.Host = Args.Host
    ClientCfg.Port = Args.Port
    ClientCfg.UseHTTPS = Args.UseHTTPS
    vbp.SetLogin(ClientCfg, Args)  # your BrainGenix login, see PythonClient/setup-credentials.sh
    try:
        ClientInstance = NES.Client.Client(ClientCfg)
        if not ClientInstance.IsReady():
            vbp.ErrorExit(DBdata, 'NES.Client error: not ready')
    except Exception as e:
        vbp.ErrorExit(DBdata, 'NES.Client error: '+str(e))

    SimulationCfg = NES.Simulation.Configuration()
    SimulationCfg.Name = "Netmorph-"+Args.modelname
    SimulationCfg.Seed = 0
    try:
        MySim = ClientInstance.CreateSimulation(SimulationCfg)
        MySim.ModelLoad(Args.modelname)
    except Exception as e:
        vbp.ErrorExit(DBdata, 'NES error: model load failed: '+str(e))
    print("Loaded neuronal circuit model "+Args.modelname)
    return DBdata, MySim, IOIDs


def Neurons(IOIDs:dict, NumNeurons:int)->list:
    '''Describes every neuron for the recording.'''
    Known = {}
    for InputID, Label, Role, Channel in (('InA', 'PyrIn_A', 'input', 1), ('InB', 'PyrIn_B', 'input', 2), ('Out', 'E', 'output', -1)):
        IDs = IOIDs.get(InputID, [])
        for i, n in enumerate(IDs):
            Known[n] = {'label': Label + (str(i+1) if len(IDs) > 1 else ''), 'role': Role, 'input_channel': Channel}
    return [{'neuron_id': n, **Known.get(n, {'label': 'neuron_%d' % n, 'role': 'extended_network'})} for n in range(NumNeurons)]


def Trial(IOIDs:dict, Case:str, t_start:float, rep:int)->tuple:
    '''One trial. Returns its imposed spikes (t_ms, neuron ID) and its entry in the list of trials.'''
    Inputs = {**CASES, **NOVEL_CASES}[Case]
    Spikes = [(t_start+t, n) for InputID, Times in Inputs.items() for t in Times for n in IOIDs[InputID]]
    return Spikes, {'t_start': t_start, 't_end': t_start+WINDOW_MS, 'case': Case, 'phase': 'test', 'rep': rep}


def Stimulation(IOIDs:dict, Args)->tuple:
    '''The stimulation that the arguments ask for. Returns the imposed spikes, the trials, and
    the metadata that describes it.'''
    Kind = Args.stimulation
    Settings = {'repetitions': Args.repetitions, 'trial_ms': WINDOW_MS}
    Order = []
    for r in range(Args.repetitions):
        # Two orders, so that a case does not always follow the same one
        Order += [(Case, r) for Case in (['00', '11', '01', '10'] if r % 2 == 0 else ['00', '10', '01', '11'])]
    if Kind == 'novel':
        Order += [(Case, r) for r in range(Args.repetitions) for Case in NOVEL_CASES]

    Spikes, Trials = [], []
    for i, (Case, r) in enumerate(Order):
        TrialSpikes, TrialEntry = Trial(IOIDs, Case, i*WINDOW_MS, r)
        Spikes += TrialSpikes
        Trials.append(TrialEntry)

    Random = random.Random(Args.stim_seed)
    if Kind == 'jitter':
        Settings['jitter_ms'] = Args.jitter_ms
        # A spike stays in its own trial
        Spikes = [(min(max(t+Random.uniform(-Args.jitter_ms, Args.jitter_ms), t//WINDOW_MS*WINDOW_MS), (t//WINDOW_MS+1)*WINDOW_MS-1.0), n)
                  for t, n in Spikes]
    if Kind == 'noise':
        Settings['noise_rate_hz'] = Args.noise_rate_hz
        for n in IOIDs['InA']+IOIDs['InB']:
            t = Random.expovariate(Args.noise_rate_hz/1000.0)
            while t < len(Order)*WINDOW_MS:
                Spikes.append((t, n))
                t += Random.expovariate(Args.noise_rate_hz/1000.0)

    return sorted(Spikes), Trials, {
        'condition': 'in-domain' if Kind == 'regular' else 'out-of-domain',
        'stimulation': {'name': 'xor-'+Kind, 'settings': Settings, 'seed': Args.stim_seed},
    }


def RunAndStore(DBdata:dict, MySim, IOIDs:dict, Args, Spikes:list, Trials:list, Metadata:dict, Changed:str='')->str:
    '''Runs the trials, stores the recording in NES and returns its ID. Changed says in a few
    words what was changed in the loaded model, if anything.'''
    runtime_ms = Trials[-1]['t_end']
    print('Running %d trials, %.0f ms...' % (len(Trials), runtime_ms))
    vbp.AddInputToDB(DBdata, 'Ephys', {'runtime_ms': runtime_ms, 'stimulation': Metadata['stimulation']})
    try:
        MySim.SetSpecificAPTimes(TimeNeuronPairs=Spikes)
        MySim.RecordAll(_MaxRecordTime_ms=-1) # record for the entire runtime
        Connectome = MySim.GetConnectome()
        MySim.RunAndWait(Runtime_ms=runtime_ms, timeout_s=float(Args.timeout_s))
    except Exception as e:
        vbp.ErrorExit(DBdata, 'NES error: the run failed: '+str(e))

    Metadata = {'example': 'xor', **Metadata}
    if Args.batch:
        Metadata['batch'] = Args.batch
    if Changed:
        Metadata['network_state'] = {'changed': Changed}
        Metadata.setdefault('description', 'Changed: ' + Changed)   # shown in the list of the BrainGenix-Manager
    try:
        RecordingID = MySim.SaveRecording(Neurons(IOIDs, len(Connectome['ConnectionTargets'])), Trials, Spikes, Metadata,
                                          Weights=[('start', 0.0, Connectome)])
    except Exception as e:
        vbp.ErrorExit(DBdata, 'NES error: '+str(e))
    vbp.AddOutputToDB(DBdata, 'recording', RecordingID)
    vbp.UpdateExpsDB(DBdata)
    print('Stored the %s recording: %s' % (Metadata['condition'], RecordingID))
    return RecordingID
