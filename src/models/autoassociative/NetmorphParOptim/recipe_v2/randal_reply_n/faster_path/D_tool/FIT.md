# How the NetMorph architecture tool fits our growth-sampling pipeline

**Branch read:** `rkoene-20261104-schema-tree` of NetmorphCMake, head `5ba1ebf` ("Don't let NES settings saved under old defaults hide the VM default"). It is a read-only shallow clone at `.../scratchpad/swastik/repo2`. `T/` below means `repo2/Tools/netmorph_arch/`. Line numbers refer to that commit. I did not modify the clone. `git status` stays clean, and I ran everything with `PYTHONDONTWRITEBYTECODE=1`.

An earlier pass read the older branch `feature/netmorph-browser-config-tool`. The section "Old vs new branch" at the end lists what changed between them.

## 1. What the tool does

**Input.** You write a JSON architecture. It has these parts:
- `regions`: each region gives a cell-type count (`pyramidal`, `interneuron`, `principal`, `multipolar`, `bipolar`), its geometry (`shape` disc/box/sphere, `radius`, `thickness`, …, `minneuronseparation`) and its position (`pos`, or `layer` with `layout`).
- `paths`, written as `"A->B"` or as objects `{from, to, weight, via, moderation_base}`, plus optional `groups` and `inputs`.
- `sim` (days, dt, randomseed, …) and `chemotaxis` (dm_weight, detailed_chemical_factors, soma_attraction_weight, neuron_specific_attraction_switch, single_attractor_per_growthcone, attraction_moderation_base).
- `environment` (use_soma_detailing, spherical boundary), `base` (the parameter file to include), and `extra_config` (verbatim lines).
- New on this branch: a `growth` block (T/growth_models.py:18-38). It sets direction, branching and TSBM model parameters, and L0, per natural set, optionally per region.

**Model.** The JSON is loaded and normalised in T/arch_model.py:320 (`from_dict`). The important step is the **split**: a region with more than one cell type becomes one NetMorph region per type, named `<region>_pyr`, `<region>_int` (T/arch_model.py:462-519, `split = len(counts) > 1` at :494). The reason is that NetMorph applies `attractors` and `attractedto` to a whole region. So a pathway that is specific to one cell type needs that type in a region of its own.

**Output.** T/arch_emit.py:109 (`emit`) writes NetMorph directives in this order:
1. A base file, as `include=` or inlined with `--inline-base`.
2. Sim context.
3. `shape=regions`, `neurons=0`, `regions=...`, and one block per region.
4. The environment.
5. One global axon direction chain `all_axons.direction_model=segment_history_tension; all_axons.dm_label=axondm; all_axons.axondm.dm_weight=…; …cell_attraction`, then `detailed_chemical_factors` and `soma_attraction_weight`.
6. `<R>.attractors=NGF_<R>` and `<R>.attractedto=…`.
7. Per-pathway override chains, on the source region's own cell-type sets (T/arch_emit.py:394).
8. The `growth` lines (written last of the generated lines).
9. `extra_config`.

The rest of the growth model comes from the base file. The default base is T/base/nesvbp-base, lifted from nesvbp-xor-res-sep-targets. The CLI is T/arch2netmorph.py:186. Its options are `--validate-only`, `--inline-base`, `--base`, `--strict` and `--stdout`.

**Validator** (T/arch_validate.py:134).
- These are errors:
  - region names that are not plain identifiers, or that collide with reserved prefixes (cell types, natural sets, `pia`, `APD`, `pyr1`, `dm`, …; :48-104, :165);
  - an `attractedto` factor that nothing emits (:186).
- These are warnings:
  - a path that targets its own region;
  - a region in no pathway;
  - `via=dendrite` while `detailed_chemical_factors=false` (:224);
  - a soma-density estimate. It assumes a soma radius of 6 µm and packing fractions of 0.35 in 2D and 0.25 in 3D, and suggests a radius that would fit (:249-328);
  - co-located regions that compete for one volume (:331);
  - regions outside the tissue boundary (:146).

  The density check is an estimate, not a run.
- Model errors (`ArchError`, raised from arch_model and growth_models) cover bad shapes, long cell-type names, unknown growth families or parameters, and conflicting per-pathway weights from one source (T/arch_model.py:713).

