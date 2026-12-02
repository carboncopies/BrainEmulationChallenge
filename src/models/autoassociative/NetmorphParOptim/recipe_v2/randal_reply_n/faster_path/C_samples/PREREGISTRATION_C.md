# PREREGISTRATION_C: how few growths does a per-pathway model need? (written 2026-11-25, before any surrogate fit, learning curve or sampling simulation)

## What I have already seen (honest disclosure)
- I have seen the morph_tests2 tables (I made figures a–c and g from them): per-arm medians of Pyr→Pyr p, Int→Pyr synapses per pair, ball index and reach against size and dm.
- I have also seen the morph_tests README, the top-level randal_reply_n README (arms A0–A5, B1, B2) and the fresh_run README.
- I have NOT fitted any surrogate, computed any variance decomposition, run any learning curve or sampling simulation, or run the realism tester on the 10 baseline or fresh_run outputs. Predictions below are made before those steps.

## Data (inclusion rule fixed now)
Only growths from the line-379-fixed build (`wt/nes-linefix`) with E4 as the base config. Each row is one growth: the parameters that differ from E4 and the metrics.
| set | growths | parameters varied | metric source |
|---|---|---|---|
| BASE10 | 10 (E4, 10 seeds) | seed only | realism tester, run now on the stored NetMorph outputs |
| MT1 (morph_tests) | 24 | all-axon dm 0.9/0.5/0.2/0.1; attraction mode (dendrite nodes / somata / both); 4 seeds | tester (results.json) |
| MT2 (morph_tests2) | 39 | cell count 116–348 at constant density; dm 0.9/0.2/0.1; density control (116 cells in the x2 disc); 3 seeds | tester (results.json) |
| FR (fresh_run) | 7 | Pyr→Pyr D_synmax 0.035 (5 seeds); pyramidal group steering at D 0.0175 (2 seeds) | tester, run now on the stored outputs |
| TOP (randal_reply_n A/B arms) | 12 | interneuron-only axon weight W 0.3/0.6/1.0, interneuron group steering, Pyr D_synmax 0.035/0.05; seeds 33333/44444 | bars.py values from the README table (outputs not on disk); agreement with the tester checked on overlapping baselines |
- Excluded: post-hoc weight thinning (B1R/B2R/B1W/B2W, B1P/B1Q are re-prunings of B1, not growths); the arbor runs A–D of 2026-11-12 (pre-fix build, single seed, and the arbor change reshuffled the realisation by up to 19%); nc_study (reduced-model dynamics, no growths).
- Not varied anywhere on the fixed build, so NOT assessable: days, minneuronseparation, dendrite/axon growth and branching parameters (van Pelt B_inf, tau, E), elongation rates, interneuron D_synmax. Any sensitivity claim about them is out of scope.

## Statistics (pathway labels)
Pyr→Pyr, Int→Pyr, Pyr→Int and Int→Int connection probability (p) and synapses per connected pair (spp); interneuron axon max reach; axon ball index (log10). Recurrent inputs per pyramidal cell are secondary.

## Methods (fixed now)
- **(a) Sensitivity.** Within each set, I compute the share of variance (eta²) of each statistic explained by each varied factor and by seed (residual). On MT2, I use a two-way size × dm decomposition. I also report effect sizes in units of the BASE10 seed SD. "Sensitive" = moves the statistic by ≥ 2 seed SDs across its tested range.
- **(b) Learning curve.** Data: MT2 plus MT1's dendrite-node arms at x1, i.e. inputs log(cells) and log(dm); 4 dm levels at x1, 3 at the other sizes. Models: (1) quadratic in (log N, log dm), (2) GP with an ARD RBF kernel plus a noise term (hyperparameters by marginal likelihood), (3) k-nearest-neighbour (k = 3) as a naive baseline. Random forests are not used: scikit-learn is not installed, and I will not install packages. For k = 4…n−5 training growths (200 random subsets each), I report RMSE on the held-out growths and leave-one-out at full n, as a ratio to the seed-noise SD from replicate seeds. A model is "noise-limited" when held-out RMSE ≤ 1.25 × seed SD.
- **(c) Sequential vs random sampling.** The truth is the GP fitted to all of MT2 + MT1 plus Gaussian seed noise (BASE10 SD), on the box log N ∈ [log 116, log 348] and dm ∈ [0.1, 0.9]. Optionally I add 2 or 5 irrelevant dimensions (the 7-parameter situation). Targets are reachable ones inside the surrogate's range, with joint conditions on 2–3 statistics; e.g. "Pyr→Pyr p ≤ 0.16 and reach ≥ 370 µm and Int→Pyr spp ≥ 1.6", and others drawn at random. Strategies: random draws; Latin hypercube; sequential GP with an expected-feasibility-probability acquisition (a DiCE-like "move toward the target region" search), started from 4 random points. Outcome: evaluations until the first growth whose noise-free truth meets the target; median and 90th percentile over 100 repeats.
- **(d) Small predicts big.** Per dm and per statistic, I fit on x1, x1.5 and x2 (log-log for p, linear for spp, reach and log ball) and predict x3. The error is in units of seed SD. I also report the exponent of p in N, with its across-seed spread.
- **(e) Label cost.** I time the realism tester on one stored 116-cell output (single process, OMP threads 1) and take the capacity-proxy timing from its logs. I compare both with the growth time.

## Predictions (with my confidence)
1. MT2: cell count explains more of the Pyr→Pyr p variance than dm (65%). Ball and reach are > 80% explained by dm (90%).
2. Int→Pyr spp is moved by all-axon dm (≥ 2 SD) and by interneuron W (≥ 2 SD) (80%). Pyr→Pyr p is moved by Pyr D_synmax (0.0175→0.035: ≥ 3 SD) (90%).
3. Attraction mode (soma vs dendrite nodes) moves ball ≥ 2 SD but Pyr→Pyr p < 1 SD (70%).
4. BASE10 seed SD of Pyr→Pyr p is 0.02–0.04 (80%).
5. Learning curve: on the 2-input data, the GP or the quadratic is noise-limited by k ≤ 15 growths for Pyr→Pyr p, Int→Pyr spp, reach and log ball (70%). k-NN needs ≥ 2× more (60%).
6. Sequential search reaches a reachable target in ≤ 0.5× the median evaluations of random draws in 2 dimensions (60%), and the gap grows with irrelevant dimensions (75%).
7. Small→big: the size exponent of Pyr→Pyr p lies in [−0.6, −0.3] for every dm (80%). A fit on x1–x2 predicts x3 p within 2 seed SDs (70%). Int→Pyr spp changes by > 20% from x1 to x3 at dm 0.9 (70%) and by < 15% at dm 0.1 (60%).
8. Tester time < 2% of a 116-cell growth time (85%).

## Decision rule for the protocol
The protocol recommends, per pathway model, the smallest k at which the best surrogate is noise-limited on our data, multiplied by a dimensionality factor. That factor is the ratio of (number of coefficients of a quadratic in the sensitive parameters) to the same number for 2 parameters. Only parameters shown sensitive here, or untested ones flagged as such, count. If no model is noise-limited by k = n−5, I say so and give no number.
