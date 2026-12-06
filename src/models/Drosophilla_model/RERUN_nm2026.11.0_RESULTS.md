# Mushroom body samples, rerun with fixed Netmorph (v2026.11.0)

December 2026. This rerun replaces the 700-sample spreadsheet from November.

## What changed and why

After the November batch, a bug was found in Netmorph's synapse formation. The
old formula missed many of the places where an axon crosses a dendrite, so it
made too few synapses. NetmorphCMake `v2026.11.0` fixes this. We rebuilt NES
with the fix and reran all 700 samples. The parameter values are the same as
before, and so is the random seed (20240628). Only the Netmorph version
differs.

Use the new spreadsheet from now on. Don't mix rows from the old and new
spreadsheets: the same sample now grows more synapses, so old and new scores
are not comparable one-to-one.

## Files

Both files are in `src/models/Drosophilla_model` on branch
`Drosophilla_example`.

- **`NetmorphParOptim/MushroomBody_ParSpace_700_samples_nm2026.11.0-labeled-RS20240628.xlsx`**:
  the data to use. One row per sample (700 rows, in the same order as the
  original parameter sheet). All 700 runs completed, so there are no -1 or
  empty values. `RS20240628` in the name is the random seed.
- **`ExpsDB_nm2026.11.0.json`**: the run record, mainly for traceability. You
  don't need it for modeling. See "The run record" below.

The November files (`MushroomBody_ParSpace_700_samples-labeled-RS20240628.xlsx`
and `ExpsDB.json`) are kept unchanged for comparison.

## Columns

The first six columns are the parameters that were varied, as before:
`days`, `KC.shape.radius`, `KC.shape.thickness`, `KC.minneuronseparation`,
`dm.weight` and `KC.pyramidal` (the number of KCs). Everything else about the
network, including the PN and MBON layers, was held fixed.

The remaining columns are scores. Each is given for two pathways: `PNKC`
(PN → KC, the pathway being optimized) and `KCMBON` (KC → MBON, recorded for
reference).

| column | meaning |
|---|---|
| `usable_PNKC`, `usable_KCMBON` | **The equivalent of Marianna's `usable_conns2`.** The number of pre → post cell pairs whose summed AMPA peak conductance reaches a threshold. For KC → MBON the threshold is 27.44 nS, enough for one KC to drive an MBON. For PN → KC it is 3.92 nS, because about 7 PNs together should drive a KC (27.44 / 7 = 3.92). |
| `drivable_PNKC`, `drivable_KCMBON` | The number of target cells (KCs or MBONs) whose strongest k inputs together reach 27.44 nS, with k = 7 for PN → KC and k = 1 for KC → MBON. This counts the target cells that can actually be made to fire. |
| `pairs_PNKC`, `pairs_KCMBON` | All possible pairs (number of pre cells × number of post cells). Divide `usable_*` by this to get a fraction. |
| `connected_PNKC`, `connected_KCMBON` | Pairs with at least one AMPA synapse, however weak. |
| `maxg_PNKC`, `maxg_KCMBON` | The summed conductance of the single strongest pair, in nS. One synapse is about 0.98 nS. |
| `n_PN`, `n_KC`, `n_MBON` | Population sizes. `n_PN` is always 50 and `n_MBON` 34. `n_KC` follows `KC.pyramidal` (16 to 128). |

**Which column to predict.** Because `n_KC` varies, fractions are probably
better targets than raw counts: `drivable_PNKC / n_KC` (the fraction of KCs
that can be driven) or `usable_PNKC / pairs_PNKC`. This is still to be decided
with Marianna.

## Findings

Spread across the 700 samples, PN → KC:

| score | min | median | max | November median |
|---|---|---|---|---|
| `usable_PNKC` | 91 | 951 | 4836 | 614 |
| `usable_PNKC` / `pairs_PNKC` | 0.08 | 0.29 | 0.86 | 0.19 |
| `drivable_PNKC` / `n_KC` | 0.21 | 0.66 | 1.00 | 0.48 |
| `maxg_PNKC` (nS) | 25 | 539 | 3195 | 225 |

