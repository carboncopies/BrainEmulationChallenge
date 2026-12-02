# PREREG_grow (W1, scale-a). Written BEFORE any growth of this plan. Timestamp: see `date` line below.
Written: 2026-11-26 23:16 PT (file mtime is the record). Source: OVERNIGHT_PLAN.md sections 1, 2, 6; assumptions Q1-Q5 (ASSUMPTIONS_2026-11-26.md, assumed answers, not Randal's). Results depending on them are "under Q1, Q2, Q4, Q5".

## Growth recipe (copy of plan section 1; frozen)
Base: K40 config (scale_a/k40/plan_grow.json), build nes-linefix, region layout In (pyramidal) + In_int (interneurons), generator `overnight/grow/gen_mt2_p1000.py` (copy of morph_tests2/gen_autonm_labels_mt2.py with HARD_LIMITS In.pyramidal max 1000; the copy asserts and prints that it is active) and `overnight/grow/bio_ranges_Q1.json` (copy, pyramidal max 1000; Q1). sample_arch `--limits reject --bio-ranges` on the copy.
| key | value |
|---|---|
| pyramidal / interneuron | G300 300/63; G128 128/27; G500 500/104 (stretch). Ratio 0.21 as before (Q1) |
| shape.radius / thickness | 200 / 50 (hard maxima) |
| days / minneuronseparation | 22 / 15 |
| pyramidal dm.weight | 1.0 |
| interneuron axon | dm_label axondm, axondm.direction_model cell_attraction, direction_model segment_history_tension, axondm.dm_weight (W) 0.1078 |
| interneuron axon B_inf / tau / E | 37.165 / 795,517 / 0.5674 (s0009 exactly). G300b: B_inf 33.0, rest same |
| D_synmax PI / IP / II | 0.03 / 0.15 / 0.03 |
| D_synmax PP (twins, same seed) | G300 0.009 / 0.015 / 0.024 (E: p ~0.06 / 0.09 / 0.13); G128 0.0125 / 0.017 / 0.028 (~0.08 / 0.10 / 0.15); G500 0.012 / 0.018 (~0.075 / 0.10); G300b 0.015 |
Jobs: g0 G300 x3 seed 63001; g1 G300b x1 seed 63002; g2 G128 x3 seed 63101; g3 G500 x2 seed 63201 (stretch, may not finish by morning). savemodels true. One nesfarm tag per instance (ovg0-3), ports 9100/9110/9120/9130, CPUs 16-31, <= 16 cores, <= 50 GB. Twins are separate jobs with the same seed and different D (identical arbors expected; p per twin is measured on the model, not assumed).
D prediction (E, plan section 1): K40 p(D) at R183/T38 scaled x0.67 for R200/T50, +-40 %.

## Memory choice rule (plan section 2; frozen)
On the Pyr->Pyr contact graph of the exact NES model that will be simulated: for K in {30,40,50,60,80,100} maximise min member in-degree d_min (tie: mean d, then fewest out-hub members) by local search (k40_pick/capacity objective, NO cap on d), >= 200 restarts, seed recorded. **K* = largest K with d_min >= 8; else the K with the highest d_min (larger K on ties).** If d_min < 6 at every K: report and move down. One memory per network. Non-members with >= 0.25 K member inputs listed as hub hazards, not excluded.

## Item 1-2 criteria applied to each growth card (plan section 6)
Item 1: network mean interneuron axon length in [21,000, 59,000] um AND mean per-interneuron axon reach_max >= 380 um (days_b tester definitions). Ball <= 2 reported. Item 2: Pyr->Pyr p in [0.02, 0.10] full; (0.10, 0.15] fallback.

## Predictions (E, before any run; copied from the plan)
G128 finishes by 02:00: 75 %. G300 by 05:00: 50 %, by 07:30: 80 %. G500 by 07:30: 5 %. A twin lands in [0.06, 0.10]: 75 % (G300), 70 % (G128). Item 1 holds on G300: 70 %; on G300 or G300b: 85 %. Searched set d_min >= 8: G300 at p ~0.09 K 40-60: 60 %; G128 at p ~0.10: 25 %; at p ~0.15: 65 %.
## Dry run (allowed before this prereg's growths; no scored data)
A 16+16-cell growth (16+4 is below the interneuron hard minimum 16) with the s0009 lines + R200/T50 on a separate tag (ovgdry, port 9140) only to check that the report echoes B_inf/tau/E/W.

## ADDENDUM A (2026-11-27 00:09 PT; OVERNIGHT_PLAN ADDENDUM 2; before any G300/G300-R/V result)
- Labelling fact: G128_D0125 unrounded Pyr->Pyr p = 0.10033 (4 decimals 0.1003) > 0.10, so it is **FALLBACK**, not full.
- (a) G300-b (seed 63002, job G300b_D015 on tag ovg1) is stopped by verified PID (its runner and job group) and replaced by **G300-R**: 300+63, R200/T50, days 22, minsep 15, dm 1.0, D PI/IP/II 0.03/0.15/0.03, seed 63003, twins D_PP 0.009 / 0.012, interneuron axon B_inf 33.0, tau 6.0e5, E 0.50, W 0.10. W 0.10 check: inside the e2e W range [0.1, 1.0] and equal to the hard minimum of dm.weight 0.1 in bio_ranges (no separate interneuron-W limit); used as specified, no fallback to 0.1078 needed.
- (a2) Diagnostic V1-V3 on tag ovg2 (g2, freed): 128+27, R200/T50, D_PP 0.017, D others as above, seeds 63111-63113: V1 = G300-R axon (B 33, tau 6.0e5, E 0.50, W 0.10); V2 = s0009 axon with W 0.10; V3 = s0009 axon with pyramidal dm 0.13.
- DEVIATION V3: the generator sends the sheet parameter dm.weight with "%.1f" (sample_arch.py line 180), so 0.13 becomes 0.1. V3 therefore runs with pyramidal dm 0.1 (the hard minimum), a stronger version of the same hypothesis test (weaker pyramid pull); it is labelled V3(dm 0.1), not 0.13.
- Predictions (E, from the plan): P(item 1 at G300-R) ~30 %. Reach at 155-cell crowding: V1 ~378 +- 10; V2 ~367; V3 unknown (hypothesis: lower dm raises reach). P(any V passes item 1 (reach >= 380, length 21,000-59,000)) ~35 %.

## ADDENDUM B (2026-11-27 01:05 PT; OVERNIGHT_PLAN ADDENDUM 4; before launches)
- (c) G500 (runner pid 2127800, tag ovg3) and (a) G300-R (runner pid 2222954, tag ovg1) stopped by verified PID (command lines checked). G300 (tag ovg0) kept.
- (a) G300-W: 300+63, R200/T50, days 22, minsep 15, dm 1.0, s0009 axon B_inf 37.165, tau 795,517, E 0.5674, **W 0.10**, D PI/IP/II 0.03/0.15/0.03, seed 63004, twins D_PP 0.010 / 0.013. Prediction (plan): p ~0.08 / ~0.10; P(item 1) ~45 %.
- (b) V2 twins: same seed 63112 and V2 setting (128+27, s0009 axon, W 0.10, dm 1.0, D others as V2), D_PP from V2's own offline D scan for p = 0.090 and 0.097. Check: reach_max 383 / length 51,494 reproduce exactly (tester mean values) - if not, the arbors are not identical and item 1 is re-evaluated per twin.
- Memory search (section 2 rule, 200 restarts, seed 20261127) on V2 (p 0.1043) and each twin; report d_min by K and p to 4 decimals. Note: V2's first search (before this addendum) gave d_min 0-1 at every K (mean d ~12).
- V2 twins D_PP from V2's own fine offline scan (cards/V2_finescan.json, counter p) corrected by the model/counter ratio 0.1043/0.1056 = 0.988 seen at V2's grown D 0.017: D_PP 0.0141 (scan p 0.0911, expected NES ~0.090) and 0.0156 (scan 0.0984, expected ~0.097). Launched 01:1x PT on tag ovg2 as V2T090 / V2T097.
- 01:12 PT FIX (mem_search v2): the first objective sum_j min(d_j,10) does not protect the weakest member (V2: d_min 0-1 with mean d ~12). Replaced by sum_j log(1+min(d_j,10)) (concave), same 200 restarts, same ranking by (d_min, mean d, -hubs). Old V2 files kept in memories/old_sum_min/. G128_D0125/D017 memories already handed to W2 are not overwritten (re-searches use --suffix _v2).

## ADDENDUM C (2026-11-27 01:13 PT; OVERNIGHT_PLAN ADDENDUM 5)
- DEVIATION (logged): my memory search (mem_search.py v1 and v2) optimised sum_j min(d_j,10) and then sum_j log(1+min(d_j,10)), proxies for the preregistered objective of section 2 "maximise d_min, no cap, tie-break mean d, >= 200 restarts, seed recorded". Not the preregistered objective. W3 runs lib.best_set (maximise d_min) as the primary search; W1 now adds a cross-check with the preregistered objective (mem_search_dmin.py: lexicographic, d_min first then mean d, no cap on d, 200 restarts, seed 20261127) on V2 and the twins. Both objectives are reported by K with the 20th-percentile member d (diagnostic only; the choice rule stays d_min).
- (3) Two more V2 twins, same seed 63112 and arbors: D_PP from V2's own D scan (cards/V2_finescan2.json) with the 0.988 model/counter correction: **D_PP 0.0280 (scan p 0.1415, expected NES ~0.140)** and **0.0320 (scan p 0.1516, expected ~0.150)**, names V2T140 / V2T150, tag ovg3 (re-upped, port 9130). Both fallback band (Q2).
- 01:25 PT ADDENDUM 6: W1 cross-check also with the p20 objective (mem_search_p20.py: maximise d at rank ceil(0.2K) from the bottom, tie-break d_min then mean d, no cap, 200 restarts, seed 20261127; reports n(d<6)); runs on V2 (done) and the twins after the d_min searches.
- 01:58 PT V2T090 check: config/seed identical to V2T097 apart from D_PP, arbors nonetheless differ (see CARDS.md); treated as an independent V2-family draw, not a twin.