**Schema resolver (new)**, T/netmorph_schema.py. It reproduces NetMorph's rules for which natural set each neurite reads, and what it inherits (docstring :18-50). It covers the direction (with dm_label chains), branching, TSBM and L0 families only (FAMILIES :114). Each directive gets a status: `used`, `unread` (no neuron reads it) or `other` (not modelled, for example elongation, D_synmax and geometry). The NetMorph sources this depends on are byte-identical in our NES build. I checked global.cc, prepost_structure.cc, branching_models.cc, fibre_structure.cc and axon_direction_model.cc against `nes-linefix/ThirdParty/NetmorphCMake`.

**Template import**, T/template_import.py:77. It turns an existing NetMorph config into the JSON. It moves direction, branching, TSBM and L0 lines into `growth` and keeps everything else in `extra_config`. It handles `substitute=` and the region split.

**sample_growth.py is not a parameter sampler.** It grows one configuration with only a few neurons per population. `sample_config` rewrites `<region>.<type>=min(per_population, count)` with at most 5, optionally changes `days`, and forces text output only (T/sample_growth.py:52-121). It runs a local NetMorph binary (`grow`, :206) or NetMorph inside an NES server (`grow_nes`, :304; the default host is the shared VM `pve.braingenix.org`, :251). It returns line segments per neuron, plus total length, terminals, branch points and roots per neurite type (`parse_output`, :136). It returns no synapses and no connectivity. It draws no parameter values and has no design, no ranges and no batch output. So it covers nothing of steps 3-4. My prototype is new code and does not use it.

**Web editor** (T/web/server.py, T/web/index.html, app.js, help.js). Run it with `python3 Tools/netmorph_arch/web/server.py`; the default address is 127.0.0.1:8765.
- It has these sections: Regions, Pathways, Growth settings, Environment, Growth models (the schema tree), Additional directives, Network layout (an SVG diagram), Sample growth, Validation, and Configuration preview.
- It can load the examples or the default template, import or download the JSON, and download the config.
- Its API routes are `/api/examples`, `/api/preview` (validate, emit and resolve the schema), `/api/sample` (sample growth), `/api/nes/check`, `/api/netmorph` and `/manual.pdf`.

I started it from the clone root on port 18765 (checked free), pinned to core 52, with no NetMorph binary set. I ran:
- `GET /`, which returned "Netmorph Architecture Studio" with the sections above;
- `GET /api/examples`, which returned `["mixed-layer","mushroom-body","xor-res-sep-targets"]`;
- `GET /api/netmorph`, which returned `available: false, "No Netmorph binary found"`;
- `POST /api/preview` with ca3_arch.json, which returned `ok: true`, 3 warnings, a 482-line config, `summary {regions: 2, pathways: 4, neurons: 116}` and a schema tree.

I did not call `/api/sample`. Afterwards I stopped the server by its own PID (4103813, checked by cwd and port first). The process and its wrapper are gone and the port is free. The log is in test_out/web/server.log.

## 2. Where it fits Randal's pipeline

- **Steps 1-2 (architecture, pathways): yes, directly.** One JSON holds the populations, the geometry and the four pathways Pyr-Pyr, Pyr-Int, Int-Int and Int-Pyr as explicit paths. The validator catches broken pathways before any run. The schema tree shows which growth parameters actually reach which population, and we did not have that before.
- **Steps 3-4 (sampling): only through a wrapper.** The tool emits one config per JSON. `sample_arch.py` (this folder) adds the loop: architecture JSON → N sampled JSONs → his validator and emitter → configs, or gen_autonm sheets → a nesfarm job file → runs → realism-tester scores.
  - Per pathway, it varies whatever the JSON or a raw directive can express. Examples: `path.<i>.weight` for a pathway-specific axon chain, `growth:<set>:<family>:<param>` for per-cell-type branching, and `D_synmax.<pre>.<post>` for synapse distance.
- **Steps 5-8:** these are not touched by the tool. DiCE's chosen settings can be written back as JSON (step 6 via `--mode configs`).

## 3. Parameters: his JSON vs what our pipeline varies

