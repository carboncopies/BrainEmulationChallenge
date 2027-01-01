# Realism tester

The realism tester checks how realistic a grown network model is. It reads a Netmorph output folder or a saved NES model, measures cell
counts and densities, neurite lengths and reach, connectivity, pathways, pile-ups and 3D density heat maps, and compares them with a
profile of reference values for that kind of model (an "example", such as the CA3 autoassociative network or the Drosophila mushroom
body). It writes a report to open in a browser, plus JSON, text and grid files that scripts in a development loop can use. It only reads
files: no NES API, no simulation.

History: written by John Jose's AI as `src/models/autoassociative/NetmorphParOptim/recipe_v2/randal_reply_n/realism_tester` on his work
branches, extended by Randal's Claude session, and moved here on 2026-12-11 to serve every example. Paths starting with `../` in the older
notes below (CHANGES_*.md, profiles/VERIFICATION_NOTES.md) refer to that folder on John's branches.

## Quick start

On the VM (system `python3` has numpy and scipy; compressed `.zst` files are read with the `zstd` command):

```
cd ~/src/BrainEmulationChallenge/src/components/realism_tester
python3 realism_tester.py --model /var/lib/BrainGenix/NES/Admonishing/NetmorphOutput/<uuid> --name my_model --profile ca3_verified --out ~/realism_reports/my_model
```

- `--model` is a Netmorph output folder (plain or with `.zst`/`.gz` files) or a saved NES model file. The `ExpsDB_*.json` file of a sample batch gives each sample's `NetmorphOutputDirectory`. Repeat `--model` (with one `--name` each) to compare several models in one report.
- `--profile` picks the reference values: `ca3_verified` (autoassociative / CA3, default), `drosophila_mushroom_body_verified` (mushroom body; cell types are taken from the region names), `v1_verified`. The profile files are in `profiles/`.
- A run takes from a few seconds to about half a minute, and under 1 GB of memory, for networks of 30-360 cells.
- Open `<out>/report.html` in a browser; it is one self-contained file (copy it to your laptop if needed). `summary.txt` is the same comparison as plain text, `results.json` holds everything for scripts.

**From BrainGenix-Manager.** Select a Netmorph output or a model on the Experiments page and click **Test realism**: the test runs on the NES server
and the report opens in your browser. See "On an NES server" below for what that needs.

