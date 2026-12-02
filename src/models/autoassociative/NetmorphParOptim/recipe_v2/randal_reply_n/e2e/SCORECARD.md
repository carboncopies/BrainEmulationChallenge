# E2E scorecard: Randal's pipeline end to end on a NEW CA3-like model, fast path (2026-11-25/26)

Preregistration: `PREREGISTRATION_e2e.md` (written before any growth, not edited). Deviations: `DEVIATIONS_e2e.md` (E1–E4). Progress: `PROGRESS.log`.

All growths use new seeds. The holdout (sample index mod 5 = 4) was never used for fitting or selection.

Constraints kept:
- Build nes-linefix, 7 own nesfarm instances on ports 8700–8764, pinned to 28 CPUs, ≤ 3 growths per instance.
- Main NES 3156209 and API 1972355, and every other instance, untouched.
- No source change, no git, no email, no Drive.

## Short answer
**Does the fast path give a valid systematic procedure? PARTLY. It answers the questions fast and correctly, but it shows that Randal's full target set cannot be grown within the hard limits.**
- **The prediction part held on unseen data.**
  - 50 sampling growths gave per-pathway surrogates at about half a seed SD of error on the holdout (5 of 6 main statistics).
  - All 3 settings picked by the search landed in their target region when grown.
  - The contact counter matched every new growth within 2.7%.
  - Regrowing with the scanned D_synmax reproduced the counter's predictions within 1.2%, on identical arbors.
- **The delivery part did not.**
  - Reach ≥ 390 µm and ball ≤ 2 are out of reach by growth (best grown: 371 µm, ball 7.8).
  - Long interneuron reach needs a low interneuron axon weight W, which cuts Int→Pyr synapses per pair. At the D_synmax hard limit (0.15) these reach only 2.6–3.5, not 4.
  - The realistic network (p 4–12%, reach 350 µm) stores **no** 8-cell STDP memory.
  - The same STDP test on a fresh E4-setting network (p 0.25) reproduces the old result: 75% cues complete for the densest pattern, and the caps are broken.
- **Cost:** 60 completed growths in total, against 700–2,200 per pathway in Randal's plan (2,800–8,800 for four). Active wall time was about 3.7 h; 7.8 h elapsed, including a 4 h idle pause while my session was stopped by a usage limit.

## Scorecard (preregistered claims)
| claim | result | numbers |
|---|---|---|
| **C1a** surrogates near the noise floor (≥ 4/6 statistics with holdout RMSE ≤ 1.25 seed SD) | **HIT** | Holdout / seed SD: p PP 0.54, p IP 0.53, spp PP 0.57, spp IP 0.59, log ball 0.51, reach 1.26. That is 5/6 (40 train, 10 holdout, 6 inputs). |
| **C1b** median holdout ratio in 0.5–1.25 | **HIT** | Median 0.56. |
| **C1c** sensitivity replicates | **HIT** | p PP is driven most by radius (−3.5 SD). spp PP and ball by pyramidal dm (+3.4, +7.6). Reach by interneuron W (−24 SD) and radius (+9). spp IP by W (+4.1). |
| **C1d** SCREEN: days and minneuronseparation inert | **minsep HIT, days MISS** | minsep ≤ 0.5 SD on every statistic. **days is a strong knob**: arbor lengths +7 to +8 SD, Int→Pyr p +2.4, Pyr→Pyr p +2.0 over 20–25 days. C_samples could not see this, because days was never varied there. |
| **C1e** sequential search median ≤ 9 growths and < 0.5× random | **HIT (4 reachable targets)** | Sequential GP: medians 7, 7.5, 9, 9 (p90 12–13, 0 failures). Random: 22–25, with up to 6/30 failing within 60. LHS: 18–41.5. The intersection-of-quintiles target "T1" was empty (reach vs spp_IP conflict), so it is not counted; it is shown in `surrogate.json`. |
| **C1f** ≥ 2/3 real growths of picked settings land in the target region | **HIT, 3/3** | Region (E3): reach ≥ 330, ball ≤ 20, plausible lengths. Grown: reach 367/370/371, ball 7.8/9.3/10.1, lengths in range. The surrogate predicted reach 350–354 (about 15 µm low) and ball 9.7–10.0. |
| **C2** one growth + D_synmax scan: p PP in band and Int→Pyr spp ≥ 4; regrowth within 5%; reach/ball unmet | **PARTLY** | p PP 0.038–0.041 at D_PP 0.005, in band on 3/3. **spp IP ≥ 4: 0/3** (2.61/3.48/2.97 at D_IP 0.15, the hard limit). Regrowth with the scanned D: segment counts identical, every pathway's p and spp within 1.2% of the prediction, 3/3. Reach 347–357 and ball 9.7–12.1 remain unmet, 3/3. |
| **C3** counter reproduces each new growth's contacts within 2.5% on ≥ 90% | **HIT** | 55/57 growths at E4 D (96%) within 2.5% on all 4 pathways; the worst is 2.7%. The 3 regrowths are scored under C2 with their own D. Median 11 s per growth. |
| **C4a** densest 8-cell pattern stored (75% ≥ 3/4, ends ≤ 50 ms, unrelated silent) | **MISS on the pipeline's network; HIT on the E4-setting control (E4)** | Pipeline final (s12345, E4 D): 0/8 75% cues, no recruitment at all; densest set weakest-member input 3.9 nS. E4 control (new seed 45679): pattern 0 complete 4/4 at 75% (median last spike 19 ms) and 4/4 at 50%; pattern 1 0/4; unrelated and blank silent; 1–2 cross-pattern hub cells fire in every event. |
| **C4b** random 8-cell patterns not storable | **HIT** | 0/8 on both networks. |
| **C4c** STDP breaks the pair or input caps | **MISS on the pipeline's network; HIT on the E4 control** | Pipeline: max learned pair 3.9 nS, no cell above 49.5 nS. Control: 10 learned pairs above 6.86 nS (max 15.7), 5 cells above 49.5 nS (max 217). |
| **C4d** realistic-p network: densest pattern does not complete | **HIT** | regrow_s12345 (p PP 0.038): 0/8. Densest set has 14/56 pairs present, weakest-member input 0.98 nS. |
| **C5** CMA-ES timing tuning on a new assembly | **NOT TESTED** | The pipeline's network has no completing assembly to time. `rnt.py` is hard-wired to assembly A17 of s66666/s77777 (`partial_cue/alloc_b.json`) with interneuron ids 96–115, while the new two-region layout puts interneurons at 0–19. Adapting it is over the preregistered 2 h budget. |
| Targets: full set unreachable by growth (85%); reach ≥ 390 with ball ≤ 2 unreachable (75%) | **HIT, HIT** | Surrogate: 0/60,000 points meet all targets. Best predicted reach 371, lowest ball 7.2. No grown network reached either. |
| Targets: with the scan, p and spp become reachable (80%) | **PARTLY** | p yes. spp IP ≥ 4 only on high-W networks, which have short reach (the E4 control: 3.6 at E4 D). The two do not co-occur within the hard limits. |

