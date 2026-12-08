# Netmorph network viewer

A 3D viewer and measurement sheet for networks grown by Netmorph, for any
model: the cell groups, fibre classes and pathways come from Netmorph's output
files, not from a fixed list. It works without the realism tester, and uses the
tester's metric names where it shows the same quantity.

`netmorph_viewer.py` reads Netmorph output (from disk, or through the NES API)
and writes a viewer folder: `index.html`, three.js in `vendor/`, and one
`data/<OutputID>.json` per network. Open the folder over HTTP (`-serve` does
this) or upload it to any static web host.

## Making a viewer

From `src/components/netmorph_viewer`, with the BrainEmulationChallenge venv:

    # Samples 0-3 of a batch, using the ExpsDB the batch script wrote
    # (it also supplies the parameters, scores and versions shown):
    ./netmorph_viewer.py -ExpsDB ../../models/autoassociative/ExpsDB_phase0_nm2026.11.0.json -samples 0 1 2 3 -out ~/viewer_phase0

    # Any output IDs (the UUID at the end of NetmorphOutputDirectory) or directories:
    ./netmorph_viewer.py -outputs 496a3363-6945-4e17-b232-8ff602aed3ac -out ~/viewer_misc

    # What is available (on the VM's disk: every user's outputs, with their owner):
    ./netmorph_viewer.py -list

Running again with the same `-out` adds networks to that viewer, so one viewer
can hold networks from several batches; the comparison table then shows which
batch record each came from.

## Reading through the API (e.g. on a laptop)

Add `-api` with the API's address. Files are fetched with the NES routes
`Netmorph/ListOutputs`, `Netmorph/ListOutputFiles` and `Netmorph/GetOutputFile`
(NES 1.8.0 or later, PythonClient 1.1.0 or later) and cached in
`~/.cache/netmorph_viewer`. It logs in with your saved BrainGenix login (see
PythonClient `Docs/LoggingIn.md`):

    # from a laptop
    ./netmorph_viewer.py -api -Host pve.braingenix.org -Port 8000 -ExpsDB <ExpsDB.json> -samples 0 1 -out ./viewer -serve

Any output can be fetched by its ID, whoever made it. `-list` shows your own
outputs; add `-owner <user>` for someone else's. Outputs made with the old
shared login belong to `Admonishing`:

    ./netmorph_viewer.py -api -Host pve.braingenix.org -Port 8000 -list -owner Admonishing

Compressed outputs (`<name>.zst`) are fetched as they are and decompressed
locally, with the `zstandard` package if installed, else the `zstd` command.

## Viewing

    ./netmorph_viewer.py -out ~/viewer_phase0 -serve

starts a web server on localhost (port 8765, `-serveport` to change) and opens
the browser. Browsers block a page opened from disk (`file://`) from reading its
data files, which is why it needs the server. On the VM, forward the port from
your laptop first: `ssh -p 2200 -L 8765:localhost:8765 <user>@pve.braingenix.org`,
then open http://localhost:8765/. Or copy the folder to your laptop and run
`python3 -m http.server 8765` inside it.

The page needs WebGL for the 3D view; without it the tables, charts and maps
still work.

## What the page shows

- **3D view** of the selected network: the node trees per cell group and
  fibre class (axon, dendrite, and the oblique and tuft branches Netmorph
  marks on pyramidal dendrites), somas, and contact points per pathway (up to
  20,000 drawn per pathway). Every 6th node along unbranched fibre is drawn
  (`-keepevery`); all measurements use every node.
- **Pathways**: contacts, connection probability (`conn_prob`), contacts per
  connected pair (`syn_per_pair`), the most on one pair, the share held by the
  top 10% of pairs, and targets and sources per cell. Contacts are counted as in
  the realism tester: one per AMPAR or GABAR line (NMDAR lines repeat an AMPAR
  contact), autapses excluded. They are Netmorph's synapses, before conversion
  to NES.
- **Cells**: count, share (`proportion`), axon and dendrite length per cell
  (`length.axon`, `length.dendrite`; apical dendrite counts as dendrite).
- **Profiles**: fibre length by depth, contacts per connected pair, and
  contact depth, per pathway.
- **Axon and dendrite fields** for a chosen pathway: presynaptic axon length
  against postsynaptic dendrite length, from the side and from above within the
  postsynaptic soma depth band.
- **All networks**: parameters, scores and connection probabilities of every
  network in the viewer.

Cell groups are named by region when each region holds one cell type (e.g.
PN, KC, MBON, APL), by type when there is one region (e.g. pyramidal,
interneuron), and by "region type" otherwise.

## Data format

`data/index.json` lists the networks; `data/<OutputID>.json` holds one network
(`format` 1). Coordinates are int16 µm, base64-encoded; Netmorph's z is
drawn as the vertical axis. See `build()` in `netmorph_viewer.py` for the
fields.
