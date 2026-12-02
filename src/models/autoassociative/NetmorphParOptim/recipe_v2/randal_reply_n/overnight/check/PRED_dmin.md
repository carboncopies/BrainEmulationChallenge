# PRED_dmin: selected-set minimum member in-degree d_min (d uncapped), W3, 2026-11-27 00:40

Generator: `scale_a/gen.py` (kernel + in/out heterogeneity calibrated on grown graphs: F10 for p >= 0.08, F5 below), geometry R183/T38 for N=128, R200/T50 for N=300, 500. Selection: `lib.best_set` (objective min member input + 0.05 sum, binary graph = d uncapped), **200 restarts**, 5 draws per cell (468 searches, `pred.py`, `pred_*.json`). Cells show mean d_min over 5 draws (min-max in `pred_table.json`). E = estimated.

## Generator d_min (mean of 5 draws)

| N | p | K=30 | 40 | 50 | 60 | 80 | 100 |
|---|---|---|---|---|---|---|---|
| 128 | 0.06 | 2.4 | 2.6 | 2.0 | 2.2 | 1.6 | 0.6 |
| 128 | 0.08 | 3.6 | 3.6 | 3.6 | 4.0 | 3.0 | 2.2 |
| 128 | 0.10 | 4.6 | 4.8 | 4.4 | 4.0 | 4.4 | 3.4 |
| 128 | 0.13 | 6.0 | 5.8 | 5.8 | 6.6 | 4.4 | 4.4 |
| 128 | 0.15 | 6.6 | 7.0 | 7.0 | 7.6 | 6.2 | 4.0 |
| 300 | 0.06 | 4.4 | 4.6 | 4.6 | 5.0 | 5.0 | 5.0 |
| 300 | 0.08 | 5.4 | 6.0 | 6.2 | 6.4 | 7.0 | 7.6 |
| 300 | 0.10 | 6.8 | 7.0 | 8.0 | 8.0 | 8.8 | 8.2 |
| 300 | 0.13 | 8.8 | 9.2 | 9.8 | 10.2 | 11.6 | 12.0 |
| 300 | 0.15 | 9.4 | 11.0 | 11.6 | 12.6 | 13.8 | 13.2 |
| 500 | 0.06 | 5.0 | 5.6 | 6.0 | 6.0 | 6.2 | 6.0 |
| 500 | 0.08 | 6.2 | 7.2 | 7.6 | 8.4 | 8.8 | 9.4 |
| 500 | 0.10 | 7.8 | 9.0 | 9.8 | 10.0 | 12.0 | 11.8 |
| 500 | 0.13 | 9.6 | 11.6 | 12.2 | 14.2 | 14.8 | 14.4 |
| 500 | 0.15 | 11.4 | 13.2 | 13.8 | 15.0 | 16.0 | 17.6 |

## Calibration against real graphs (the generator is optimistic at K >= 50)

Real graphs, same selection code, 200 restarts, 128 pyramidal cells:

| graph | p | K=30 | 40 | 50 | 60 | 80 | 100 |
|---|---|---|---|---|---|---|---|
| K40 growths K128_1/2/3 (my search) | 0.088-0.104 | 1 / 3 / 4 | 1 / 2 / 3 | 0 / 0 / 2 | 0 | 0 | 0 |
| W1 G128_D0125 (their search, objective sum min(d,10)) | 0.100 | 4 | 4 | 3 | 2 | 1 | 0 |
| W1 G128_D017 | 0.130 | 6 | 5 | 2 | 2 | 1 | 0 |
| generator, N=128, p 0.10 | 0.10 | 4.6 / 4.8 / 4.4 / 4.0 / 4.4 / 3.4 |
| generator, N=128, p 0.13 | 0.13 | 6.0 / 5.8 / 5.8 / 6.6 / 4.4 / 4.4 |

