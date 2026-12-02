# Preregistration: scale_a bigger growth (written BEFORE any growth; no growth has been started)

Written 2026-11-26. Basis: offline generator in this folder (validated at N=96 only). Everything below is **estimated** (model), not measured.

## The growth
ONE growth, seed new (e.g. 56789), config = e2e "regrow" settings (E4 growth parameters + D_synmax PP 0.005, IP 0.15, PI as in e2e/stage5 scan), geometry R=200 µm, T=50 µm (the largest the hard limits allow), **288 pyramidal + 72 interneurons** (360 cells). Needs `pyramidal` max raised 128 -> 300 in a COPY of bio_ranges (as morph_tests2 did, Randal's allowance relayed 2026-11-25). **Requires John's/Randal's OK for this folder before use.**

## Predictions (point, 80% interval)
| quantity | prediction | 80% interval | basis |
|---|---|---|---|
| Pyr->Pyr p | 0.035 | 0.025-0.05 | e2e regrow 0.038-0.043 at 96 cells; p set by volume (morph_tests2); estimate |
| synapses per connected pair (PP) | 1.05 | 1.02-1.10 | 60 growths: spp rises with p, no low-p/high-spp growth exists; estimate |
| mean Pyr in-degree | 10 | 7-14 | p x 287 |
| best 8-cell set: pairs present | 24 of 56 | 20-29 | generator S2 (N=200: 22, N=400: 24), +-2.5 draw SD |
| best 8-cell set: weakest-member input | 2.0-2.9 nS (median 2.94) | 1.96-3.92 | same; values are multiples of 0.98 nS |
| best 6-cell set: pairs present | 15 of 30 | 13-18 | generator |
| best 6-cell set: weakest-member input | 2.0 nS | 0.98-2.94 | generator |
| criterion met (8-cell: >=52 pairs AND >=13.7 nS; 6-cell: >=28 pairs AND >=13.7 nS) | **NO, both** | P(met) < 2% | |
| relaxed criterion (>=9.8 nS, >=47 pairs) | NO | P < 2% | |
| STDP 8-cell memory would store (not run unless confirmed) | NO | P(store) ~5% | |
| growth wall time | ~9 h under farm load | 5-12 h | 0.106 N^2.14 s fit, N=360; morph_tests2 x3 (348 cells) 7.7 h; estimate |
| NES RSS | ~3 GB | 2-4 GB | morph_tests2 peak 7.3 GB / 3 growths; estimate |

## What would falsify the model
- Best-8 pairs >= 32/56 or weakest input >= 5.9 nS at p <= 0.05 -> the generator underestimates clustering at larger N.
- p outside 0.025-0.05 -> the p-versus-volume scaling used here is wrong (best-set numbers then shift with p, see README sensitivity).
