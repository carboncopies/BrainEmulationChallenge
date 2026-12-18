# Netmorph parameter optimization (autoassociative example)

The search for Netmorph growth parameters that give the autoassociative CA3
network enough connectivity on its pyramidal-to-pyramidal (Pyr-Pyr) pathway.
Marianna Gabrielyan developed the process; it is described in
[ML Optimization of Netmorph Parameters](https://docs.google.com/document/d/1PwlASyIFh-ld6Q0WCnykHpS_0Q_-IjWqB7zmC1DxJJ0/edit).
Her notebooks are in `legacy/`. The scripts that replace them are in
[src/components/paroptim](../../../components/paroptim/README.md), shared by all
examples.

## Settings

Three labels of the same samples, one settings file each:

- `pyrpyr_usable_conns2.settings.json`: `usable_conns2`, Marianna's label. The
  number of Pyr-Pyr pairs whose summed AMPA g_peak is at least 27.44 nS / 4
  (enough for 4 cue cells to fire a cell; in NES that is 8 or more AMPA synapses).
- `pyrpyr_patterns.settings.json`: `robust_patterns`, the number of disjoint
  8-cell patterns that every 4-cell cue recalls through usable Pyr-Pyr pairs
  (`../pattern_capacity.py`). It says directly how many patterns the network
  can store, so its requirement is a number of patterns.
- `pyrpyr_recall.settings.json`: `recall_patterns`, the general pattern label
  used for Phase 2: patterns of 8 to 12 cells, each recalled (8 of its cells
  firing) from at least 50% of its 4-cell cues; each pattern keeps 8 cells of
  its own. `robust_patterns` is its strict case (8 cells, every cue). This file
  also holds the requirement (K = 4, reliability 0.9) and the Phase 2 folder.

```
python ../../../components/paroptim/analyze.py pyrpyr_patterns.settings.json
```

## Labeling

`../gen_autonm_labels.py -excel <samples>.xlsx` grows and simulates each sample
on NES and writes `<samples>-labeled-RS<seed>.xlsx` with the label columns.

- From version 0.3.0, `usable_conns2` counts Pyr-Pyr pairs only, as intended.
  Up to 0.2.0 it also counted usable pyramidal-to-interneuron pairs (0 to 308 per
  sample in Phase 0); that count is now `usable_conns2_pyrint`.
- 0.3.0 also writes `robust_patterns` and `robust_patterns_seeds`; 0.4.0 adds
  `recall_patterns` (`-PATTERNMAXSIZE`, `-CUEFRACTION`). 0.4.1 writes each
  output's NES metadata (`-batch`, `-tags`, `-description`, `-keep`): see
  "NES metadata of the outputs" in src/components/paroptim/README.md.
- `../relabel_patterns.py` adds the pattern columns (`-recall` for `recall_patterns`) to a batch labeled by an older
  version, from the Netmorph output it left on the server.

Name the parameter columns exactly as the labeler expects them. A column it
does not recognize (for example `'dm.weight '` with a trailing space) is replaced
by a default value, with only a printed warning. Since the Phase 0
rerun the sheets leave out `interneuron` on purpose, so the labeler uses its
default of 16: this is the Pyr-Pyr pathway, where connections with interneurons
hardly matter. The interneuron count may still affect where pyramidal cells are
placed; that comes back with the pathways that involve interneurons.

## Data files

- `ParameterSpace_700_samples.xlsx`, `..._parspace.json`: Phase 0 samples (with
  `interneuron`) and the parameter-space definition. `sample.py` reproduces them.
- `Phase0_700_samples_nm2026.11.0.xlsx`: the same samples without `interneuron`,
  as grown with Netmorph v2026.11.0 (December 2026).
- `Phase0_700_samples_nm2026.11.0-labeled-20261207-RS20240628.xlsx`: their
  labels (labeler 0.2.0: `usable_conns2` includes Pyr-Int pairs).
- `...-patterns.xlsx` / `.json`: the same with the 0.3.0 labels, and the patterns found.
- `...-recall.xlsx` / `.json`: with `recall_patterns` (12 cells, 50% of cues).
- `seed_replicates_nm2026.11.0/`: 12 samples rerun with three seeds (`recall/`:
  the same runs with `recall_patterns`).
- `phase2_nm2026.11.0/confirm_K4/`: Phase 2, the 8 cheapest sets for K = 4
  grown with 3 seeds each (`confirm.py`).
- `definitions/<maxM-cfC>/`: Phase 0 and the replicates labeled with
  `recall_patterns` for largest pattern M and cue share C%, written by
  `relabel_definitions.sh`; the data of the requirement explorer.
- June 2026 (older Netmorph, before the fix): `Phase0_700_samples-labeled-RS20240628.xlsx`,
  `Phase1_1500_samples*.xlsx`, `Phase1_1500_700_combined_labeled-RS20240628.xlsx`.
- `test_sample.xlsx`, `test_sample_labeled_1.xlsx`: small test set.
- `results_*/`: outputs of the scripts (not committed).
- `docs/`: the study's write-ups as Markdown: the results (`pyrpyr_results.md`)
  and the hand-off for the next pathway (`pyrpyr_handoff.md`).

## app/

Marianna's Flask web app for DiCE counterfactuals, on the June labels. It is
replaced by the requirement explorer,
[src/components/paroptim/explorer](../../../components/paroptim/explorer/README.md),
which works from `definitions/`.

## Other examples

The mushroom body version of this process is in
`src/models/Drosophilla_model/NetmorphParOptim` on the branch `Drosophilla_example`.
It imports `parspace.py` from this directory, which now forwards to the component.
