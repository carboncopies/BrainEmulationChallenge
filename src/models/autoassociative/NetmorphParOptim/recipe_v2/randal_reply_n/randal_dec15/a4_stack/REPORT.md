# Stack a4: build, smoke growths against a3, and stored-item metadata (2026-12-29, w3:p4, task stack-a4-smoke)

**a4 is NOT the default.** a3 (`a3_stack/env.sh`, `rt_dir.py`) stays the default until John chooses compat or the new defaults.
Run a script on a4 by sourcing `a4_stack/env.sh` first.

## Shas (read-only fetch at 21:4x PST, 2026-12-29)

| | a4 | a3 |
|---|---|---|
| NES | eef6f1819 (1.12.0), Netmorph submodule 2bba628 | 8d24c16a3, Netmorph 4797b7b |
| API | 7f0133a44 | 8c0cd092c |
| PythonClient | 1989c65 (1.6.0) | 55dd018 |
| BEC (tester, recipes) | 0a70345c | dd5b9179 |

- **Worktrees:** `wt/nes-master-a4`, `wt/api-master-a4`, `wt/pyclient-main-a4`, `wt/bec-main-a4`, all new and detached. p8's a3/r1r builds are untouched.
- **Build:** `build_a4.sh` → `logs/build.log`, exit 0, 8 minutes (vcpkg cached). Cores 32–39, `-j 8`, nice 10.
- **Instance:** `inst_a4.sh` uses ports 8760–8764 and cores 32–39. a3 uses 8750–8754; R1R uses 8730–8734 and 8740–8744.
- **venv:** `venv` holds the BEC freeze plus PythonClient 1989c65 (`src/pyclient-1989c65`, a git archive).

## What changed upstream since a3

- **NES:**
  - Cylinder radius is now half the Netmorph fibre diameter. It used to be the full diameter.
  - The new Netmorph is included.
  - An `Owner` parameter was added to stored-item and load requests.
  - A model marked do_not_delete can't be saved over.
  - Simulation names now appear in item links.
  - The model file is still version 1, so `a3_stack/tools/model_file.py` reads a4 files unchanged.
- **Netmorph 2bba628** (new defaults; `netmorph_compat=2026.11;` restores the old rules as a group):
  - `synapse_distance=surface`: D_synmax is measured between fibre surfaces, after growth. It used to be measured between center lines, during growth.
  - `neurite_diameter_model=path_distance` is the default diameter model. Before, there was none and diameters were 0.
  - `avoid_fibres=true` (fibres turn aside for each other). It needs path_distance.
  - `P_synapse` (default 1), wrap-around attraction, and speed-ups.
- **PythonClient 1.6.0:** an optional `owner` argument on the metadata calls, `ModelLoad`/`LoadSimulation` and `BGNES_load`. Our scripts load their own models, so nothing needs to change.
- **API:** serves Neuroglancer at /Neuroglancer/. This doesn't affect us.

## Smoke growths (user johnjose, LIFC, Seed 0; recipe = `a3_stack/smoke/nesvbp-xor-res-sep-targets`, the a3 smoke recipe)

The variants:
- **(a) compat:** the recipe plus `netmorph_compat=2026.11;` (`smoke/recipe_compat`).
- **(b) new:** the recipe as is. It keeps `neurite_diameter_model=rall`, so only the surface rule changes. Netmorph's warnings file says: "Fibres do not avoid each other, because this model does not use fibrediameter=true with neurite_diameter_model=path_distance."
- **(c) newfull:** the recipe with the `rall` line removed, so path_distance, avoidance and the surface rule all apply. This run was added because (b) alone doesn't show the full new defaults.

Full table: `smoke/compare_a3_a4.txt`. Statistics: `tools/model_stats.py`, which writes `smoke/runs/stats_*.json`.

| | a3 | (a) compat | (b) new (rall) | (c) newfull |
|---|---|---|---|---|
| growth wall time, s | 231.3 | 61.6 | 59.0 | 97.7 |
| neurons | 35 | 35 | 35 | 35 |
| compartments (dendrite / axon) | 253,374 (174,460 / 78,879) | identical | identical | 332,019 (235,456 / 96,528) |
| neurite length, µm | 1,283,316 | identical | identical | 1,656,898 |
| cylinder radius median / p99 / max, µm | 0.807 / 6.78 / 10.0 | 0.404 / 3.39 / 5.0 | 0.404 / 3.39 / 5.0 | 0.293 / 0.57 / 1.77 |
| receptors (NT0 / NT1 / NT2) | 4,556 (1,399 / 2,139 / 1,018) | identical | 7,510 (2,389 / 3,278 / 1,843) | 7,442 (2,334 / 3,280 / 1,828) |
| delays | all 1.1 ms | all 1.1 ms | all 1.1 ms | all 1.1 ms |
| contacts (synapse boxes) | 3,538 | 3,538 | 5,667 (+60%) | 5,614 (+59%) |
| connected pairs | 380 | 380 | 444 | 425 |
| contacts per pair, mean / median / max | 9.31 / 5 / 160 | identical | 12.76 / 6 / 242 | 13.21 / 6 / 289 |
| pairs identical to a3 (contacts and receptors) | | **380 / 380** | 70 / 444 contacts, 59 / 444 receptors | 39 / 489, 27 / 489 |

Contacts by pathway (pairs / contacts):

