# Using XOR Simple Compartmental Netmorph scripts

1. Run `./xor_scnm_groundtruth_reservoir.py -modelfile nesvbp-xor-res-sep-targets`
   to produce a model with realistic neurites and save it on the server with the
   default model name `xor_scnm`.

2. Run `./xor_scnm_groundtruth_connectome.py` to tune and prune the reservoir into
   a connectome that is able to support the spiking XOR I/O function. This is
   saved on the server with the default model name `xor_scnm-tuned`. The IDs of the
   input and output neurons are stored in the metadata of the model (`io_neurons`).

3. Run `./xor_scnm_acquisition_direct.py` to run test activity on the model and
   acquire data from the virtual tissue.

## Recordings

These scripts run the XOR trials on the tuned model and store the recording (spikes,
membrane potentials, trials, stimulation) in the shared NES storage:

- `acquisition_template.py`: the ground truth. Copy it for your own experiments.
- `sub1_acquisition.py`: a submission with changed dynamics (no after-hyperpolarization).
- `sub2_acquisition.py`: a submission that lacks a neuron.
- `test_submission_acquisition.py`: a submission with a change of known size, to test whether scores
  fall as a submission differs more. `-weight_factor 0.9` weakens all connections, and `-rewire 4` moves
  4 connections to other pairs of neurons.

Each prints the ID of its recording. `xor_scnm_acquisition_direct.py` also stores what it
records. What the scripts have in common is in `xor_recording.py`.

```
M="-Host pve.braingenix.org -modelname rkoene-xor_scnm-tuned -batch my-test"
./acquisition_template.py $M
./sub1_acquisition.py $M
./acquisition_template.py $M -stimulation noise
./sub1_acquisition.py $M -stimulation noise
```

`rkoene-xor_scnm-tuned` is the shared XOR model on that server. Without `-modelname` the scripts
use your own `xor_scnm-tuned`. They read the input and output neurons from the metadata of the
model. For older models that lack them there, the scripts look in your local `ExpsDB.json`.

`-stimulation` is `regular` (in-domain), or `jitter`, `noise` or `novel` (out-of-domain). Jitter and
noise are random. Ground truth and submission get the same draws as long as `-stim_seed` is the same.

Collecting data ends here. Analysis is a separate step that starts from the IDs. To get a recording back, on any computer:

```python
path = MyClient.Storage_FetchRecording(recording_id)
spikes = pandas.read_hdf(path, "spikes_raw")   # the other tables: PythonClient BrainGenix/NES/Tools/Recording.py
```

To score a submission against the ground truth, use `analyse_recordings.py` in the
[data-science](https://gitlab.braingenix.org/carboncopies/data-science) repository.

Storing needs NES 1.14.0 and the Python packages in `requirements.txt` (run `Tools/Update.sh`).

## Using the virtual Python environment

The BrainEmulationChallenge repository comes with `Tools/Setup.sh` and `Tools/Update.sh`
scripts that assume you are using a virtual environment to set up necessary Python
modules.

The `Run.sh` script provided for the xor_scnm example includes activation of the
virtual environment (`source venv/bin/activate`).

If you are running the scripts described above independently you may need to
activate the virtual environment explicitly first. The `venv` folder is located
at the root of the repository (BrainEmulationChallenge/venv). So, to activate
from the `xor_scnm` folder:

```
source ../../../venv/bin/activate
```

## Default dynamics

The XOR Simple Compartmental (xor_scnm) example uses Netmorph to grow the
structure of the model and uses the default parameter values for SC neuron
dynamics as specified for NES-embedded Netmorph.

These are specified in the BrainGenix-NES repository, in file
Source/Core/Netmorph/NetmorphManagerThread.cpp, as follows:

```
const std::map<synapse_type, float> conductances_nS = {
    { syntype_AMPAR, 40.0 },
    { syntype_NMDAR, 60.0 },
    { syntype_GABAR, -40.0 },
    { syntype_candidate, 0.0 },
    { syntype_GluR, 40.0 },
    { syntype_iGluR, 40.0 },
    { syntype_mGluR, 40.0 },
};

struct DynamicPars {
    float neuron_Vm_mV = -60.0;
    float neuron_Vrest_mV = -60.0;
    float neuron_Vact_mV = -50.0;
    float neuron_Vahp_mV = -20.0;
    float neuron_tau_AHP_ms = 30.0;
    float neuron_IPSP = 870.0; // nA
};

struct PSPTiming {
    float neuron_tau_PSPr = 5.0;
    float neuron_tau_PSPd = 25.0;
};
```

Use the PythonClient BrainGenix API function Simulation.EditSCNeuron() to
change dynamic parameters.