## What was invalid or not testable
- **Implementation error found and fixed (E1).** `all_interneuron_axons.dm_label/…dm_weight` is silently ignored without `all_interneuron_axons.direction_model=…` (NetMorph `axon_direction_model.cc:786–810`). Swastik's schema resolver also calls these lines DEAD, which is wrong for the fixed spec. The first launch was voided after about 1 min, and W was verified in every NetMorph report afterwards.
- **One NES crash (E2).** i4 died during batch grow_004, which still returned rc 0. The batch was regrown with the same samples and seeds.
- **Selection region (E3).** p and spp were left to the D scan after the surrogate showed the reach↔spp conflict. This was decided before any C1f growth.
- **E4 control (E4)** is an extra growth that was not preregistered. It tests C4 in the setting where the claim was made, because the pipeline's own network cannot test C4a/C4c.
- **No Vm traces.** `run_stdp.py` records spikes only, so the "check Vm" step is a spike raster (`stage6/fig_raster_stdp.png`), not a Vm figure.
- **Two-region layout.** Swastik's architecture puts interneurons at NES ids 0–19, not 96–115. Every downstream tool that assumes pyramidal = 0–95 breaks: recipelib.Dump, stdp_lif analyze, rnt. Copies were adapted here (pyramidal ids read from the dump).

## Cost
| item | count |
|---|---|
| growths completed | **60**: 50 sampling, 3 C1f, 3 final, 3 regrowth with D, 1 E4 control. Plus 3 lost to the NES crash and regrown, and 21 voided after ~1 min (E1). |
| NES sims | 63 growth sims + 10 STDP sims (5 jobs × train + test), all deleted |
| core-hours | 104.7 NES + API CPU-h. About 40 of these are idle burn: 7 instances at ~1.4 cores for the ~4 h pause. Scoring, surrogates and scans used about 1–2 core-h. |
| wall time | 7.8 h elapsed (18:14–02:04), about 3.7 h active. The 50 sampling growths took 1 h 45 min on 21 slots. |
| per growth | 15–30 min contended (116 cells). Tester 9 s, counter 11 s. |
| vs Randal | 700–2,200 growths per pathway (2,800–8,800 for four pathways) vs 60 in total here |

## Files (all in this folder)
- `PREREGISTRATION_e2e.md`, `DEVIATIONS_e2e.md`, `PROGRESS.log`, `SCORECARD.md`
- `stage1/spec_e2e.json`, `stage1/design/`: the sampling spec and design (sample_arch.py on Swastik's `ca3_arch.json`)
- `score.py` → `scores.json`, `scores/<id>/`: tester + counter per growth
- `surrogate.py` → `surrogate.json`; `select_settings.py` → `selection.json`
- `make_jobs.py`; `stage5/dscan.py` → `stage5/dscan.json`
- `stage6/run_stdp_e2e.py`, `patterns_e2e.py`, `analyze_e2e.py`, `stdp_results_*.json`, `fig_raster_stdp.png`
- `farm/`: nesfarm state, job logs, NetMorph outputs and saved models (7.6 GB, kept for reuse); instances are down
