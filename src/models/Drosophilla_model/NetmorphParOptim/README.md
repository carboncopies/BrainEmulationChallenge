# Mushroom body (PN → KC): Netmorph parameter optimization

Two ways to work on the same Phase 0 data. They do not depend on each other;
use either, or both.

| | Your own script | The shared process |
| --- | --- | --- |
| Code | `Drosophila_phase1.py` (unchanged) | `src/components/paroptim/` (also used for the autoassociative Pyr-Pyr pathway) |
| Settings | in the script | `mushroombody_drivable.settings.json` (label `frac_drivable`), `mushroombody_usable_pnkc.settings.json` (label `usable_PNKC`) |
| Model | 1000 trees, random_state 27 | 100 trees, random_state 42 (change under `"model"`) |
| Output | `phase1_output/` | `results_<name>/` (git-ignored) |

## The shared process

The steps, the settings keys and the reasons for each step are in
`src/components/paroptim/README.md`. The whole process, as run for the Pyr-Pyr
pathway, is in `src/models/autoassociative/NetmorphParOptim/docs/pyrpyr_handoff.md`.
Run the commands from this folder:

```bash
C=../../../components/paroptim
PY=~/venvs/paroptim/bin/python               # pandas, scikit-learn, matplotlib; shap for explain.py
S=mushroombody_drivable.settings.json

$PY $C/analyze.py $S        # model, good-enough checks, figures
$PY $C/explain.py $S        # how each parameter drives the label
$PY $C/recommend.py $S      # cheapest parameter sets for each requirement threshold
$PY $C/confirm.py select $S 0.8      # Phase 2: grow the cheapest sets for K = 0.8, 3 seeds each
$PY $C/explorer/build.py $S          # data for the requirement explorer
```

`frac_drivable` is not a column of the labeled sheet: the settings compute it
as `drivable_PNKC / n_KC` (key `derived`), as `Drosophila_phase1.py` does.

First results (2026-12-18, Phase 0 with Netmorph v2026.11.0): `frac_drivable`
OOB R² 0.92, median error 3.8%; `usable_PNKC` OOB R² 0.96, median error 9.3%.
Both learning curves are still falling (9% and 20% over the last doubling of
samples).

## Still open

- **Requirement.** The thresholds in `requirement` are placeholders. Set them
  from what the PN → KC pathway must do. The explorer lets you try any value.
- **Seed scatter.** The noise check, and the chance that one grown network
  meets a requirement, need the seed-to-seed scatter. Seed replicates were
  grown on 2026-12-09 (`../replicates1/`, on the VM only), before
  `seed_replicates.py` wrote the layout the scripts read. Until it is
  measured, chances count the model's uncertainty only and are optimistic.
  To measure it: `$PY $C/seed_replicates.py select ...` (see its `--help`),
  run the `run_replicates.sh` it writes, then
  `$PY $C/seed_replicates.py analyze ... --target "drivable_PNKC / n_KC" --band KC.pyramidal`
  and point `replicates` and `replicates_tag` in the settings at the result.
- **Feasibility.** All 700 Phase 0 samples grew, so there is no feasibility rule.
- **NES metadata.** This folder's `gen_autonm_labels.py` (0.3.0) does not
  record batch, sample and labels in each output's NES metadata, as the
  autoassociative labeler 0.4.1 does (`-batch`, `-tags`, `-keep`). The shared
  scripts leave those flags out for it, so its batches run as before.
