# B_hybrid: grown arbors kept, placement/contact counting does the connectivity search (2026-11-25), offline only
Preregistration: PREREGISTRATION_hybrid.md (written before the runs). No NES, no growth, no sims; <= 12 cores. Counter = A_template/contacts.py (reproduces grown contacts within 2.4%); common.py adds candidates() = every geometric candidate with its closest distance (<= 0.3 um), so any D_synmax per pathway is a threshold. Scripts: val.py, idea1.py, idea1b.py, idea2.py, idea3.py, idea4.py; results *.json. Metrics: realism-tester code (rt.stats.compute) + ball formula.

## 0 Short answer
YES for p(Pyr->Pyr) and Int->Pyr synapses per pair, NO for interneuron reach and the axon ball. One growth (E4, dm 0.9) plus a D_synmax threshold scan reaches p(PP) in 0.9-10% and Int->Pyr >= 4 per pair on 10/10 grown models, with arbors untouched (0% length change). Reach 136 um (target 390-870) and axon ball 2,000-3,600 (target 0.5-2) do not move at all; they are properties of the grown arbors (dm and steering), so they need new growth, and the evidence we already have (morph_tests tester numbers, C_samples) says dm 0.1 only reaches reach 351 / ball 5.1, i.e. still outside. Verdict: PARTLY.

## 1 Idea 1, pose-preserving D_synmax per pathway (the one that works)
Validation: the counter at D = 0.035 (5 growths) and 0.05 (2 growths) on the grown arbors of those growths reproduces their real Pyr->Pyr contacts to 0.2-2.0% (ratios 1.002-1.020; p 0.384-0.489 vs 0.384-0.489 real, spp 2.51-3.76 vs 2.47-3.71) and all other pathways to <= 2.1%. So the D threshold behaves exactly like re-growing with another D (same arbors).
Curve (10 E4 models, one common D for all pathways): Pyr->Pyr p = 0.016 (D 0.0005), 0.031 (0.001), 0.058 (0.002), 0.082 (0.003), 0.105 (0.004), 0.204 (0.01), 0.285 (0.0175, the E4 recipe), 0.40 (0.035), 0.57 (0.1); spp_PP 1.03, 1.07, 1.13, 1.21, 1.27, 1.64, 2.05, 2.95, 5.9. Int->Pyr: spp 1.09 (D 0.0005) ... 3.05 (0.0175), 3.83 (0.025), 4.81 (0.035), 6.30 (0.05), p 0.03-0.59.
Recipe on all 10 grown models (D_PP 0.001-0.003, D_IP 0.035-0.05, D_PI = D_II = 0.03): p(PP) 0.031-0.082 in band 10/10; spp_PP 1.07-1.21 (CA3 range 1-2); spp_IP 4.81 mean, min 4.03, >= 4 on 10/10 (at D_IP = 0.03: 8/10, min 3.62). The three target seeds (D 0.003 / 0.035): s33333 p 0.077, spp_PP 1.20, spp_IP 4.86; s55555 0.077, 1.15, 4.03; s77777 0.088, 1.20, 5.52. Reach 122-140 um and axon ball 1,260-5,350: targets missed on 3/3 (as predicted). Dendrite ball 0.8-1.6 in band.
Caveat: D_PP 0.001-0.003 um is a model knob (1-3 nm), not anatomy; the E4 recipe itself uses 0.0175. Per pathway the knobs are independent (C_samples): Pyr D_synmax moves only PP, interneuron D only its own pathways.
Cost: candidate generation 8-9 s per grown model once (Dmax 0.3, 150-180k candidates); each further D setting 23 ms (about 150,000 settings/hour/core). 

## 2 Idea 2, dilution (translate cells outward, arbors rigid)
| a (spread) | density kcells/mm3 | p(PP) E4 D / idea-1 D | spp_PP | spp_IP (min) E4 D | ball axon Pyr / Int (R scaled) |
|---|---|---|---|---|---|
| 1 | 85 | 0.285 / 0.082 | 2.05 | 4.33 (3.62) | 2,981 / 3,601 |
| 1.25 | 55 | 0.209 / 0.055 | 1.70 | 3.30 | 2,334 / 2,994 |
| 1.5 | 38 | 0.163 / 0.041 | 1.63 | 3.10 | 1,421 / 1,994 |
| 2 | 21 | 0.110 / 0.027 | 1.56 | 2.91 (2.64) | 396 / 591 |
| 3 | 9 | 0.055 / 0.013 | 1.51 | 2.72 (2.31) | 19 / 27 |
p falls monotonically and reaches the band at a about 2.2 (E4 D); but Int->Pyr spp falls below 4 for any a >= 1.25 with the E4 D (2.7-3.3), the density drops to 9-55 kcells/mm3 (CA3 mouse pyramidal density is 165,000/mm3, ca3_verified: this goes the wrong way) and reach is untouched. Ball falls with a only because the disc grows (rigid arbors); not in band at a = 3 either. Dilution is therefore worse than idea 1 and offers nothing on reach/ball.

