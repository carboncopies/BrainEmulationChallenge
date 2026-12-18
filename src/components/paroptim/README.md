# Netmorph parameter optimization (paroptim)

Scripts that search for Netmorph growth parameters which give a pathway the
connectivity it needs. They turn Marianna Gabrielyan's notebooks (see
`src/models/autoassociative/NetmorphParOptim/legacy/`) into scripts that any
example or pathway can run. Nothing in them is specific to one example. Each
example keeps a settings file next to its data, and every script takes that
file as its only argument.

## The process

| Step | Script | What it does |
| --- | --- | --- |
| 0 | `sample.py` | Latin hypercube samples of the parameter space, and the `_parspace.json` that defines its grid |
| label | the example's `gen_autonm_labels.py` | grows and simulates each sample on NES; writes the labeled sheet |
| 1 | `analyze.py` | fits a random forest, runs the good-enough checks, compares grid predictions with the data |
| noise | `seed_replicates.py` | reruns about 12 samples with new seeds: the scatter no model can beat |
| 2 | `select_samples.py` | if the checks fail (Phase 1): draws new samples, across bins of the predicted label or near the requirement frontier, and writes the batch script that grows them |
| 3 | `explain.py` | SHAP values and partial dependence: how each parameter drives the label |
| 4 | `recommend.py` | the cheapest parameter sets that reach each required label value, with margin |
| 5 | `confirm.py` | Phase 2: grows the cheapest sets for a required value K with several seeds, and reports how many runs reach K |
| – | `explorer/` | a page to choose a requirement and see the cheapest parameter sets, for any pathway or model; runs on a laptop; see explorer/README.md |
| – | `annotate_storage.py` | writes what a finished batch was for and what it found into the NES metadata of its outputs (new batches do this themselves) |

Repeat label → 1 → 2 until the checks in `analyze.py` pass (or until the model's
error is near the seed-replicate scatter: then more samples will not help). Then
run 3 and 4, and confirm with 5 on the build that will be used.

## Running

```
cd src/models/autoassociative/NetmorphParOptim
python ../../../components/paroptim/analyze.py pyrpyr_patterns.settings.json
```

The scripts need numpy, pandas, scikit-learn, scipy, matplotlib and openpyxl.
`explain.py` needs `shap` for its SHAP figures, and `recommend.py --dice` needs
`dice-ml`. Outputs go to `<outdir>/<script>/` (the `outdir` setting). Sample
sheets are never overwritten.

## The settings file

JSON. Paths are relative to the settings file. Name it `*.settings.json`.

| Key | Used by | Meaning |
| --- | --- | --- |
| `name`, `description` | all | what this run is about: example, pathway, label |
| `parameters` | all | the model's input columns, named as the labeler expects them |
| `target` | all | the label column |
| `derived` | all | optional labels computed from the labeler's columns, `{"name": "pandas expression"}`, e.g. `{"frac_drivable": "drivable_PNKC / n_KC"}`; name one as `target`. A row whose input columns mark a failed sample gets −1 |
| `labeled` | all | list of labeled sheets; they are concatenated |
| `parspace` | all | the `_parspace.json` from `sample.py`: the grid's levels |
| `failed_below` | all | label values below this mark failed samples (default 0; the labeler writes -1) |
| `filter` | all | optional `{"min": ..., "max": ...}` on the label; leave it out to use all samples |
| `feasibility` | analyze, select, recommend | `{"expression": ..., "why": ...}`: a pandas expression of the parameters that is true where samples can be grown. Grid points where it is false are never drawn or recommended |
| `model` | all | random forest: `n_estimators`, `random_state`, `test_size`, `split_seed` (defaults 100, 42, 0.2, 27, as in the notebooks) |
| `checks` | analyze | thresholds of the good-enough checks; defaults in `analyze.py` |
| `replicates`, `replicates_tag` | analyze | the directory of `seed_replicates.py` and the `--tag` its analysis used (`{target}` = the label), for the noise check |
| `sampling` | sample | bounds, increments, number of samples, seed, output sheet |
| `selection` | select_samples | `strategy` (`bins` or `frontier`); for bins: `bins` (lower edges of the predicted label), `per_bin`; for frontier: `thresholds`, `per_threshold`, `p_range`, `window`; both: `seed`, `exclude` (sheets already simulated), `output`, `randomseed` (Netmorph seed of the batch). See the script's help |
| `requirement` | analyze, recommend, confirm | `thresholds` (label values to reach), `cost` (column or columns to minimise), `top`, `reliability` (probability that one grown run reaches the value; default 0.9), `build_offset` (added to predictions; default 0) |
| `replicates_band` | recommend, confirm, explorer | the column whose bands the seed-replicate scatter was measured by (default `pyramidal`) |
| `replicates_band_edges` | explorer | band edges of that column, for the scatter per band (e.g. `[16, 48, 88, 129]`) |
| `explorer` | explorer | the page's words and controls; see explorer/README.md |
| `labeler`, `modelfile`, `labeler_args` | confirm, select_samples | the example's `gen_autonm_labels.py`, its Netmorph model file, and extra labeler arguments (e.g. the label's definition) |
| `confirm_spread` | confirm | columns of which Phase 2 takes one set per combination, so the sets differ (default `pyramidal`, `shape.radius`) |
| `confirm_dir` | confirm | where Phase 2 runs and results go (default: `outdir`); keep them, they are data |
| `outdir` | all | where results go |