- **Scores went up, but the samples kept their order.** Per sample, usable
  pairs rose by a median factor of 1.5 and the drivable KC fraction by a median
  of 0.12. Samples that scored high in November still score high (rank
  correlation 0.95), so anything learned from the November data about which
  regions of parameter space are good should still hold.
- **`KC.shape.radius` still matters most.** Its rank correlation with the PN →
  KC fractions is about -0.9: smaller KC discs give more connectivity. The PN
  disc has a fixed radius of 300 µm, and a small KC disc lies mostly under it.
  The other parameters have small effects; longer growth (`days`) helps a
  little.
- **`dm.weight` (axon guidance strength) matters more than it first appears
  (correction, 4 December).** Across the whole dataset it hardly correlates
  with the scores (about -0.08), because radius dominates. But comparing
  samples with similar KC radius, a higher `dm.weight` clearly lowers the
  connected fraction (rank correlation about -0.6) and lowers the usable and
  drivable fractions (about -0.2 to -0.4). For example, at a KC radius of
  350–450 µm the median drivable fraction is 0.88 with `dm.weight` ≤ 0.3 and
  0.75 with `dm.weight` ≥ 0.8. Looking at the grown networks in 3D shows why:
  strong guidance makes PN axons gather near the center of the KC layer and
  coil around dendrites they already reach, piling many synapses onto fewer
  pairs (this is also why it raises `maxg_PNKC`).
- **The drivable fraction now tops out for small KC discs.** 79 samples (11%)
  have `drivable_PNKC / n_KC` of 0.95 or more, and 19 reach 1.00 (in November:
  9 and 3). All of them have `KC.shape.radius` of 400 µm or less. In that
  corner, almost every KC can be driven, so the model has little to tell apart
  there. Elsewhere the scores still vary well.
- **KC → MBON is for reference only.** The MBON parameters were not varied, so
  these columns are not optimized results for that pathway. Its scores also
  rose (median drivable MBONs 26 of 34, was 16), and they are mildly
  anti-correlated with the PN → KC scores, so settings that are good for PN →
  KC are not automatically good for KC → MBON.
- **The results are relative to the fixed PN layer.** Since the radius effect
  comes from how much of the KC disc lies under the PN disc, a different PN
  layer would probably shift the best KC settings.

## What this means for the predictive model

- **The data are fine.** The correction above is about how we read the
  results, not the results themselves. Nothing needs rerunning.
- **Keep `dm.weight` as an input,** even though a simple correlation over the
  whole dataset makes it look irrelevant. It is the second real lever after
  `KC.shape.radius`, and its effect depends on radius, which a random forest
  can capture.
- **Expect the optimum to favor low `dm.weight`** (within the sampled range,
  0.1–1.0) when the target is a connected, usable or drivable fraction. That
  fits with realism: high `dm.weight` produces wrapped axons.
- **Avoid `maxg_*` or raw synapse counts as targets.** They reward the
  wrapping and would push `dm.weight` up.
- **Don't carry over conclusions about `dm.weight` from the November data.**
  Before the Netmorph fix its effect on these scores was much weaker.

## The run record (`ExpsDB_nm2026.11.0.json`)

A JSON file with one entry per sample under the key `"reservoir"`. Each entry
has two parts:

- **`IN`:** what went into the run. `sample` (the spreadsheet row, from 0),
  `directives` (the parameter values as given to Netmorph), `modelfile`,
  `randomseed`, `nes_commit` and `netmorph_version` (`v2026.11.0` for every
  sample), plus the script version and start time.
- **`OUT`:** what came out. The same scores as in the spreadsheet, plus
  `synapse_contact_fraction` (`corrected (tx/PQ)` for every sample, confirming
  the fix was active), `report_randomseed` (the seed Netmorph reports it used)
  and `NetmorphOutputDirectory` (where the grown network is stored on the VM,
  in case we want to inspect it). Since 2026-12-05 the large files there are
  zstd-compressed (`<name>.zst`) to save space: read one with
  `zstd -dc <file>.zst`. `netmorph_inspect.py` reads them directly.

The record exists so that every row in the spreadsheet can be traced back to
the exact build, settings and network that produced it.
