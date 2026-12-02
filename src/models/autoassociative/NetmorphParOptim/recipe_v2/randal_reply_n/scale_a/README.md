# scale_a: how many pyramidal cells at p ~5% before an 8-cell (and 6-cell) assembly can complete?

All code and data in this folder (`extract.py`, `lib.py`, `gen.py`, `validate.py`, `real_best.py`, `scale.py`, `summarize.py`, `scale_S*.json`, `real_best.json`, `fig_scale.png`, `fig_real_p.png`). Nothing grown, no sims run. **M** = measured from saved e2e growths; **E** = estimated (model/extrapolation).

## Answer
**There is no N at p ~5% that makes the best 8-cell or 6-cell set complete in this growth family. (E)** Up to N=1600 the best 8-set has about 30/56 pairs and 3 nS weakest-member input, against 52/56 and 13.7 nS needed. Extrapolating the pair count log-linearly gives crossing only at N ~ 1e5-1e6 (E, optimistic: the curve is flattening); the nS criterion is not reached at any N, because of the synapse strength per pair (below). At the most N the hard limits allow (~300 pyramidal, R200/T50) the best 8-set is ~24/56 pairs, ~2.5 nS.

## 1. Measured per-pair statistics (27 saved dumps, 96 pyramidal each; M)
| | realistic (3 regrows, p 0.038-0.043) | p 0.09-0.13 (E4 D, 9 nets) | E4 control p 0.245 |
|---|---|---|---|
| synapses per connected pair | 1.03-1.06; g is **0.98 nS x synapses**; 94.9% single | 1.1-1.2 (11-14% doubles) | 2.02; g up to 17.6 nS |
| in-degree mean / var (binomial var) | 3.6-3.9 / 7.8-12.3 (3.5) | 8.8 / 74 (8) | 23 / 596 (18) |
| p(d) 0-50 ... 300-400 µm | 0.046-0.062 ... 0.020-0.028: weak decay, factor ~2 over 350 µm | factor ~3 | factor ~2 over 240 µm |
| clustering vs p_und | 0.08-0.12 vs 0.07-0.08 (mild) | 0.26 vs 0.18 | 0.54 vs 0.42 |
| reciprocity | ~p (none) | ~p | 0.27 (~p) |
Across all 60 growths (counter.json) no growth has p < 0.09 with spp > 1.15: spp rises with p (E4 control: p 0.245 -> spp 2.0). So at p ~5% the family gives ~1 nS per pair. (M)

## 2. Completion criterion from what worked (M)
Densest-set search (my `best_set` reproduces the e2e allocator: e4ctrl 55 pairs / 13.72 nS exactly; regrow 15 vs 14). STDP sims from earlier E4 work and this e2e control:
| set | pairs /56 | weakest-member input nS | STDP result |
|---|---|---|---|
| e4ctrl P0 | 55 | 13.72 | 75% cue 4/4 complete |
| s66666 P0 / s77777 P0 | 52 / 54 | 14.7 / 13.72 | 4/4 |
| s66666 P1 | 44 | 10.78 | 1/4 |
| s77777 P1 / e4ctrl P1 | 48 / 35 | 8.82 / 5.88 | 0/4 |
| regrow_s12345 (realistic) | 14 | 0.98 | 0/8 |
**Criterion (strict): >= 52 of 56 pairs and weakest-member input >= 13.7 nS** (6-cell: >= 28 of 30 and >= 13.7 nS, same nS since the cell threshold is ~13.8-16.5 nS; **E**, no 6-cell STDP data). Relaxed: >= 47 pairs and >= 9.8 nS (**E**, no completing example between 10.8 and 13.7). Only 1 of 27 grown nets (the control) meets the strict one; the next best is grow_009 (p 0.22, 48 pairs, 9.8 nS).
**Structural bound (M arithmetic):** an 8-set has 7 possible partners per cell, so at ~1 nS per synapse a cell gets at most ~7 nS. 13.7 nS needs ~2 synapses per pair on essentially every pair. N cannot change that.