| our parameter | where we set it | in his JSON? | notes |
|---|---|---|---|
| days | sheet column | yes, `sim.days` | |
| pyramidal | sheet → `In.pyramidal` | yes, region count | |
| interneuron | sheet → `In.interneuron` | yes, region count | split into its own region (`In_int`) when the pathways are typed |
| minneuronseparation | sheet → `In.minneuronseparation` | yes, per region | sheet value is int() |
| shape.radius / shape.thickness | sheet → `In.shape.*` | yes, per region (`radius`, `thickness`) | sheet values are int() |
| dm.weight | sheet → `all_axons.axondm.dm_weight` (%.1f) | yes, `chemotaxis.dm_weight`; per-pathway `paths[].weight` | same label `axondm`, so it is compatible. The sampler restores full precision with an nm column |
| randomseed | `randomseed` column | yes, `sim.randomseed` | |
| detailed_chemical_factors | nm column | yes, `chemotaxis` | global only (NetMorph has no per-region form) |
| soma_attraction_weight | nm column | yes, `chemotaxis` | global only |
| neuron_specific_attraction_switch, single_attractor_per_growthcone, attraction_moderation_base | not yet varied | yes, `chemotaxis`, and moderation_base also per path | his defaults are **true/true**, NetMorph's are false/false; ca3_arch.json sets false to match E4 |
| D_synmax.<pre>.<post> (synapse formation distance) | model_E4 lines; hard limits in bio_ranges | **no** field; only `extra_config` or the base | the sampler treats it as a raw directive and checks the hard limits |
| axon/dendrite branching (B_inf, tau, E, S, min_node_interval, models) | model_E4 | yes, `growth` block (new) | schema resolver says whether a neuron reads it |
| L0 | model_E4 `all_axons.L0` | yes, `growth.<set>.L0` | |
| direction model (veeranglemin/max, history_power) | model_E4 | yes, `growth.<set>.direction` | |
| elongation (growth_F, growth_nu0, arbor_elongation_model, eri.PDF.*, tsem.*) | model_E4 | **no**; base or `extra_config` only | growth_F and growth_nu0 are fixed by the team (bio_ranges) |
| apical (APD.*, pyr1.tuft.*, pyr1.oblique.*), min/max_basal, basal angles | model_E4 | **no** field; base only (the `growth` block can address `all_apical_pyramidal_dendrites` branching) | |
| use_soma_detailing, tissue boundary | model_E4 | yes, `environment` | |

## 4. Gaps and risks

1. **gen_autonm hard-codes region `In`.** It does this in its sheet directives (gen_autonm_labels_mt.py:700-742) and in labeller method 1 (`Regions['In']`, :196, which is not caught). His split renames a mixed region `In` to `In_pyr` and `In_int`. Then the sheet values silently do nothing, and labeller method 1 raises KeyError.
   - **Workaround (used in ca3_arch.json):** put the pyramidal cells in a region named exactly `In`, and the interneurons in `In_int` at the same centre.
   - The sampler then neutralises the injected `In.interneuron` with `nm.In.interneuron=0`, and mirrors the geometry to `In_int` through nm columns.
   - Side effect: method 1 now counts In→In connections between pyramidal cells only. In E4 the region also held the interneurons. The extended labels use cell types and are not affected.