| pathway | a3 = (a) | (b) | (c) |
|---|---|---|---|
| Int>PyrMid | 100 / 2,135 | 100 / 3,214 | 100 / 3,268 |
| PyrMid>PyrOut | 50 / 430 | 50 / 698 | 50 / 516 |
| PyrOut>PyrOut | 20 / 288 | 20 / 554 | 20 / 419 |
| PyrIn>Int | 66 / 257 | 72 / 363 | 72 / 286 |
| PyrIn>PyrMid | 47 / 189 | 52 / 267 | 64 / 540 |
| PyrIn>PyrIn | 47 / 129 | 59 / 271 | 52 / 251 |
| PyrMid>PyrMid | 46 / 106 | 68 / 236 | 58 / 322 |
| Int>Int | 4 / 4 | 22 / 63 | 9 / 12 |
| Int>PyrOut | 0 / 0 | 1 / 1 | 0 / 0 |

**Does (a) reproduce a3? Yes, exactly.** Every pair's contacts and receptors match a3 (380 of 380), and so do all counts and the delays. A second compat growth at 22:07 matched again.
- So for this recipe there is no nondeterminism in growth to allow for. p8's R1R noted growth nondeterminism for the 146-cell H recipes; it doesn't show here.
- The only difference in (a) is that cylinder radii are halved. That is the NES conversion fix, and it can't be turned off. Contacts come from Netmorph, so they don't change, but the realism tester's geometry measures (volume and density) will.
- Growth is about 3.7× faster (Netmorph speed-ups).

**(b) is the worst combination:** the rall diameters (up to 10 µm, thicker than real neurites) with the surface rule. It adds 60% more contacts, with no change in growth.

**(c) is what Randal moved his own recipes to.** Fibres change too (+29% length, avoidance, thin 0.29–1.8 µm neurites), and the count reaches +59% contacts, by a different route.

## Recommendation: compat for everything in flight; the new defaults only as a new, pre-registered arm

1. **R1/R2/O-2 and anything compared with earlier runs:**
   - Add `netmorph_compat=2026.11;` to the recipe when it runs on a4. (a) shows the network is then identical to a3.
   - The only changes are the halved cylinder radii (a correctness fix) and faster growth.
   - Note the radii in DEVIATIONS when a4 becomes the default.
2. **Don't use (b).**
   - Our recipes ask for `rall`, so dropping the compat line silently gives rall plus the surface rule: +60% contacts from unrealistically thick fibres.
   - Any a4 run without compat must also remove `rall`, as in (c).
3. **The new defaults (c):** a separate arm with new baselines. Randal's own autoassociative recipe made this switch, with D_synmax onto interneurons raised to 0.2 µm.
   - Every count our plan rests on was measured under the center-line rule, so all of them would have to be measured again: D_IP 0.40 (question b), the contacts per pair for A-09, and the B-05 nS.
   - The Int>PyrMid pathway alone gains 53% more contacts at the same D_synmax.
   - That is John's choice, and probably a question for Randal (see `RANDAL_AUTOASSOC_RECIPE.md`).

## Stored-item metadata (batch / sample / tags), as Randal asked on 2026-12-16

- **Helper:** `a4_stack/bgx_meta.py`. `BM.kw(batch, sample, network, recipe_text=|rules=, parameters=)` returns `{'metadata': {...}}` only when `BGX_STACK=a4` (set by `a4_stack/env.sh`). Otherwise it returns `{}`, so **a3 runs send exactly the same requests as before.** Checked: unset → `{}`, a3 → `{}`.
- **Scheme:**
  - `batch` = experiment id: `autoassoc-R0`, `autoassoc-R1`, `ampa-unitary`, `a4-smoke`.
  - `sample` = integer Netmorph seed (R1: 63121–63123; 0 where there is none).
  - `tags` = `['john', 'autoassoc', 'stack-a4', 'compat' | 'newdefaults']`. The last tag comes from the recipe text: compat if it contains `netmorph_compat=2026.11`. Items not grown by Netmorph (ampa_unitary) have no rules tag.
  - `parameters` = `{'network': <name>, 'stamp': ..., ...}`.
- **Wired into:**
  - `R0/r0.py`: growth and every ModelSave.
  - `R1/r1.py`: Netmorph_Start and the grown ModelSave.
  - `ampa_unitary/run_au.py`: ModelSave.
  - `a4_stack/smoke/grow.py`.
- **Not wired:**
  - `r1_verify.py` and `r2_sim.py` only load models, so they create no stored items.
  - R1's `_w1` model is an offline file copy that NES never registers.
  - R1R belongs to p8 and is left alone.
- **Live check on a4 (22:07):** `Storage_GetMetadata` on the Model and on the NetmorphOutput both return batch `a4-smoke`, sample 0, tags `[john, autoassoc, stack-a4, compat]`, parameters `{network, variant}`.

## Files

- `build_a4.sh`, `inst_a4.sh`, `env.sh`, `run_smoke.sh`, `nes_lib.py` (an a3 copy; its default client is 1989c65), `bgx_meta.py`, `venv_requirements.txt`
- `tools/model_stats.py` (new), plus `tools/model_file.py` and `tools/model_delays.py` (copied from a3)
- `smoke/grow.py`, `smoke/recipe_{compat,new,newfull}`, `smoke/compare_a3_a4.txt`, `smoke/runs/*.json`
- `logs/build.log`, `logs/smoke.log`, `logs/grow_*.log`
- `RANDAL_AUTOASSOC_RECIPE.md` (step 2)
- **Stored items (johnjose):** Models `a4smoke-{compat-20261229-220014, new-20261229-220119, newfull-20261229-220329, compat-20261229-220704}` and their NetmorphOutput folders. They are small and can be deleted.
