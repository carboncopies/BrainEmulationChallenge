# BIAS: NES STDP index-order bias, measured (2026-12-04)

Plan and predictions: `PREREG_bias.md` (written before any sim; Addenda 1 and 2 written before the refinement sims). Data: `raw/bias_*.json`, `bias_results.json`, `logs/analyze.out`, scripts `bias_run.py`, `bias_analyze.py`. 17 sims run: 16 valid (12 planned, R1, R2, R3, D1) plus one invalid (the first R3 ran 40 cells by a code bug; kept as `raw/bias_S_R3_INVALID_40cells.json`, not a result; R3 was re-run). V2T140 (155 cells), 40 forced pyramidal cells (183 in-set AMPA pairs: 70 forward = pre index < post index, 113 backward), 40 volleys 150 ms apart, STDP on, no other input. Own instances only (S = nes-std-build API 8200 / NES 8202; L = nes-linefix API 8210 / NES 8212). No NES source change; SetSTD never sent; both instances stopped by verified PID (cwd check): S NES 1722265 / API 1722921, L NES 1723172 / API 1724033.

## Answer
1. **The bias is real, exact, and purely by index.** All 40 cells forced in the same simulation step (LIFtest default, Dt 1 ms): forward pairs gain 0.00871 per volley (analytic 0.0087: dt = 4 ms), backward pairs gain exactly 0 (AI = +1.000, 70/70 forward pairs potentiate, 0/113 backward). Identical on both builds (std and linefix agree to 3 digits in C1, C4, C5, C7).
2. **It is the index (position in the simulation neuron list), not ID magnitude or index gap**: forward dw is the same in every |index gap| bin (0.0087 in gaps 0-20, 20-50, 50-128). Creation order cannot be separated from index (a neuron's ID is its position in the Neurons vector, assigned at creation), so "creation order" and "index" are the same variable in NES.
3. **Sub-step time offsets do not help.** Random jitter of up to 0.9 ms inside one 1-ms step: still AI = +1.000 (C3). Reversed precise times 0.02 ms apart inside one step (descending index first): still forward-only, AI +0.98 (C8). Inside a step NES applies index order, not the forced time.
4. **Different steps fix it, and then time order wins.** Cells 1 ms apart in descending index order (C7): sign reverses, AI -0.98 (backward pairs 0.0065 per volley, forward 0.00006). Cells 1 ms apart in a fresh random order per volley (C4): AI -0.03, F 0.0029, B 0.0031 per volley.
5. **The rule itself is exactly as read in the source.** With the recorded spike times of D1, dw per pair = sum over post spikes of kernel(t_post - t_pre_last + 4 ms), with t_pre_last = the pre cell's last spike at or before the post spike, reproduces the measured dw of all 183 pairs with correlation 1.0000 (mean 0.0169 both). Forced spike times keep their 0.1 ms offsets (D1), so Dt 0.1 does resolve them. No weight decreases anywhere (0 in all valid sims).

## Table (S build unless noted; per-volley dw, 40 volleys)
| cond | protocol | F fwd | B bwd | AI all pairs | AI "clean" pairs (no cell with extra spikes) |
|---|---|---|---|---|---|
| C1 (also L) | simultaneous, Dt 1 | 0.00871 | 0.00000 | +1.000 | +1.000 |
| C2 | simultaneous, Dt 0.1 | 0.00919 | 0.00154 | +0.713 | +1.000 |
| C3 | jitter < 0.9 ms in one step | 0.00868 | 0.00000 | +1.000 | +1.000 |
| C4 (also L) | 1 ms chain, random order per volley, Dt 1 | 0.00292 | 0.00311 | -0.032 | -0.032 |
| C5 (also L) | doublet +3 ms, Dt 1 | 0.01799 | 0.01401 | +0.124 | +0.274 (B/F 0.57) |
| C6 | doublet, Dt 0.1 | 0.01805 | 0.01475 | +0.101 | +0.274 |
| C7 (also L) | 1 ms chain, descending index | 0.00006 | 0.00648 | -0.982 | -1.000 |
| C8 | 0.02 ms chain, descending index, Dt 1 | 0.00824 | 0.00008 | +0.980 | +0.980 |
| R1 | 0.1 ms chain, random order, Dt 0.1 | 0.00584 | 0.00818 | -0.167 | **0.000** (F = B = 0.00478) |
| R2 | R1 with order, then its exact reverse | 0.00583 | 0.00821 | -0.170 | **0.000** (F = B = 0.00474) |
| R3 | R1 with 100 cells (1,342 pairs: 616 fwd, 726 bwd) | 0.01243 | 0.01254 | **-0.004** | +0.013 (F 0.00477, B 0.00465) |
"Clean" = pairs where neither cell fired extra spikes (secondary spikes: recurrent drive from the 40-100 forced cells; 8-9 non-forced cells also fire 20-140 spikes in every condition). Extra spikes add real, order-dependent potentiation (that is genuine network learning, not the index artifact); they are why "all pairs" AI in R1/R2 is -0.17 (one cell with extra spikes, B pairs onto it).

## Workaround (no NES change)
**Never force a pattern's cells in the same step.** Use a fresh random order per volley with each cell in its own step: R1 = cells 0.1 ms apart in a new random permutation every volley, Dt 0.1 ms (window 4 ms for 40 cells, 10 ms for 100 cells). Measured: AI 0.000 (clean), -0.004 (100 cells, all pairs). Cost and limits:
- Rate: each direction potentiates only in the volleys where its pre cell fires first, so per-direction F = B = 0.0048 per volley (0.55 of the biased forward-only rate); the sum F + B = 0.0096 per volley exceeds the biased 0.0087. No unbiased protocol can give each direction the biased forward rate with this potentiation-only rule. Preregistered clause "F >= 0.8 x C1 F" is therefore not met (0.55); I keep it as a MISS and judge the workaround on symmetry and on F + B.
- Dt 0.1 costs about 10x the wall time of Dt 1 (V2T140: 74 s vs 17 s for the same 6.3 s sim; 100 cells, 6.3 s sim: 162 s).
- Alternatives measured: C4 (Dt 1, 1 ms chain) is symmetric (AI -0.03) and 10x cheaper but learns at 0.34 of C1's F and its window grows with the number of cells (40 ms for 40 cells, ~100 ms for 100: pairs far apart in the chain learn almost nothing). The doublet (+3 ms) is cheap and strong (F 0.018) but stays asymmetric by arithmetic: forward gets two dt 4 ms events (2 x 0.0087), backward one dt 7 ms event (0.0099): B/F 0.57-0.78; it is acceptable only when every pair will saturate anyway.
- Not tested and not needed: randomized index assignment (only permutes which pairs are forward; needs a new model file) and a post-hoc reference correction (the lost backward potentiation cannot be restored by rescaling).
- Caution for training: with 100 forced cells ~32 extra spikes per volley appear among the set, and non-forced cells fire too; STDP potentiates those pairs as well. Any encoding run must report spikes outside the forced set.

## Prediction scoring
PREREG_bias: P1 C1 HIT (F 0.00871, B 0), C2 MISS (AI 0.71; clean 1.0: one extra-spiking cell). P2 HIT. P3 HIT. P4 HIT (C4 -0.03, C5 0.124, C6 0.101; C5 F = 2.07 x C1). P5 HIT. P6 HIT. P7 HIT. P8 HIT. P9 (no secondary spikes) MISS: non-forced cells fired in every condition. Addendum 1: R1 MISS (AI -0.167 all pairs; F, B outside 0.007-0.0095; clean AI 0 but F 0.0048), R2 MISS (AI -0.17 all pairs, clean 0.000; CV(dw) 0.70 vs R1 0.69, not lower), R3 AI HIT (-0.004) / F within 25% of R1 MISS (0.0124 vs 0.0058, secondary spikes). Addendum 2: D1 "times quantized" (55%) MISS: times are kept. Overall 10 HIT / 7 MISS counting each clause; the misses are all about rate and secondary spikes, none about the direction of the bias.
