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
| 2 | `select_samples.py` | if the checks fail: draws new samples across bins of the predicted label |
| 3 | `explain.py` | SHAP values and partial dependence: how each parameter drives the label |
| 4 | `recommend.py` | the cheapest parameter sets that reach each required label value, with margin |
| 5 | `confirm.py` | Phase 2: grows the cheapest sets for a required value K with several seeds, and reports how many runs reach K |
| – | `explorer/` | a page to choose a requirement (K, cue share, overlap, chance) and see the cheapest parameter sets; see explorer/README.md |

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
| `labeled` | all | list of labeled sheets; they are concatenated |
| `parspace` | all | the `_parspace.json` from `sample.py`: the grid's levels |
| `failed_below` | all | label values below this mark failed samples (default 0; the labeler writes -1) |
| `filter` | all | optional `{"min": ..., "max": ...}` on the label; leave it out to use all samples |
| `feasibility` | analyze, select, recommend | `{"expression": ..., "why": ...}`: a pandas expression of the parameters that is true where samples can be grown. Grid points where it is false are never drawn or recommended |
| `model` | all | random forest: `n_estimators`, `random_state`, `test_size`, `split_seed` (defaults 100, 42, 0.2, 27, as in the notebooks) |
| `checks` | analyze | thresholds of the good-enough checks; defaults in `analyze.py` |
| `replicates`, `replicates_tag` | analyze | the directory of `seed_replicates.py` and the `--tag` its analysis used (`{target}` = the label), for the noise check |
| `sampling` | sample | bounds, increments, number of samples, seed, output sheet |
| `selection` | select_samples | `bins` (lower edges of the predicted label), `per_bin`, `seed`, `exclude` (sheets already simulated), `output` |
| `requirement` | analyze, recommend, confirm | `thresholds` (label values to reach), `cost` (column or columns to minimise), `top`, `reliability` (probability that one grown run reaches the value; default 0.9), `build_offset` (added to predictions; default 0) |
| `replicates_band` | recommend, confirm | the column whose bands the seed-replicate scatter was measured by (default `pyramidal`) |
| `labeler`, `modelfile`, `labeler_args` | confirm | the example's `gen_autonm_labels.py`, its Netmorph model file, and extra labeler arguments (e.g. the label's definition) |
| `confirm_dir` | confirm | where Phase 2 runs and results go (default: `outdir`); keep them, they are data |
| `outdir` | all | where results go |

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