2. **E4's `In.all_axons.*` branching block is dead.** The schema says no neuron reads it: pyramidal axons read `In.all_pyramidal_axons`, whose superior is the global `all_pyramidal_axons`, not `In.all_axons`. Interneuron axons read `all_interneuron_axons`. So varying `In.all_axons.*` changes nothing, and `all_axons.L0=15,25` does not reach pyramidal or interneuron axons either (they keep 9-11 µm). The sampler prints `DEAD` for such parameters. This holds for our NES build too, because the relevant sources are identical.
3. **His default base breaks our hard limits.** T/base/nesvbp-base sets `D_synmax.*=2.0`, against the limits of 1.5 (pyr-pyr) and 0.15 (the others). It also sets `all_dendrites.B_inf=5.0`, where E4 has 2.52. For CA3 I derived the base from model_E4 instead (`ca3_base_E4`, made by make_e4_base.py).
4. **include= vs NES.** gen_autonm sends file text to NES, so NetMorph resolves `include=` on the NES server's working directory. Always use `--inline-base`; sample_arch does this.
5. **It emits `pia.spherical_centerX/Y/Z`.** model_E4 writes `pia.spherical_center=0,0,-50000`, which NetMorph parses as a neuron index (atoi gives neuron 0). So the boundary centre differs from E4, and his version is the intended one. Both forms are parsed by our NES build (environment_physics.cc:61-73).
6. **Does our NES build accept the emitted config? Yes, by reading only.** Every directive family it writes is parsed by `nes-linefix/ThirdParty/NetmorphCMake`. The Source differences between his branch and our build are in spines, synapse structure and network-access code that the tool does not emit. The parsers for regions, attractors, chemotaxis, boundary, D_synmax and the direction chain are the same. I did not run NetMorph.
7. **Co-located split regions.** Placement checks each new soma against every already-placed neuron in the network list (network.cc:1207). So `In` and `In_int` should keep their separation. Neuron ordering and random streams differ from the single-region E4, so the same seed will not reproduce E4's growths exactly. The global `neurons=0` is also new, while E4 relied on the default.
8. **Typed attraction differs a little from E4.** E4 used one factor, `NGF_A`, that everyone emits and everyone seeks. CA3 uses `NGF_In` and `NGF_In_int`, both sought by both regions. With `single_attractor_per_growthcone=false` this should be close, but it is not identical.
9. **No sampling, ranges or limits in his tool.** No D_synmax field, no elongation fields, and no hard limits. The web editor edits one configuration at a time.
10. **Sheet format quirks.**
    - gen_autonm only reads .xlsx. The stdlib CSV fallback of sample_arch is for inspection only.
    - pandas reads the nm text cells back as floats, so values keep about 15 significant digits.
    - gen_autonm int()s four columns and sends dm.weight with %.1f; the nm overrides restore the exact values.
11. **sample_growth's NES path** defaults to the shared VM `pve.braingenix.org:8000`. Do not use the web "Sample growth" panel against NES by accident.

## 5. Prototype: sample_arch.py

`sample_arch.py ARCH.json SPEC.json --out DIR [--mode configs|sheets|both] [--base B] [--limits reject|clip|off]`. It uses the Python standard library only, plus openpyxl if present (else CSV). It imports his `arch_model`, `arch_validate`, `arch_emit`, `growth_models` and `netmorph_schema` read-only. The full spec format is in the file's docstring.
- It supports `random` or `lhs` designs, with `uniform`, `loguniform`, `choice` and `fixed` parameters.
- Parameter names can be the 7 sheet names, `randomseed`, `sim.*`, `chemotaxis.*`, `region.<R>.<field>`, `path.<i>.<field>`, `growth:<set>:<family>:<param>`, or any raw directive.
- Each sample goes through his model, validator and emitter. A validator error rejects the sample, and his warnings are kept in samples.json.
- **Hard limits** come from `cos/netmorph_work/bec/.../NetmorphParOptim/bio_ranges.json`. They apply to the 7 sheet values (dm.weight checked after %.1f rounding) and to every `D_synmax.*` in the final config, including values from the base. With `reject` the sample is dropped, with `clip` it is clamped (a base value gets an override line appended), and `off` only reports.
- **Schema check.** Every directive that varies across samples is resolved with `netmorph_schema`, and its status (`used`, `DEAD`, `other`) is logged.
- **Sheets mode.** It writes `modelfile.netmorph` (the nominal config), `sheet_NNN.xlsx` and `jobs_nesfarm.json`.
  - The sheets have the 7 columns plus `arm`, `randomseed` and `nm.<directive>`.
  - The `nm` columns hold only the directives that differ from what gen_autonm would send.
  - The job file has one job per sheet, with 3 slots, `-batchlimit 3`, `stdin "n\n"`, and absolute paths to `gen_autonm_labels_mt.py`, which is needed for the nm and randomseed columns.
  - A built-in **self-check** emulates `get_sample_modelcontent()` and confirms that the effective text equals the sampled config. The emulated text is saved under sheets/effective/.

## 6. Tests run (no NES, no NetMorph, at most 4 cores)