## 3. Generator (E), validated at N=96 only
Spatial graph: positions uniform in a disc (R 185 µm, T 36 µm at N=96, as grown), edge probability = c x out_i x in_j x kernel(d), gamma propensities fitted to measured in/out-degree variance, kernel = measured p(d) shape (flat beyond 400 µm, assumption), c set so mean p = target; per-pair g resampled from the measured values. Best set by greedy-seeded swap local search (30-150 restarts, more at larger N).
Validation (12 draws vs the real net's own best set): regrow x3 sim 16-17 pairs / 1.1-1.2 nS vs real 15-18 / 0.98 (good); p 0.09-0.135 nets: 27-35 vs 23-39 pairs (good); **e4ctrl: sim 39 vs real 55 pairs, 11.4 vs 13.7 nS (generator misses the strong clustering/hub structure at p 0.25)**. So the generator is trustworthy near p 0.04-0.13, not at p 0.25.

## 4. Scale-up results (E; mean over 20/16/12/10/8 draws at N=100/200/400/800/1600)
K=8 best set, pairs /56 (weakest input nS):
| scenario | 100 | 200 | 400 | 800 | 1600 | strict met | extrapolated pair-crossing N |
|---|---|---|---|---|---|---|---|
| S1 expanded disc, p 0.05, measured g | 18.7 (1.7) | 22.9 (2.0) | 24.6 (2.8) | 28.2 (3.0) | 29.8 (3.2) | 0 of 8 at 1600 | ~9e5 |
| S2 compact R200/T50, p 0.05 | 18.8 (1.8) | 22.1 (2.0) | 24.3 (2.6) | 28.1 (3.0) | 31.2 (3.6) | 0 | ~2e5 |
| S3 expanded, p 0.05, g x2 (E4-like 2 nS/pair) | 18.6 (3.1) | 22.9 (4.2) | 25.4 (5.2) | 27.5 (6.1) | 29.9 (6.4) | 0 | ~1e6 (nS: ~1e6) |
| S4 expanded, p 0.10 (g from p~0.12 nets) | 25.3 (2.9) | 29.2 (3.7) | 34.4 (4.3) | 38.7 (4.9) | 38.2 (5.6) | 0 | ~2e4 |
| S5 ER null, p 0.05 | 16.4 | 17.9 | 21.3 | 21.3 | 23.2 | 0 | n/a |
K=6 (S2): 12.4 / 14.1 / 15.9 / 17.8 / 19.0 of 30; weakest input 1.5-2.9 nS. Draw SD 1.1-3 pairs, 0.2-0.5 nS. Never met at any N in any draw (0/66 draws per scenario, strict). Spatial structure helps only a little over ER (S1 vs S5: +7 pairs at 1600). The extrapolation is a log-linear fit on N>=200 and is only an order of magnitude; it ignores saturation, so true crossing is later. See `fig_scale.png`, `fig_real_p.png` (real nets: best-8 vs p; only p ~0.25 reaches the criterion).

## 5. Growability within the hard limits (M, from bio_ranges)
pyramidal <= 128 in the main bio_ranges (300 only in the morph_tests2 copy, Randal's allowance, relayed 2026-11-25; not for this folder without your OK). Radius <= 200, thickness <= 50 => volume 6.3e6 µm^3 => at 288 pyr + 72 int the density is ~57k/mm^3 (warning band 10-50k, warning only). N = 400-1600 would need radius > 200 (hard) or 100-300k cells/mm^3: **not growable within limits.** So ~300 pyramidal is the ceiling.

## Recommendation: ONE bigger growth (and an honest caveat)
**N = 288 pyramidal + 72 interneurons, R200/T50, e2e regrow config (E4 growth settings, D_synmax PP 0.005, IP 0.15), one new seed.** Expected (E): ~9 h wall under farm load (range 5-12; 0.106 N^2.14 s with N=360, 15-30 min at 116 cells), NES RSS ~3 GB, ~1.4 cores. Needs the pyramidal-limit exception. Its value is checking the N-scaling of the model (best-8 ~24/56, ~2.5 nS, in-degree ~10), **not** producing a memory: the prediction in PREREGISTRATION.md is that it will not store one (P ~95%). If the goal is a memory at p ~5% the lever is not N but per-pair strength/structure (spp ~2 and clustered hubs as in the p 0.25 control), which none of the 60 growths provides at low p; that needs a growth-knob search (e.g. dm, D_PP, days) aimed at spp-at-fixed-p, or a relaxed target (accept p 0.15-0.25 in a sub-population).