- At K 30-40 the generator is close to W1 G128 (4.6 / 4.8 vs real 4 / 4 at p 0.10; 6.0 / 5.8 vs 6 / 5 at p 0.13) and **1.5-2x above the K40 growths** (real 2-3, generator 4.6-4.8 at p ~0.10). At K >= 60 the generator stays at 3-5 while real graphs go to 0-2: **real d_min falls with K, the generator is flat.** Cause, probably: real in-degree is more heterogeneous (hub-dominated) than the gamma model, so a large set has to include low-in-degree cells.
- So treat generator d_min as an upper bound for K >= 50 and as about right (G128_D0125-like) or 1.5-2x high (K40-like) for K 30-40.

## Calibrated prediction for the rule (K* = largest K with d_min >= 8, else highest d_min, larger K on ties)

Ratio real/generator from W1 G128_D0125 (p 0.10): K30 0.87, K40 0.83, K50 0.68, K60 0.50, K80 0.23, K100 0.00. Applied to the generator as a low estimate (high estimate = generator itself):

| N | p | calibrated d_min K=30 | 40 | 50 | 60 | 80 | 100 | predicted K* (low est.) | d_min >= 8 anywhere? |
|---|---|---|---|---|---|---|---|---|---|
| 300 | 0.06 | 3.8-4.4 | 3.8-4.6 | 3.1-4.6 | 2.5-5.0 | 1.1-5.0 | 0.0-5.0 | 40 | no |
| 300 | 0.08 | 4.7-5.4 | 5.0-6.0 | 4.2-6.2 | 3.2-6.4 | 1.6-7.0 | 0.0-7.6 | 40 | no |
| 300 | 0.10 | 5.9-6.8 | 5.8-7.0 | 5.5-8.0 | 4.0-8.0 | 2.0-8.8 | 0.0-8.2 | 30 | generator: K 100 |
| 300 | 0.13 | 7.7-8.8 | 7.7-9.2 | 6.7-9.8 | 5.1-10.2 | 2.6-11.6 | 0.0-12.0 | 40 | generator: K 100 |
| 300 | 0.15 | 8.2-9.4 | 9.2-11.0 | 7.9-11.6 | 6.3-12.6 | 3.1-13.8 | 0.0-13.2 | 40 | generator: K 100 |
| 500 | 0.06 | 4.3-5.0 | 4.7-5.6 | 4.1-6.0 | 3.0-6.0 | 1.4-6.2 | 0.0-6.0 | 40 | no |
| 500 | 0.08 | 5.4-6.2 | 6.0-7.2 | 5.2-7.6 | 4.2-8.4 | 2.0-8.8 | 0.0-9.4 | 40 | generator: K 100 |
| 500 | 0.10 | 6.8-7.8 | 7.5-9.0 | 6.7-9.8 | 5.0-10.0 | 2.7-12.0 | 0.0-11.8 | 40 | generator: K 100 |
| 500 | 0.13 | 8.3-9.6 | 9.7-11.6 | 8.3-12.2 | 7.1-14.2 | 3.4-14.8 | 0.0-14.4 | 40 | generator: K 100 |
| 500 | 0.15 | 9.9-11.4 | 11.0-13.2 | 9.4-13.8 | 7.5-15.0 | 3.6-16.0 | 0.0-17.6 | 40 | generator: K 100 |

## One sentence
**At G300 with p 0.06-0.10 the rule will most likely pick K* = 30-40 with d_min about 5-7 (calibrated 5.8-7.0 at p 0.10; the generator alone says K 80-100 with d_min 8-9, but real graphs lose d_min as K grows, so I do not expect d_min >= 8 at p <= 0.10 (about 20%); at p 0.13-0.15 K 40 reaches 7.7-11 (d_min >= 8 about 55%), so a G300 twin at p 0.13 is the safer recall network and the below-6 warning of the plan applies to p 0.06-0.08 (K* 40, d_min 3.8-6).**

Caveats: (1) calibration set is one G128 graph pair (p 0.10 and 0.13) plus three K40 growths, N = 128 only; the ratio may change at N = 300. (2) My search objective is min member input + 0.05 sum, W1's is sum of min(d,10); on the same real graphs mine gave lower d_min at K >= 50 (0-2 vs 1-3). Differences of 1 in d_min between the two searches are therefore noise-level. (3) Binary graph, d counted from contacts, as in the plan; spp does not enter. (4) The 5 draws per cell have SD about 0.5-1.0 d_min.