| command | result |
|---|---|
| `python3 T/tests/test_arch.py` | 87 tests OK |
| `python3 T/tests/test_schema.py` | 8 tests OK, 3 skipped (need a NetMorph binary) |
| `python3 T/tests/test_sample.py` | 3 tests, all skipped (need a NetMorph binary) |
| `arch2netmorph.py examples/mushroom-body.json --validate-only` | rc 0: 4 regions, 4 pathways, 2085 neurons, 1 warning (APL and KC co-located). test_out/his_cli/mushroom_validate.txt |
| `arch2netmorph.py examples/mushroom-body.json --inline-base -o …` | rc 0, test_out/his_cli/mushroom-body.netmorph |
| `template_import.py morph_tests/model_E4` | rc 0; regions, paths, environment and a `growth` block with 7 set keys, plus 213 extra_config lines. test_out/his_cli/model_E4_imported.json |
| `sample_arch.py mushroom-body.json specs/mushroom_spec.json --limits off` | 8/8 ok, 8 configs, 3 sheets, nesfarm job file, self-check OK. It warns: no region `In`, so gen_autonm cannot label these. Schema: `all_pyramidal_axons.B_inf` is DEAD (that set chooses no branching model, so its parameters are ignored); `all_axons.B_inf` and `dm_weight` are used. Hard-limit warnings: pyramidal=2084 and interneuron=1 (the CA3 limits do not fit this architecture) and base D_synmax=2.0. test_out/mushroom_limits_off/ |
| same with `--limits reject --mode configs` | 0/8 ok; all rejected on pyramidal and interneuron. This is expected. test_out/mushroom_limits_reject/ |
| `arch2netmorph.py ca3_arch.json --validate-only` | rc 0: 2 regions, 4 pathways, 116 neurons, 3 warnings (two self-pathways, co-located regions). There are no density warnings. test_out/ca3/ca3_validate.txt |
| `sample_arch.py ca3_arch.json specs/ca3_spec.json` (reject) | 5/8 ok. 3 were rejected because `D_synmax.pyramidal.interneuron` > 0.15; the spec range [0.01, 0.2] is deliberately too wide. 2 sheets, 10 nm columns, self-check OK. Schema: `In.all_axons.B_inf` is DEAD; `all_interneuron_axons.B_inf` and `dm_weight` are used. test_out/ca3_samples/ |
| same with `--limits clip` | 8/8 ok, 3 clipped to 0.15, 3 sheets. test_out/ca3_samples_clip/ |

Commands were run from D_tool with `PYTHONPATH=/home/johnjose/cos/netmorph_work/extra` (for openpyxl) using `/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python`, under `taskset -c 0-3`. The logs are `test_out/*.log`.

## 7. CA3 as his JSON: ca3_arch.json vs model_E4

ca3_arch.json has these settings:
- `In`: 96 pyramidal cells; `In_int`: 20 interneurons. Both are discs with radius 120 µm, thickness 30 µm and minneuronseparation 10, centred at (0, 0, -300).
- Paths `In->In`, `In->In_int`, `In_int->In_int` and `In_int->In`.
- dm_weight 0.9, detailed_chemical_factors=true, soma_attraction_weight 0.0, and both switches false.
- days 25, dt 100, seed 20240628, soma detailing on.
- Base `ca3_base_E4`. It is model_E4 with the 35 directives that are generated or restated commented out; the commenting-out is done by make_e4_base.py.
- E4's `In.all_axons` branching block is restated in `growth` for both regions.

