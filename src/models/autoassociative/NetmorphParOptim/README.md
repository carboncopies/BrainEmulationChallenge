# Netmorph parameter optimization (autoassociative example)

This directory holds the machine-learning search for Netmorph growth parameters
that give the autoassociative network enough usable connections. It was written
by Marianna Gabrielyan. The process is described in the document
[ML Optimization of Netmorph Parameters](https://docs.google.com/document/d/1PwlASyIFh-ld6Q0WCnykHpS_0Q_-IjWqB7zmC1DxJJ0/edit).

In short: sample the parameter space, simulate the samples, train a random
forest on the results, predict the target on the full parameter grid, and pick
the next samples from the predictions.

## Files, in running order

1. `Phase0_Netmorph_ParSpace.py` / `.ipynb`: Latin hypercube samples of the
   parameter space. Writes the samples (`.xlsx`) and the parameter-space
   definition (`<samples>_parspace.json`) to the current directory.
2. Labeling: `../gen_autonm_labels.py -excel <samples>.xlsx` grows and simulates
   each sample on NES and writes `<samples>-labeled-RS<seed>.xlsx` with the
   target columns (`usable_conns1`, `usable_conns2`).
3. `Phase1_Optim.ipynb`: random forest on the labeled Phase 0 samples, checks of
   the fit, prediction on the full grid, selection of the Phase 1 samples.
4. `Phase2_Optim.ipynb`: the same on the labeled Phase 1 samples, selection of
   the Phase 2 samples.
5. `Generate_DiCE_Counterfactuals.ipynb` and `app/` (a small Flask web app):
   counterfactuals (DiCE), that is, parameter changes that move a sample into a
   wanted target range.

`parspace.py` holds the helpers that build the prediction grid from the
parameter-space definition and check its range.

`seed_replicates.py` measures the scatter between repeated simulations of the
same parameters with different random seeds, the noise floor no model can beat,
and compares it with the model's out-of-bag error. `select` picks about 12
labeled samples spread over the parameter space and writes a script that reruns
them with new seeds (run it where NES runs); `analyze` reports the pooled scatter
and the model error, by band if asked. See `seed_replicates.py --help`. It works
for any example that has a `gen_autonm_labels.py`.

## Data files

- `ParameterSpace_700_samples.xlsx`: Phase 0 samples (700).
- `ParameterSpace_700_samples_parspace.json`: their parameter-space definition.
- `ParameterSpace_700_samples-labeled.xlsx`, `Phase0_700_samples-labeled-RS20240628.xlsx`:
  labeled Phase 0 samples.
- `Phase1_1500_samples.xlsx`, `Phase1_1500_samples-labeled-RS20240628.xlsx`: Phase 1
  samples, unlabeled and labeled.
- `Phase1_1500_700_combined_labeled-RS20240628.xlsx`: Phase 0 and Phase 1 combined.
- `test_sample.xlsx`, `test_sample_labeled_1.xlsx`: small test set.

## legacy/

`legacy/Phase1_Netmorph_ParOptim.ipynb` is an older Phase 1 notebook. It is
superseded by `Phase1_Optim.ipynb`. Do not use it as a template.

## Reusing this for another example

- Define the parameter space once, in Phase 0 (bounds and increments). Build the
  prediction grid from the `_parspace.json` that Phase 0 writes. Do not type the
  grid ranges into the notebooks. A random forest cannot extrapolate: grid points
  outside the sampled range get meaningless predictions.
- Keep the range check (`parspace.check_in_range`) before predicting on the grid.
  Compare the histogram of grid predictions with the histogram of the target.
- Use the random forest on all parameters, as in `Phase1_Optim.ipynb`. Use PCA only
  if the inputs are correlated. Latin hypercube inputs are not, so PCA reduces
  nothing there.
- Judge the fit on the training set with out-of-bag (OOB) predictions, not
  in-sample predictions.
- Before asking for more samples, look at the learning curve and at the scatter
  between seed replicates (`seed_replicates.py`). If the curve has leveled off, or the error is close to
  the replicate scatter, more samples of the same kind will not help.
- Set your own bin edges and sample counts for sample selection (`BIN_EDGES`,
  `SAMPLES_PER_BIN`). The values in these notebooks are for `usable_conns2` of
  this example. The same goes for the
  `desired_range` and `permitted_range` in the DiCE cells, which are typed in.
- Name the parameter columns exactly as `../gen_autonm_labels.py` expects. A
  column it does not recognize (for example `'dm.weight '` with a trailing space)
  is replaced by a default value, with only a printed warning.

## Requirements

The Python packages used are listed in `../paroptim_installed_pkgs.txt`.

## Other examples

The mushroom body adaptation of this process is in
`src/models/Drosophilla_model/NetmorphParOptim` on the branch `Drosophilla_example`.
