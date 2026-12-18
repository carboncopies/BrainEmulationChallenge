# The Brain Emulation Challenge

## Overview

[![The Brain Emulation Challenge](https://videos.carboncopies.org/media/original/thumbnails/user/admin/34a71d3a739942fb8fb8f2d5502d5d00.brain-emulation-challenge.mp4_fa74ipQ.jpg)](https://videos.carboncopies.org/embed?m=yY1QRzTQA)  
*Video explaining the Brain Emulation Challenge*

The Brain Emulation Challenge aims to accelerate neural circuit reconstruction and brain emulation by creating standardized reference brains with fully understood circuit structure and functional representations. With the advent of high-throughput electron microscopy (EM), expansion microscopy (ExM), Calcium and voltage imaging, and co-registered combinations of these techniques, we can now acquire high-resolution data sets that span multiple brain regions or entire small animal brains.

## The Problem

Current neuroscience research relies on correlational studies, which are indirect methods for studying a complex system. Large-scale, high-resolution reconstruction of brain circuitry is needed to achieve mechanistic explanations and predictions of cognitive function. However, there is a lack of published and validated attempts to reconstruct neuronal circuit function that successfully reproduces the full range of information processing.

## The Solution

[![Autoassociative Memory Region](https://videos.carboncopies.org/media/original/thumbnails/user/tliao/a2b048e69c3f4ea0875c311f22a175dc.Autoassociative-Growing.mp4_UAErCF4.jpg)](https://videos.carboncopies.org/view?m=JhUaaxbC5)  
*Video demonstrating Autoassociative Growing*

We propose creating a multi-tiered training data set generated from carefully crafted in-silico models of virtual "ground-truth" brain tissue. This approach has been successful in artificial intelligence, where standardized data sets and challenges have driven algorithmic improvements.

## Challenge Series

Our challenge series consists of successively more sophisticated data sets, each with associated abstractions and simplifications. By gradually increasing the complexity of the data sets, we can aid testing and improvement of analysis and translation methods. For more information on the challenge levels, please visit our website at https://braingenix.org/Challenge/Overview/.

Why take the brain emulation challenge? Why take a challenge that is providing virtual brain data from generated neural tissue?

If your system identification and reconstruction method successfully discovers the neural circuit and translates its meaningful cognitive function, which was hidden in the data your method analyzed, and about which we know everything, for which we can verify and validate exactly how well the reconstructed result performs a specific function, then we have much stronger reason to believe claims about reconstructions and discovered function from unknown biological neural tissue.

It is a way to test qualitatively and quantitatively if a proposed method can indeed discover and extract what it is meant to find, establishing trust that it is able to deliver a specific and correct working model based on collected brain data.

## Getting Started

To participate in the challenge, please review the challenge levels and associated data sets on our website. Implement your analysis and translation methods on the provided data sets and submit your results.

## Dependencies

This project is built on the BrainGenix platform for WBE research. We specifically use the following components from BrainGenix:
 - [NES](https://gitlab.braingenix.org/carboncopies/BrainGenix-NES)
 - [API](https://gitlab.braingenix.org/carboncopies/BrainGenix-API)
 - [PythonClient](https://gitlab.braingenix.org/carboncopies/BrainGenix/NES/PythonClient), as the `PythonClient` submodule
 - [NetworkViewer](https://gitlab.braingenix.org/carboncopies/BrainGenix-NetworkViewer), the 3D viewer for Netmorph-grown networks, as the `src/components/netmorph_viewer` submodule

Clone with `git clone --recurse-submodules`. To bring a checkout up to date, with the submodule versions it pins and
its Python dependencies, run `./Tools/Update.sh`.

### Changing the PythonClient or NetworkViewer version

Each submodule is pinned to a tagged release. To move one, name the tag:

```bash
./Tools/PinClient.sh --list     # available releases
./Tools/PinClient.sh 1.1.0      # check out that tag and commit the pin
./Tools/PinClient.sh --check    # which release is pinned (CI runs this)
./Tools/PinViewer.sh 1.0.0      # the same for the network viewer
```

Then push the branch and open an MR. CI fails if a submodule points at an untagged commit.

## Logging in to the BrainGenix API

Scripts log in to the BrainGenix API with your own BrainGenix account, named
like your account on the VM. Set it up once:

1. **Your password**, once per VM, on that VM, from any folder:

   ```bash
   sudo braingenix-set-password
   ```

   It makes your account if you don't have one yet. If you use more than one
   VM, choose the same password on each. "command not found" means it isn't
   installed on that VM yet: ask an admin.

2. **Save your login**, once on each computer you run scripts from (the VM,
   your laptop), after `git submodule update --init PythonClient`:

   ```bash
   PythonClient/setup-credentials.sh                                             # on the VM
   PythonClient/setup-credentials.sh --host pve.braingenix.org --port 8000      # on a laptop
   ```

   It explains and asks for your username and password, checks them with the
   server and saves them. From then on, scripts log in by themselves.

Details and troubleshooting: `PythonClient/Docs/LoggingIn.md`. Admins manage
accounts and roles with `Tools/ManageUsers.py` in BrainGenix-API; see its
`Docs/API.md`, section "Users, roles and passwords".

## Working with stored data

Netmorph outputs, saves, models, renders and Neuroglancer datasets are stored on
the server, each with metadata: who made it, from what, how it ended, and your
own fields such as batch, sample and results. How to add to it, find and fetch
stored data, and mark results to keep: [doc/Working-with-stored-data.md](doc/Working-with-stored-data.md).

## Local server integration

For local development, run BrainGenix-API and BrainGenix-NES first, then run challenge scripts against the local API endpoint. The Python dependencies are listed in `requirements.txt`.

Example:

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
cd src/models/xor_scnm
./Run.sh -H localhost -P 8000
```


## License

This project is licensed under the AGPLV3 license.

## Contact

For questions or feedback, please contact us at contact@carboncopies.org.