The diff is `compare_configs.py`. It compares the effective E4 (model_E4 plus gen_autonm's appended block for the E4 sheet row) with the emitted test_out/ca3/ca3-E4.netmorph. The output is in test_out/ca3/ca3_vs_E4_diff.txt.
- **Same:** 190 of 195 E4 directives have the same name and value. That covers all growth, synapse (D_synmax), output, sim and chemotaxis values, and the In geometry.
- **Different value (3):** `regions` (`In` vs `In In_int`), `In.attractors` and `In.attractedto` (one factor `NGF_A` vs typed `NGF_In` / `NGF_In_int`).
- **Only in E4 (2):** `In.interneuron=20` (the interneurons now live in `In_int`) and `pia.spherical_center=0,0,-50000` (the neuron-index form).
- **Only in CA3 (25):** the `In_int` region block and attractors, `neurons=0`, explicit centres X and Y, the `pia.spherical_centerX/Y/Z` form, the explicit `neuron_specific_attraction_switch=false` and `single_attractor_per_growthcone=false` (equal to NetMorph's defaults), and the `In_int.all_axons.*` branching lines. The schema marks those branching lines unread, as it does E4's `In.all_axons.*`.

## Which parameters matter (from Job C)

From `../C_samples/RESULTS_C.md`: 95 fixed-build growths. Effects are in E4 seed SDs (10 seeds).

| parameter | sampler status | what it moves (≥ 2 seed SD) | verdict for the sampler |
|---|---|---|---|
| tissue volume / cell count (shape.radius, shape.thickness, counts) | his region geometry and counts | **all four connection probabilities** (−2 to −4 SD, 116→348 cells); volume, not cell count, decides | sample at 2–3 levels only (growth time ~N^2.1) |
| all-axon attraction weight (`all_axons.axondm.dm_weight`) | raw directive / sheet `dm.weight` | **synapses per pair, all pathways** (−4 to −5 SD), **reach** (+28 SD), **ball** (−16 SD); Pyr→Pyr p only at small size | always sample |
| interneuron-only attraction weight | raw directive | **Int→Pyr synapses per pair only** (−3.7 SD at 0.3) | sample for the Int→Pyr model |
| D_synmax per pathway (`D_synmax.<pre>.<post>`) | **not expressible in his JSON**; raw directive in our sampler | **its own pathway only**: Pyr→Pyr p +3.6 SD and spp +4.7 SD at 0.035; ≤ 0.1 SD elsewhere; arbors unchanged | sample all four at once in one design (each acts on one pathway) |
| attraction mode (somata vs dendrite nodes) | his attractor settings | spp and ball (−2.6 to −7.5 SD); not p | fix to dendrite nodes unless soma wrapping is wanted |
| group steering (pyramidal or interneuron) | raw directive | ball; little else | not a pathway knob |
| days, minneuronseparation, interneuron D_synmax, growth/branching (van Pelt B_inf, tau, E), elongation (growth_F, nu0, eri, tsem) | partly in his schema; elongation not expressible | **unknown: never varied on the fixed build** | screen first: branching/length with `sample_growth.py` (few neurons, no synapses), the rest with 2 levels × 3 seeds at 116 cells |
| `In.all_axons.*` branching block, `all_axons.L0` in E4 | in E4 | **nothing**: his schema resolver says no neuron reads them (agent's reading, not run) | drop from the sampler |

So each pathway model needs about 3–4 inputs: volume, dm, and its own D_synmax (plus interneuron W for Int→Pyr). One shared space-filling design of 30–40 growths labels all four pathways at once. The realism tester (8–20 s per growth) and the capacity proxy score each growth. A sequential search of 5–15 growths then follows on the fitted models. `sample_arch.py` with `"design": "lhs"` in the spec emits that design, but its CA3 spec samples D_synmax through raw directives because his JSON cannot hold it.

## Old vs new branch (feature/netmorph-browser-config-tool → rkoene-20261104-schema-tree)

- **New files:** `growth_models.py` (the `growth` block), `netmorph_schema.py` (the inheritance resolver), `sample_growth.py` (small preview growth), `web/help.js`, and the tests `tests/test_schema.py` and `tests/test_sample.py`.
- **arch_model.py:** parses `growth`, and adds `AXON_SET` and `DENDRITE_SET` (the set each cell type reads).
- **arch_emit.py:** emits `growth` lines. Per-pathway override chains are now written on the source's cell-type set (e.g. `R.all_pyramidal_axons`) instead of `R.all_axons`. The old form only reached principal neurons, so per-pathway weights were ineffective for pyramidal and interneuron cells on the old branch.
- **template_import.py:** moves direction, branching, TSBM and L0 statements into `growth`, honours `substitute=`, and no longer adds `via: axon` to imported paths.
- **Unchanged:** `arch_validate.py`, `arch2netmorph.py`, `base/nesvbp-base`.
- **Web:** adds the Growth models (schema tree) section and the Sample growth panel (local binary or NES), and the routes `/api/sample`, `/api/nes/check`, `/api/netmorph` and `/manual.pdf`.
- **Tests:** went from 83 to 87 in test_arch, plus 8 schema tests and 3 sample tests (6 skipped without a binary). All pass.

## Files (D_tool/)

- `FIT.md`
- `sample_arch.py`
- `make_e4_base.py`
- `compare_configs.py`
- `ca3_arch.json`
- `ca3_base_E4`
- `specs/{mushroom_spec,ca3_spec}.json`
- `test_out/`: his_cli/, ca3/, web/, mushroom_limits_off/, mushroom_limits_reject/, ca3_samples/, ca3_samples_clip/, *.log
