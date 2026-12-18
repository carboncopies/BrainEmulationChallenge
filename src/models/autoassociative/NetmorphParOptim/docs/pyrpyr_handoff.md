# Pyr-Pyr pathway: Netmorph parameter optimization hand-off

> Markdown copy of the Claude doc <https://claude.ai/artifact/XPaLzfnMnkfeDn8YYCepXK>, exported 2026-12-18. The doc is the master copy; its diagrams and charts are drawn there and appear here only as captions. Paths are relative to `src/`.

Dec 18, 2026 · @Randal Koene

## Outcome

To hold 4 memory patterns reliably, grow 48 pyramidal cells for 20 days, in a disc of radius 100–110 µm and thickness 40 µm, with minimum separation 10 µm and dm.weight 0.2. That network held 5 patterns in all 6 Phase 2 runs. Grown with Netmorph v2026.11.0-1-g4797b7b on NES 8d24c16a3, December 2026.

The requirement (2026-12-18): K = 4 patterns of at least 8 pyramidal cells, each recalled from at least half of its 4-cell cues. Patterns of 8 cells are disjoint; a pattern of up to 12 cells may share up to 4 of them with others.

| Question | Answer |
| --- | --- |
| Cheapest network that can hold 4 | 40 cells, 23 days: exactly 4 in all 6 runs, but only 86% chance per run by the model |
| Cheapest with 90% chance per run | 48 cells, 20 days |
| Is a Phase 1 (more samples) needed? | No: the model’s error is 1.3× the seed-to-seed scatter of Netmorph itself |
| Does the model’s advice hold when grown? | Yes: 23 of 24 Phase 2 runs reached 4; the rule expected 22.8 |
| Cost of the study | 700 Phase 0 networks, 36 seed replicates, 24 Phase 2 networks |