**Reading the report.** Each reference row gets a status:
- **pass**: the model value is inside the reference range (or within the stated tolerance of the reference value);
- **flag**: outside it. A flag is not necessarily a defect: a scaled-down model can differ on purpose, and that should be declared with a reason;
- **unknown**: the profile has no reference value for this measure yet;
- **info**: shown for context, not comparable like for like;
- **n/a**: the model has no such measure (for example, a cell type the profile knows but the model doesn't have).

Rows say whether their reference was verified in the primary paper. The pathway table in `summary.txt` lists contacts between every pair of cell
types and marks pathways the profile does not expect.

**Current limits** (Dec 11 2026): the CA3 profile is well filled; the mushroom body profile is mostly empty (most rows show "unknown") and
V1 is partly filled. Preparing a profile for each example, with a reason for every value, is the next step for the team.
NES model files saved before 2026-12-16 (file version 0) store every neurite twice and lose the axon/dendrite labels; the tester then
infers them, so prefer the Netmorph folder where both exist. Files from NES with format version 1 store each neurite once with its label,
and the Netmorph label, type and region of every cell. Optional: `--step1 FILE` evaluates a model against a versioned step-1 assumptions
file (John's process), with PASS/FAIL per gate.

## Usage

```
python3 realism_tester.py --model <path-or-id> [--model ...] [--name LABEL ...] --profile ca3_verified --out <folder>
```

- `--model` takes any of:
  - a Netmorph output folder (`*_net.txt.neurons`, node files, `.synapses`, `.nibr.clp`), with plain files or files compressed one by one to `<name>.zst` (as on the VM since Dec 5 2026) or `<name>.gz`, in any mix. If both a plain and a compressed copy exist, the plain one is read. `.zst` uses the python `zstandard` module if installed, otherwise the `zstd` command;
  - a converted NES model file (the saved model under `.../Admonishing/Models/`), plain or compressed as `<name>.zst` or `<name>.gz`. A compressed model is unpacked into memory, which takes about its unpacked size in RAM; a plain one is memory-mapped;
  - an id resolved through `roots.json`: an alias such as `s66666`, a Netmorph uuid, or an NES model name (a compressed `<name>.zst` or `.gz` is found too).

  You can repeat `--model`; the report then has a model selector.
- `--format auto|netmorph|nes`: `auto` detects the format, a folder with `*_net.txt.neurons` means NetMorph, and a file with a valid NES saver header means NES. For an alias that has both forms, `auto` picks NetMorph.
- `--profile ca3_verified (default) | ca3 | drosophila_mushroom_body | v1 | path/to/profile.json`. The default is `ca3_verified` (71 entries, 51 verified, 20 unverified; 4 of those are the pile-up design check, for which there is no literature); the old `ca3` has no verified entry. The profile name and its verified/unverified counts are printed on stdout, in `summary.txt` and `results.json`, and shown in the HTML header.
- `--name LABEL` (one per `--model`) labels each model in the report.
- `--voxel 20` sets the heat-map voxel size in µm.
- `--even-draws 10` (added 2026-12-31) sets how often the even spread of the arbors is drawn for `pileup_crowding` (below); `0` turns it off. It takes 0.2 to 3 s per model.
- `--region disc:cx,cy,cz,R,T` or `--region-from <NetMorph folder>` sets the model volume and centre. NES files carry no region geometry, so without this option the convex hull of the somata is used.
- `--cell-types FILE|NETMORPH_DIR` supplies type names. NES files of version 1 store the Netmorph type of each cell, which is then the default; for older NES files they are inferred from the outgoing receptor type.
- `--types-from netmorph|region` (added 2026-12-11): in Netmorph input, take each cell's type from the neuron file's type column (default) or from its region label. A profile can set this with `"type_source": "region"`; the mushroom body profile does, because there every cell grows from the pyramidal or interneuron template and the real type (PN, KC, MBON, APL) is the region.
- Cell types stored with the data (added 2026-12-16): NES 1.9.0 keeps metadata beside every stored item (`metadata.json` in a Netmorph output folder, `<model>.metadata.json` beside a NES model; see NES `Docs/Metadata.md`). When its `user.cell_types` is set, `{"by": "region" | "neuron", "map": {name: type}}`, the tester uses it unless `--cell-types` or `--types-from` is given; `--no-metadata` ignores it. With types by region, each cell's region is read from the input itself; only a NES model that stores no regions takes them from the Netmorph output it links to (`links.netmorph_output`) in the same NES storage. `results.json` names the source in `cell_type_source`. Scripts can set the map with PythonClient 1.5.0 (`metadata={"cell_types": ...}` or `cell_types_from_regions=True` on a Netmorph run).
- `--no-one-axon-rule` turns off a rule for NES input only: by default, synapse-free neurite trees of a cell whose axon is already known count as dendrite.
- `--volume-um3 V` sets the model volume directly.
- `--recording FILE_OR_FOLDER` (added 2026-12-31) gives spike data of the model for the dynamic measures; with one `--model`, repeat for several recordings. `--no-recordings` turns off the search for them in the NES storage. See "Dynamic measures".
- `--step1 FILE` (2026-12-07) also evaluates each model against a versioned step-1 file such as `../randal_dec6/STEP1_ASSUMPTIONS_v2.json`; the targets are read from that file, never set by the tester. Writes `step1.txt` and a `step1` block in `results.json`. See `CHANGES_2026-12-07.md`.

Requirements: Python 3 with numpy, plus scipy only for the convex-hull fallback and h5py only for recordings stored in NES. No pandas, no network. Tests: `python3 -m unittest discover -s tests -v` (CI runs `pytest tests`); most run on a tiny synthetic model, and they also round-trip a synthetic Netmorph folder (plain, then compressed) and a synthetic NES binary (plain, then compressed).

## On an NES server
`server/InstallOnServer.sh` installs a release of the tester on the machine that holds the NES storage, with its own Python environment, and the
command `braingenix-realism-test`:

```
git clone --depth 1 --branch <release tag> https://gitlab.braingenix.org/carboncopies/virtual-brain/BrainEmulationChallenge.git ~/bec-install
sudo ~/bec-install/src/components/realism_tester/server/InstallOnServer.sh --version <release tag>
braingenix-realism-test --profiles
braingenix-realism-test --kind Model --owner <owner> --profile ca3_verified <model name> > report.tar.gz
```

The command (`stored_item.py`) takes the kind (`NetmorphOutput` or `Model`), owner and ID of a stored item, no paths. It only reads the storage: the
report is made in a temporary folder and goes to stdout as a `.tar.gz` with `report.html`, `summary.txt`, `results.json` and `run.json` (what was
tested, with which release and profile, and which recordings were used); the grids are left out. BrainGenix-Manager runs it over SSH. For a model whose metadata links to a stored
Netmorph output, it takes the model volume from that output's region (`--region-from`); without one, the convex hull of the somata is used, as always.
`--profiles` lists the profiles as JSON; a profile with a `_verified` copy is left out.

## Outputs (in `--out`)
| file | content |
|---|---|
| `report.html` | Self-contained page that opens from disk, with no server, no CDN and data embedded. Every part says what was measured and how to read it (texts in `rt/explain.py`). Tabs: checks vs literature (status, evidence, reference, tissue, comments); pathways (contacts per pathway, marked against the profile's expected ones, and connection probability against distance); 3D heat map (grid selector; log/linear scale; XY, XZ and YZ slices with sliders, starting at the region centre; region zoom; max projection; pile-ups against an even spread; rotatable 3D voxel view); radial profile (axon ball plot plus ball-index table); dynamics (recall, activity and scores from recorded spikes, when there are any); all metrics (n, mean, median, SD, min, p10, p90, max); model metadata and notes. Hash links `#tab=heat&model=1` open a given view. |
| `results.json` | Every metric with all statistics, every literature comparison with its status, and the model metadata. |
| `summary.txt` | Plain-text table of the literature comparisons. |
| `grids/<model>/*.npy`, `grids.json` | Full-precision float32 grids (nx, ny, nz) with their origin, voxel size and units. There are length densities per kind × type, soma and synapse densities, and, for NES input, volume fractions. |
| `radial.json` | Radial profiles (column and slab) and ball indices. |

## Checks (Randal's list → metric ids)
Every metric is a distribution over cells or pairs. The report shows the mean and the median, plus n, SD, min, max, p10 and p90.
| Randal's check | metric id(s) |
|---|---|
| proportions of cell types | `proportion.<T>` |
| cells per volume | `cells_per_volume` (volume: region, `--region`, or soma convex hull; the source is stated) |
| density per cell type | `cells_per_volume.<T>` |
| total dendrite / axon length per cell | `length.dendrite.<T>`, `length.axon.<T>` (sum of all segments) |
| average and max spherical range | `reach_max.<K>.<T>` (farthest arbor point from the soma centre, per cell: the mean and median over cells, and the max over cells); `reach_mean.<K>.<T>` (length-weighted mean distance) |
| target cells per type and per target type | `targets.<T>`, `targets.<T>.to.<U>` (distinct cells; autapses excluded and counted separately in `autapses.<T>`) |
| source cells per type and per source type | `sources.<T>`, `sources.<T>.from.<U>` |
| synapses on axons and dendrites per type | `syn_axon.<T>[.to.<U>]` (contacts made), `syn_dendrite.<T>[.from.<U>]` (contacts received) |
| (extra) connection probability, contacts per pair | `conn_prob.<T>.to.<U>`, `syn_per_pair.<T>.to.<U>` |
| 3D heat map of axon and dendrite density | grids `<K>_length.<T>` (km/mm³ = µm/µm³), `<K>_volfrac.<T>` (when radii exist), `soma.*`, `synapse.all`; radial profile and `ball_index.<K>.<T>` = slab density at r < R/3 ÷ density at 2R/3 ≤ r < R |

Contacts: one per synapse, i.e. one per AMPA or GABA record. NMDA records duplicate an AMPA contact and are skipped.

## Measures added 2026-12-11 (`rt/extra.py`)

Definitions are in the docstring of `rt/extra.py`. In short:
- several regions: Netmorph's space-separated region list is read; the model volume is the union of the region discs, and `cells_per_volume.<T>` uses the region(s) where type T sits. Each type's ball index is taken around its own region when regions differ.
- pathways: a table of contacts per presynaptic -> postsynaptic type (share, connection probability, synapses per pair), marked against the profile's `"pathways": {"expected": [...]}`; `pathway.off_share` is the share of contacts on unlisted pathways.
- reach (decision h / C-03): `targets_frac.<T>.to.<U>`, `conn_dist_ratio.<T>.to.<U>` with the full curve in `tables.conn_vs_distance`, `tip_path`, `tortuosity` (these two, and `syn_path_from_soma`, need the neurite trees: Netmorph output, or a NES model file of version 1 grown by Netmorph), `half_length_radius`, and the per-cell radial profile in `tables.own_radial`.
- pile-ups (decision i / A-04): `pileup_top10`, `pileup_cv`, `pileup_clusters`, `pileup_cluster_share`, taken from the heat map within each type's own footprint. Each depends on the number of cells and the region, so they are for reading, not for a gate.
- pile-ups against an even spread (added 2026-12-31, `rt/evenspread.py`): `pileup_crowding.<K>.<T>` is how dense the place is where an average µm of the neurite lies, divided by the same when the model's own arbors are each turned by a random angle and put on cells spread evenly over the same region (mean of `--even-draws` draws; the same seed every time, so results repeat). 1 = no pile-up. The geometry is in the reference, so one fixed limit works for every model: gate it with a profile entry or a step-1 `tester` item such as `{"metric": "pileup_crowding.axon.pyramidal", "stat": "mean", "range": [null, 1.5]}`. On 11 networks dendrites (which nothing attracts) gave 0.94-1.06, axons without a ball 0.96-1.28, a network with known clumps 1.76-1.93, balled-up axons 2.8-49. An arbor coiled up on itself is not seen (see `tortuosity`); types with one cell get no value. `pileup_cv_even` and `pileup_top10_even` give the older measures for the even spread.
- conductance (B-05, Dec 11): `g_in.<T>.from.<U>`, `g_exc.<T>`, `g_inh.<T>`: summed conductance x weight of incoming contacts per cell, in nS, from NES model files only. Inhibitory conductance is positive too, also for SC models, which store it as a negative number.

- onset delays (added 2026-12-31, `rt/delays.py`, NES model files of LIFC neurons only): `onset_delay.<T>.to.<U>` in ms per contact, `onset_delay_distinct` (1 = every contact has the same delay), and, when delays differ, `delay_dist_corr` and `delay_speed` (the conduction velocity they imply) against the path along the axon. That path is traced by the tester from the stored neurite trees, so it is an independent check of delays that NES derives from the morphology. Today NES gives every Netmorph-built synapse 1.1 ms (1.0001 ms in models saved before the units fix of 2026-12-14); the report then says that the delays are not tied to the shape of the model.
- circuits built by hand choose their delays (`OnsetDelay_ms`), so their profile gives a reason for each value: `"delays": {"status": "...", "set": [{"pathway": "input->output", "ms": 1.0, "reason": "..."}]}`, several per pathway if needed. The report shows the reasons, and `delay_no_reason` is the share of contacts without one (gate it with `"range": [null, 0]`).

Adding a measure: also add its explanation to `rt/explain.py`; `tests/test_report.py` fails without one.

Regions: Netmorph's `disc` and (since 2026-12-31) `hexagon` shapes are read. A hexagon's `radius` in the results is that of the disc with the same area; `corner_radius` is Netmorph's own. Before, a hexagon model got the outline of its somata as volume, so its `cells_per_volume` was too high. Other shapes still do.

## Dynamic measures (added 2026-12-31, `rt/recordings.py` and `rt/dynamics.py`)
What the cells do in a simulation, measured only when recorded spikes of the model are found; otherwise the report says "n/a: no spike data found" and
everything else is as before. Report only: nothing has a target yet. The results are in the tab Dynamics, in `summary.txt`, and under `dynamics` in
`results.json`.

**Where the spikes come from.** `--recording FILE_OR_FOLDER` (repeat for several), or, for a model or Netmorph output in an NES storage, the recordings
whose metadata links them to it. `--no-recordings` turns the search off. NES (from 1.14.0) keeps the recordings that scripts store with `SaveRecording` in
`<base>/<owner>/Recordings/<id>/`. The tester looks in their `metadata.json` for the links NES gives everything a simulation makes: `loaded_from` (the model, with its checksum: a recording
of an earlier version is left out), `simulation` or `netmorph_output`. A recording whose script changed the network (`network_state.changed`) is measured,
with a note that says what was changed. `in_storage()` in `rt/recordings.py` is the only code that knows this.

**Formats**, recognized by what is in the file, plain or compressed:

| format | files | measured |
|---|---|---|
| recall | John's `raw_<net>_<training>_Gon.json` / `_Goff.json`, with the training file `raw_<net>_<training>.json` | recall, activity, background |
| NES recording | `recording.h5`, as NES stores it (format version 1; PythonClient `BrainGenix/NES/Tools/Recording.py`). Needs `h5py` | activity; recall and background when it has trials of phase `retrieve` and the roles `principal` and `interneuron`, with the cues before, between and after the encoding trials apart |
| data-science | `<x>-spikes.csv`, `trial_map.json`, `network_config.json`, as in the data science stack; `trials.json` from `LIFtest.py` says which cells were cued | activity; recall and background with `trials.json` |
| trials | `trials.json`, `spikes.json`, and `criteria.json` for the scores | activity, scores (`spike_analysis/fscore.py`) |
| spike times | the reply of NES `GetSpikeTimes`, or `{"<cell id>": [ms, ...]}` | activity |

A new format needs a reader in `rt/recordings.py` and nothing else. Cell ids are NES neuron IDs, which are the positions of the cells in the model; a
recording with other cells than the model has is not measured, and the report says why. Membrane potentials are not used.

**Measures.** Per kind of cue: members recalled, the core, latency and its spread, spikes per member and bursts, duration, late spikes, spurious cells,
inhibition delay, and spikes per cue spike; per cell type: cells that fired and rate; and the background rate. Definitions are in the docstring of
`rt/dynamics.py`, explanations in `rt/explain.py` (`DYNAMICS`; a test fails when a column has none). Spontaneous retrieval is defined in the working doc but
not measured: it needs runs with background input. Without a model: `spike_analysis/measure_recording.py`.

## Profiles: how to add one, and how to add literature numbers
A profile is a JSON file in `profiles/`. Copy a stub (`v1.json`, `drosophila_mushroom_body.json`) and fill it in:
```json
{"name": "my_tissue", "description": "...", "species": "...", "tissue": "...",
 "type_map": {"excitatory": "pyramidal", "inhibitory": "interneuron"},
 "defaults": {"tolerance_rel": 0.5, "sd_k": 2.0},
 "comments": {"length.axon": "shown next to every length.axon.* check"},
 "literature": [
  {"metric": "length.dendrite.pyramidal", "stat": "mean", "value": 12481, "sd": 2999, "range": null, "unit": "um",
   "reference": "full citation + doi/PMC", "source_tissue": "rat CA3 pyramidal, slice", "evidence": "READ (abstract) | DERIVED | RECALLED | ...",
   "verified": false, "derived_estimate": false, "comparable": true, "comment": "optional"}]}
```
- `type_map` maps the model's type names to the profile's names. Several model types may not map to one profile type.
- `metric` uses the ids above, with profile type names. You can give several entries per metric, for example from different sources or tissues; each gets its own status row.
- Give `range: [lo, hi]` (either end may be `null`), or `value` with `sd`, or `value` alone. Leave both `value` and `range` null for a TODO entry, which shows as **unknown**.
- Mark `verified: true` only after checking the number in the original paper. Set `derived_estimate: true` when the number is your own derivation, or comes from a similar tissue or a model rather than a direct measurement. Set `comparable: false` when the quantity is not like for like (for example a whole-cell axon against a local patch); it is then shown as **info**.
- **Status rules:**
  - **pass**: inside the range, or within `sd_k`·SD of the value, or within ±`tolerance_rel` of a single value.
  - **flag**: outside.
  - **unknown**: no literature number.
  - **n/a**: the model has no such metric.

The old `ca3` profile (no longer the default) holds 33 entries copied from `../CA3_MORPH_COMPARE.md` and `../../CA3_NATURAL_RANGES.md`, with their own evidence tags. **All are `verified: false`**, because those notes say the numbers were seen through snippets or summarising fetches, not the papers. The ball-index range (0.5–2) is my own expectation for uniform neuropil, not literature.

## Demos (s66666 and s77777, 2026-11-24)
- `report/demo_netmorph/`: NetMorph input, both models, one report.
- `report/demo_nes/`: the converted NES model files, both models, with `--region disc:0,0,-300,120,30`.

Verification done:
1. **Cross-validation with earlier scripts:** the s66666 per-type means (lengths, reach) equal `../morph_e4.json` exactly; for example, pyramidal dendrite 27,162 µm and reach 702.8 µm, interneuron axon 45,711 µm. The axon centre/rim ratio is of the same order as `../morph_check.json` (about 1,150–1,400, with different bins).
2. **NES input against NetMorph input** (same region): all 57 metrics are identical for s66666 (0 differences). Per-cell axon and dendrite lengths agree to 0.00 µm, and the contact matrices are identical (13,108 contacts).
3. **Grid conservation:** the deposited length equals the segment length (`grids.json` → `length_check_um`).
4. **Report page:** `node --check` passes on the embedded script. Headless Firefox screenshots of the checks, heat-map, radial and model tabs render, with no external requests.
5. **Read-only:** model file timestamps are unchanged (2026-11-19).

What the demos show (CA3 profile; s66666 and s77777 give the same pattern; 10 pass, 15 flag, 3 unknown, 5 info):
- **Axon ball:**
  - Axon length density is about 40 km/mm³ in the central 10 µm and about 0.01 at the rim, giving a ball index of about 2,500–5,400. The heat map and radial plot show it directly.
  - Dendrites are nearly uniform (ball index about 1.3–1.6).
  - Max axon reach is 122–144 µm, against a derived 390–870 µm for basket cells.
- **Connectivity is far too dense** (connection probabilities 0.29–0.64 against 0.10–0.25 in the Ecker model and < 1% measured for CA3 PC→PC). Contacts per connected pair are within 1–10.
- **Lengths:**
  - Interneuron axon length (about 45.7k µm on both models) is inside the slice/SWC range.
  - Pyramidal dendrite length (s66666: mean 27.2k, median 21.7k µm; s77777: 27.9k, 19.8k) is 1.3–3.0× the Ishizuka values. It is heavy-tailed: the longest cell has 155k µm (s66666) and 221k µm (s77777).
- **Interneuron fraction** is 17% against 7–15%.

## Limits
- **NES input:**
  - Model files saved before 2026-12-16 (version 0) store every neurite cylinder twice, and the dendrite and axon compartment lists are identical copies that both mix axon and dendrite. The tester uses one copy and infers axon or dendrite per neurite tree from synapse roles, plus the one-axon-per-cell rule. It agreed exactly with Netmorph on s66666/s77777, but a tree with no synapses on a cell without an identified axon stays "unclassified".
  - Version 0 files store no cell type names: they are inferred from the receptor type, or supplied with `--cell-types`. Version 1 files store the Netmorph type, label and region of each cell, and the parent of each segment (`seg_parent`), from which the path measures are computed as for Netmorph output. Neurons built by hand have no stored parents, so a model of those gets no path measures.
  - The byte layout is in NES `Docs/SaveModel.md`. The struct sizes are those of the x86-64 NES build. `_check_layout` asserts them and will stop with a message if a future build changes them; a file with a newer format version than `io_nes.py` knows is refused.
- **Fibre diameters in Netmorph output are not read,** so for Netmorph input no volume fraction is available, only length density. (The network viewer shows the diameters.)
- **Volume:** without a declared region, cells per volume uses the convex hull of the somata, which underestimates the tissue volume.
- **Literature:** every number is unverified and many come from CA1 or from models. Several CA3 rows are whole-cell quantities that a local patch cannot match (status info). The Drosophila and V1 profiles are empty stubs.
- **Spherical range** is measured from the soma centre (Euclidean), not along the path.
- **Heat map:**
  - Grids are sized to all neurite, so wide arbors make large boxes. The default "region ±3R" view crops the display; the saved grids are full size.
  - Embedded grids are log-quantised to 8 bits (about 4% steps); the `.npy` files are exact.
  - Report size is about 5 MB per model at 20 µm voxels.
- **Scope:** checks against the literature are about static structure only. Activity is measured when recorded spikes are found, but has no targets yet. Onset delays are compared; other receptor kinetics are not checked, and the tester runs no simulation.