## Phase 1: more samples, when the model is not good enough

`analyze.py` decides whether Phase 1 is needed. Run it when the checks fail
**and** the model's error is well above the seed-replicate scatter (ratio above
about 1.5) **and** the learning curve still falls. If the error is already near
the scatter, more samples cannot help: no model beats the noise of Netmorph
itself. (Pyr-Pyr, 2026-12-18: ratio 1.29, so Phase 1 was skipped.)

1. Choose how to pick the samples, in the settings' `selection` block:
   - `frontier` (for a requirement): for each required value K, the grid
     points whose chance of reaching K is still undecided (5% to 97%) and
     whose cost is within `window` levels of the cheapest sets; drawn with
     weight on the trees' spread, the part of the doubt that samples reduce.
     These are the points that decide which set gets recommended. 20 per K
     gives 140 samples for the 7 Pyr-Pyr thresholds.
   - `bins` (Marianna's method, for the whole range): even numbers of
     samples across bins of the predicted label, e.g. 60 per bin.
2. Check, then select:

       python select_samples.py SETTINGS.json --dry-run     # what would be drawn
       python select_samples.py SETTINGS.json               # writes the sheet and run_<name>.sh

   It never draws a parameter set already simulated or an infeasible one,
   and never overwrites. Outputs: the sample sheet (only the columns the
   labeler accepts), `_predictions.csv`, `_selection.json` and the batch
   script.
3. Grow and label on NES: `run_<name>.sh` (where NES runs; rerun it to
   continue after a stop). It runs the settings' labeler with the settings'
   `labeler_args` and the Phase 0 seed, and writes
   `<name>-labeled-<date>-RS<seed>.xlsx`. It also fills each output's NES
   metadata and marks the outputs do_not_delete (see below).
4. Add that labeled sheet to `labeled` in the settings, and run `analyze.py`
   again. For other definitions of a pattern label, relabel the new outputs
   from storage (`relabel_patterns.py`, as in `relabel_definitions.sh`) rather
   than growing them again.
5. Repeat 2 to 4 until the checks pass or the error reaches the scatter; then
   `recommend.py`, the explorer (`explorer/build.py`) and Phase 2 (`confirm.py`).

## NES metadata of the outputs

Every Netmorph output a batch makes stays in NES storage
(`<owner>/NetmorphOutput/<id>/`), with a `metadata.json` that NES fills in
(NES Docs/Metadata.md): who, when, which NES and Netmorph build, the model
text, seed, outcome, files, and the client's script, arguments and git commit.
The scripts here add what only they know, through PythonClient's storage
routes, so that a team member who finds an output (or lists outputs by tag)
can tell what it was for and what it showed:

| When | What | How |
| --- | --- | --- |
| a run starts | `batch`, `sample`, `parameters`, `randomseed`, `labeler`, `tags`, `description` | `Netmorph_Start(..., metadata=...)` in `gen_autonm_labels.py` (`-batch`, `-tags`, `-description`) |
| a run is labeled | `results` (the labels), `label_definitions`, `labeled` | `Storage_SetMetadata` |
| the data matters to a result | `do_not_delete` with the reason | `Storage_SetDoNotDelete` (`-keep REASON`) |
| a batch made before this | all of the above, and labels under every relabeled definition (`results_by_definition`) | `annotate_storage.py --expsdb ... --relabel ... --write` |

`confirm.py`, `seed_replicates.py` and `select_samples.py` write batch scripts
that pass these flags. Find the outputs later with
`Storage_List("NetmorphOutput", tag="phase2")` (or `BG_API.BGNES_list_stored`),
and read one with `Storage_GetMetadata`. Keep reasons short and specific: they
are why clean-up tools leave the data alone. The Pyr-Pyr study's 760 outputs
(Phase 0, seed replicates, Phase 2) were annotated on 2026-12-18.

## Changes from the notebooks

- Parameter sets already simulated are removed by an anti-join. The notebooks'
  `concat(...).drop_duplicates()` left them in (4 duplicates in the June Phase 1).
- A feasibility rule keeps samples out of the corner where Netmorph cannot
  place the cells.
- No upper limit on the label by default (the notebooks used `<= 2500`).
- The fit is judged by out-of-bag predictions, and the checks (coverage, learning
  curve, seed-replicate scatter) are computed and written to `checks.md`.
- Recommendation checks every feasible grid point instead of asking DiCE, and
  ranks them by cost. DiCE is still available (`recommend.py --dice N`).
- A set qualifies by the probability that a grown run reaches the value, which
  allows for simulation noise (seed-replicate scatter), not by the trees'
  lower bound alone, which leaves it out.
- Bin edges, thresholds and costs live in the settings file, not in the code.