To choose for another requirement (other K, share of cues, overlap or chance), use the [requirement explorer](https://claude.ai/artifact/9mnc9PDMjUKTpA6nsHKNuh) (`src/components/paroptim/explorer`). The full results, with figures, are in [the results doc](https://claude.ai/artifact/567toBgkGHh2BN1ErhVYaD).

## The process at a glance

*Diagram: Grow and model the networks, check the noise, then confirm the cheapest sets (the optimization process · 8 steps, 1 decision)*

The model is good enough once its error is near the scatter between seeds. Here that held after Phase 0, so the process went straight from the noise check to recommending and confirming.

## Step by step

Every step is a script that reads one settings file; nothing lives in notebooks. Run the commands from the example’s folder, `src/models/autoassociative/NetmorphParOptim`, with:

```bash
C=../../../components/paroptim          # the shared scripts
PY=~/venvs/paroptim/bin/python          # analysis environment
S=pyrpyr_recall.settings.json           # this pathway's settings
```

Growing runs on the VM, where NES runs (the labeler checks that machine’s RAM). The labeler uses the repo’s venv and the saved login (`~/.config/braingenix/credentials.json`, NES at localhost:8000).

1. **Define the requirement and the label.** Decide what the network must do and turn it into a number computed from the grown connectome. Here that number is `recall_patterns` (next section). Write it into the labeler (`gen_autonm_labels.py`, from `pattern_capacity.py`) so every grown network is labeled with it.
2. **Sample the parameter space (Phase 0).** `$PY $C/sample.py $S` draws the Latin hypercube samples from the settings’ `sampling` block and writes `..._parspace.json`, the grid every later step predicts on. Here: 700 samples of 6 parameters (seed 2727), grid of 237,600 points.
3. **Grow and label.** On the VM, in a fresh folder: `gen_autonm_labels.py -excel <samples>.xlsx -modelfile ../nesvbp-autoassociative -ExpsDB ./ExpsDB.json -randomseed <seed> -deleteresident <label args>`. Output: `<samples>-labeled-<date>-RS<seed>.xlsx`; a failed sample has label −1. To label stored networks again with another definition, without growing them again: `../relabel_patterns.py <ExpsDB.json> <labeled.xlsx> <out.xlsx> -recall -max_size 12 -cue_fraction 0.5` (about 2.5 min for 700 networks on 24 workers). Add `-batch <name> -tags paroptim,<phase> -keep "<why it is kept>"`: from labeler 0.4.1 each output’s NES metadata then records the batch, sample, parameters, labels and the reason it is kept.
4. **Fit and check the model.** `$PY $C/analyze.py $S` fits the random forest (100 trees) and writes `checks.md`, figures and `summary.json` to `results_pyrpyr_recall/`. Checks: out-of-bag R² ≥ 0.8; 95% ± 2% of test samples inside the trees’ 95% interval; median relative error below 35%; learning curve levelled off (test error fell < 5% over the last doubling of samples); model error ≤ 1.5× the seed scatter. It also tests the feasibility rule against the failed samples.
5. **Measure the seed scatter.** `$PY $C/seed_replicates.py select <labeled.xlsx> <dir> --params <the 6 parameters> --labeler ../gen_autonm_labels.py --modelfile ../nesvbp-autoassociative` picks 12 samples; run `<dir>/run_replicates.sh` on the VM (3 seeds); then `$PY $C/seed_replicates.py analyze <labeled.xlsx> <dir> --params ... --target recall_patterns --band pyramidal --band-edges 16 48 88 129 --replicates-only --tag recall_patterns_reponly`. This is the noise no model can beat, and the noise allowance of steps 8–9 uses it.
6. **Decide on Phase 1.** If the model’s error is near the seed scatter (here 1.3×), more samples cannot help: skip to step 8. Otherwise `$PY $C/select_samples.py $S` draws new samples (Phase 1), feasible and not yet grown: `frontier` takes the grid points near the cheapest sets whose chance of reaching each K is still undecided, weighted by the model’s own doubt; `bins` (Marianna’s method) covers the label range evenly. It writes the sheet and `run_<name>.sh`, which grows and labels them (step 3). Add the labeled sheet to `labeled`, and repeat from step 4.
7. **Explain (optional).** `$PY $C/explain.py $S`: partial dependence and SHAP values, how each parameter drives the label. Here pyramidal cells dominate, then radius.
8. **Recommend.** `$PY $C/recommend.py $S` lists, for each threshold in `requirement.thresholds`, the cheapest feasible grid points (by `requirement.cost`) whose chance of reaching it in one grown network is at least `requirement.reliability` (0.9).
9. **Confirm (Phase 2).** `$PY $C/confirm.py select $S 4` picks the 8 cheapest qualifying sets and writes `phase2_nm2026.11.0/confirm_K4/run_confirm.sh`. Run it on the VM (3 seeds each, about 20 min here). Then `$PY $C/confirm.py analyze $S 4` reports the runs that reach K, and how many the chance rule expected.
10. **Explore other requirements.** `./relabel_definitions.sh` labels Phase 0 and the replicates under 8 definitions (pattern size × share of cues); `$PY $C/explorer/build.py $S definitions` fits a model per definition; `cd $C/explorer && python3 -m http.server 8765` serves the page. The built data is committed, so the page runs from any checkout, including a laptop; `build.py ... --standalone <file>.html` writes one file that opens from disk.

## The label: patterns that cues can recall

`recall_patterns` counts the memory patterns a grown network can hold. It is computed from the Netmorph connectome by `pattern_capacity.pattern_count` (version 0.2.0):

- A pair of pyramidal cells is usable when it has 8 or more AMPA synapses (summed g\_peak ≥ 6.86 nS).
- A pattern is a set of 8 to 12 pyramidal cells. A cue is any 4 of its cells.
- From a cue, activity spreads within the pattern: a cell fires when 4 or more of its usable inputs fire. The cue recalls the pattern when 8 of its cells fire.
- The pattern counts when at least 50% of its cues recall it.
- Every pattern keeps 8 cells that are in no other pattern; only cells beyond those may be shared.
- A greedy search finds patterns, smallest first; the best of 20 search seeds is the label.

The largest pattern size and the share of cues are arguments (`-PATTERNMAXSIZE`, `-CUEFRACTION`). With 8 and 100% the label is the strict `robust_patterns`; the two agree in all 692 Phase 0 networks. Phase 0 and the replicates were labeled under 8 definitions; one model per definition feeds the explorer:

| Largest pattern (cells) | Share of cues | Median patterns, Phase 0 | Model R² | Seed scatter (SD) | Model error ÷ scatter | Fewest pyramidal cells for K = 4 at 90% |
| --- | --- | --- | --- | --- | --- | --- |
| 8 | 25% | 5 | 0.93 | 0.69 | 1.05 | 40 |
| 8 | 50% | 5 | 0.93 | 0.58 | 1.24 | 40 |
| 8 | 75% | 4 | 0.92 | 0.58 | 1.21 | 48 |
| 8 | 100% | 4 | 0.91 | 0.62 | 1.17 | 48 |
| 12 | 25% | 6 | 0.96 | 0.58 | 1.12 | 40 |
| 12 | 50% (Phase 2) | 6 | 0.95 | 0.53 | 1.29 | 48 |
| 12 | 75% | 5 | 0.94 | 0.75 | 1.00 | 48 |
| 12 | 100% | 4 | 0.92 | 0.65 | 1.13 | 48 |

Every model’s error is within 1.3× its seed scatter, so no definition needs a Phase 1. The definitions differ little at K = 4: the 90% line falls between 40 and 48 cells for all of them. That is why disjoint 8-cell patterns at 50% reach 40 cells while patterns of up to 12 do not, although larger patterns never count fewer: the two models’ scatter estimates differ slightly.

## Decisions and why

Each choice below shapes the result; the last column says when to reopen it.

| Decision | Why | Reopen when |
| --- | --- | --- |
| Label in patterns, not usable pairs | The requirement is a number of patterns; `usable_conns2` only hints at it | A pathway’s function is not pattern recall |
| Count Pyr-Pyr pairs only (labeler 0.3.0) | Counting Pyr-Int pairs was a bug; they were a median 0.2% of the old count (rank correlation 0.9999), so old analyses stand | — |
| A pair is usable with 8 or more AMPA synapses (summed g\_peak ≥ 6.86 nS) | Then 4 active cue cells can fire the target cell | Synapse model or weights change |
| Every pattern keeps 8 cells of its own | Patterns of 8 are disjoint; larger ones may share their extra cells, which weights of 0 can silence per pattern. The looser pairwise rule allowed 38 patterns in 72 cells | Overlap is studied more fully |
| 16 interneurons in every network | The pathway is Pyr-Pyr; interneuron links hardly matter to it | Next pathway: the count may move where pyramidal cells are placed |
| Flat disc, thickness 20–60 µm | Chosen for clear 3D views, not as CA3’s real soma layer | Connectivity falls short: try a thicker layer |
| Feasibility rule: fewer than 178.5 cells (pyramidal + 16) per 10⁶ µm³ of the disc | Every Phase 0 sample above it failed to place cells; every one below grew | A Netmorph change in placement |
| No Phase 1 | Model error is 1.2–1.4× the seed scatter for all three labels. For recall\_patterns the learning curve still fell 10% over the last doubling of samples, but the most a Phase 1 could win is the step from 0.71 to the scatter, 0.53 patterns | Netmorph becomes deterministic, or a label’s scatter shrinks |
| Recommend by a 90% chance per grown network | The trees’ lower bound alone ignores simulation noise; it passed the one set that missed in Phase 2 | A use needs higher or lower reliability |
| Build offset 0 | Today’s build gives 0.5 patterns fewer than Phase 0 on the same samples, but Phase 2 runs sat only 0.2 below their predictions | Phase 2 runs on a new build fall short |
| Cheapest = fewest pyramidal cells, then fewest days | Smaller networks are cheaper to grow and to simulate downstream | The cost that matters changes (e.g. growth time) |
| Rank the whole grid instead of DiCE | The grid has 237,600 points: all can be scored in seconds, and the result does not depend on DiCE’s random search | The parameter space grows too large to grid |

## Where everything is

All code and data are in the BrainEmulationChallenge repo, branch `rkoene-20261218-pyrpyr-phase1-selection` (from `main`), worked in `~/src/BrainEmulationChallenge-autoassoc-rerun` on the VM. Paths below are relative to `src/`.

| What | Where |
| --- | --- |
| Shared optimization scripts, with a README of every settings key, Phase 1 and NES metadata | `components/paroptim/` |
| Requirement explorer (page, data builder, built data, README) | `components/paroptim/explorer/` |
| This pathway’s folder, README of its files | `models/autoassociative/NetmorphParOptim/` |
| This doc and the results doc, as Markdown | `docs/` in that folder |
| Settings: `recall_patterns` (Phase 2), `robust_patterns`, `usable_conns2` | `pyrpyr_recall.settings.json`, `pyrpyr_patterns.settings.json`, `pyrpyr_usable_conns2.settings.json` in that folder |
| Labeler 0.4.1, pattern search 0.2.0, relabeler | `models/autoassociative/gen_autonm_labels.py`, `pattern_capacity.py`, `relabel_patterns.py` |
| Phase 0 samples, labels, label variants | `Phase0_700_samples_nm2026.11.0*.xlsx` in the pathway folder |
| Seed replicates (12 samples × 3 seeds) | `seed_replicates_nm2026.11.0/` (`recall/` for `recall_patterns`) |
| Phase 2 runs and figure | `phase2_nm2026.11.0/confirm_K4/` |
| Phase 0 and replicates under 8 label definitions | `definitions/max<M>-cf<C>/` |
| Where each grown network’s files are | `models/autoassociative/ExpsDB_phase0_nm2026.11.0.json`; the `ExpsDB.json` of each seed folder; each output’s NES metadata |
| The grown networks themselves (needed to relabel) | `/var/lib/BrainGenix/NES/<user>/NetmorphOutput/` on the VM, 60 GB |
| Marianna’s notebooks and DiCE app (superseded) | `legacy/` and `app/` in the pathway folder |

The 760 grown networks of this study carry their story in NES storage. Each output’s metadata names its batch, sample, parameters and labels, including the labels under all 8 definitions (`results_by_definition`). It also has tags `phase0`, `seed-replicates` or `phase2`, a description of what the batch showed, this doc’s path, and a do-not-delete mark with its reason. List them with `Storage_List("NetmorphOutput", tag="phase2")`. New batches write this themselves; `components/paroptim/annotate_storage.py` added it to these older ones on 2026-12-18.

Environments: analysis in `~/venvs/paroptim` (scikit-learn 1.8.0, pandas 3.0.1, numpy 2.4.3, shap 0.51.0, dice-ml 0.12); growing and labeling in the repo’s `venv`. Builds: Phase 0 grew on NES f19b472cf with Netmorph v2026.11.0; the replicates and Phase 2 on NES 8d24c16a3 with Netmorph v2026.11.0-1-g4797b7b.

Background: Marianna’s process doc, [ML Optimization of Netmorph Parameters](https://docs.google.com/document/d/1PwlASyIFh-ld6Q0WCnykHpS_0Q_-IjWqB7zmC1DxJJ0/edit), and the [results doc of this rerun](https://claude.ai/artifact/567toBgkGHh2BN1ErhVYaD).

## Known issues and open questions

None of these blocks the K = 4 result. The first one decides how far predictions carry across Netmorph builds.

| Issue | Effect here | Next step |
| --- | --- | --- |
| Netmorph does not reproduce a run from the same seed (0 of 12 did) | Same-seed runs scatter like different seeds. Two builds of v2026.11.0 differ by about 9% in usable pairs and 0.5 patterns. Placement, radii and target connections match; growth differs. Lead: neurons are stored in a memory-address order that differs between runs, so growth may visit them in a different order | The planned determinism bug hunt; then repeat a few replicates. Until then, run Phase 2 on the build that will be used |
| 40-cell networks hold exactly 4 patterns | No margin: one weaker run would miss | Use 48 cells where K must hold, or require the chance the use needs |
| The pattern count comes from a greedy search (20 seeds, best kept) | It is a lower bound on the true capacity; search luck adds to the label’s scatter | Acceptable while the model error stays near the seed scatter |
| Interneurons fixed at 16 | May shift where pyramidal cells sit, and so their connectivity | Vary interneurons with the next pathway |
| Flat disc (20–60 µm) | Not CA3’s real layer thickness | Try a thicker layer if connectivity falls short |
| Overlap studied only as “each pattern keeps 8 own cells” | Patterns of 12 may share 4 cells, not more | Explore other overlap rules when a use calls for them |
| Explorer definitions fix pattern minimum 8, cue 4, synapse threshold 8 | Other values need a relabel (no new growth) | Add values to `relabel_definitions.sh` |
| Grown networks take 60 GB on the VM | Relabeling with a new definition needs them | Keep them until the label definitions are settled; watch disk space |
| Branch not yet merged to `main` | The scripts are only on the branch | Merge after review; then merge `main` into `Drosophilla_example` |

## Adapting the process to the next pathway

The scripts do not change between pathways; the label and the settings file do. For a new pathway of this model, or another model:

1. **State the requirement as a number computed from the grown connectome.** Name the cells and synapses that count (for an interneuron pathway: which cell types, GABA or AMPA, what makes a connection usable). Add it to the example’s labeler. Also write a relabeler that computes it from stored Netmorph output, so the definition can change without growing again (`relabel_patterns.py` is the model).
2. **Copy `pyrpyr_recall.settings.json` and edit it.** Change `name`, `description`, `parameters` (add `interneuron` if it matters now), `target`, `sampling` bounds, `requirement` (thresholds, cost, K), `labeler_args`, and the folders. Every key is described in `components/paroptim/README.md`.
3. **Grow Phase 0** (steps 2–3). 700 samples were enough here for 6 parameters; more parameters may need more.
4. **Write the feasibility rule from the failures.** Look at which samples failed to grow and find the expression that separates them; `analyze.py` reports how well it does.
5. **Measure the seed scatter before deciding on Phase 1.** 12 samples × 3 seeds, banded by the parameter that sets network size. Then run Phase 1 only if the model error is clearly above the scatter (more than about 1.5×).
6. **Recommend and confirm.** Grow the 8 cheapest qualifying sets with 3 seeds each. Compare the runs that reach K with the number the chance rule expected; if fewer reach it, the scatter or a build offset is larger than assumed.
7. **Build the explorer.** `build.py` works for any settings file, and the page takes its words and definition controls from the settings’ `explorer` block (keys in the explorer README). Several settings files fill one catalog, so one page serves every pathway. Tested on Pyr-Pyr `usable_conns2` and the mushroom body’s PN→KC pathway.

The Drosophila mushroom body example already uses the same component (`parspace.py`, `seed_replicates.py`) on the branch `Drosophilla_example`. It is the first test of the process on another model.