## 3 Idea 3, cluster tiling (7 different grown models on a hexagonal tile, offsets S, true pairwise counts)
| S (um) | contacts within copies | cross-copy contacts | cross share | Pyr->Pyr p over all 812 cells (within only / with cross) |
|---|---|---|---|---|
| 240 | 86,328 | 28,988 | 25% | 0.039 / 0.062 |
| 360 | 86,328 | 6,478 | 7.0% | 0.039 / 0.045 |
| 480 | 86,328 | 2,665 | 3.0% | 0.039 / 0.041 |
Cross-copy contacts < 5% needs S >= about 400 (twice the 240 um disc diameter plus arbor reach). The overall p falls into the band only because N grows 7x while every cell keeps its in-degree (about 26 Pyr inputs): it is 7 weakly coupled modules, not a connected network with p 0.04. Useful only if a larger network with E4 local statistics is wanted (then p scales as 1/number of modules); not a way to change the local connectivity or reach/ball.

## 4 Idea 4, random yaw for a fraction f of cells (3 seeds x 5 draws)
| f | p(PP) | PP contact retention (my model) | spp_PP | spp_IP | axon ball Pyr |
|---|---|---|---|---|---|
| 0 | 0.289 | 1.01 | 1.96 | 4.31 | 2,393 |
| 0.05 | 0.279 | 0.965 (0.946) | 1.94 | 4.22 | 426 |
| 0.1 | 0.271 | 0.918 (0.896) | 1.90 | 4.08 | 302 |
| 0.2 | 0.261 | 0.886 (0.802) | 1.90 | 4.11 | 88 |
| 0.3 | 0.249 | 0.821 (0.719) | 1.85 | 3.93 | 67 |
| 0.5 | 0.215 | 0.661 (0.588) | 1.72 | 3.44 | 24 |
| 1.0 | 0.166 | 0.476 (0.450) | 1.60 | 3.06 | 4 |
Largest f with >= 90% of Pyr->Pyr contacts retained: f* about 0.1-0.15 (0.918 at f 0.1, 0.886 at 0.2). The retention model (1-f)^2 + (1-(1-f)^2) x 0.45 underestimates slightly (error <= 0.1). Rotation alone cannot reach the p band (0.166 at f = 1). The axon ball is hypersensitive (a few cells dominate it): 2,393 -> 302 already at f 0.1, and is only 4-5 at f = 1, still above 2. So "no axon ball" cannot be had through placement without destroying the steering.

## 5 Predictions scored
Idea 1: validation within 10% TRUE (<= 2.0%); D_PP exists on 3/3 TRUE (10/10); spp_PP in [1,2] TRUE (1.07-1.21); spp_IP >= 4 without change: TRUE for 8/10 seeds at D 0.03 (the 3/3 claim holds only with D_IP 0.035); reach/ball unchanged TRUE; full target set not reached TRUE. Idea 2: monotone TRUE; p band for a <= 3 TRUE; spp_IP >= 4 until band FALSE (25% given); ball in [0.5,2] FALSE. Idea 3: cross < 5% at S >= 480 TRUE (3.0%; S 360: 7.0%); p = within/7 + cross TRUE. Idea 4: f* in [0.05, 0.2] TRUE; rotation alone cannot reach the band TRUE. Verdict prior "partly" (80%): TRUE.

## 6 Cheapest recipe ("grow once, then count")
1. Grow ONE network (or 3 for seed noise) with the E4 recipe at the target cell number/volume (116 cells, 25 min-8 h). Keep the NetMorph folder.
2. Extract segments (A_template/extract.py), run candidates() once with Dmax 0.3 (8-9 s).
3. Search D_synmax per pathway by thresholding (23 ms per setting): Pyr->Pyr D 0.001-0.003, interneuron->Pyr D 0.035-0.05 (grown p and spp for each pathway are then known), verify the chosen D with one real growth only if wanted (validation above: <= 2% error). Then program NES with those D's through the existing growth call (D_synmax is an input) or reuse the grown folder.
4. For reach / ball / total length: needs new growths (dm and attraction), searched with the small design from C_samples (6-15 growths). Placement cannot fix them.
Optional: modest dilution/tiling only to change N.

## 7 Not tested / limits
No new growth was run (the dm 0.1/0.2/0.5 arm folders were deleted; their tester numbers only, not re-counted), so any statement on reach/ball under dm is from morph_tests/C_samples tables. D_synmax values of 1-3 nm are a model knob; whether NES / the downstream activity models treat such synapses the same is untested. All numbers are E4 (96 Pyr + 20 Int, disc R 120, 30 um thick, line-379 fix), 10 seeds of one recipe. Spatial density (85 kcells/mm3) is already below CA3 (140-172 kcells/mm3, ca3_verified).
