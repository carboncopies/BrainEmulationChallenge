# PREREGISTRATION_stdp: LIFtest-style STDP training of two 8-cell patterns on grown E4 models (2026-11-25)

Written after the offline step (`offline_patterns.py` -> `offline_patterns.json/.log`, threshold model only) and before any simulation. Not to be edited after the first sim; changes go to DEVIATIONS.md.

## Question
Randal: the AI should deliver a NetMorph model with enough connectivity and a useful distribution of neuron parameters; patterns get in by STDP training as in LIFtest.py, not by programmed weights. Does LIFtest's own protocol, run on our grown E4 graphs, store two <= 8-cell patterns that complete from 75/50% cues, stay silent for 25% cues, unrelated cues and no input, and stop quickly? Does a per-cell parameter distribution (arm V) change that?

## Setup (fixed)
- Own NES instance: nes-linefix build, API 8600 / NES 8602 (`inst.sh`), patched client (`Neurotransmitter` routing), venv python. Main NES 3156209 / API 1972355 and every other worker's instance untouched. <= 3 sims at once (one job = 2 sequential sims), restart only my instance and only when idle if NES RSS > 10 GB. Every sim deleted in `finally`; V-arm model copies are written only into my instance's model folder and removed after each job.
- Models: s66666, s77777 (grown E4, 96 Pyr + 20 Int). The other 8 grown E4 graphs: offline threshold model only (`offline_patterns.log`). morph_tests2 x3_dm01 / x3_dm09 (s66666): their NES model files were not kept (instance out folders are empty; only `batch_i0_b0/viz/sample_000{0,1}.json` dumps exist), so they cannot be loaded without rebuilding a model; offline only, if at all.
- Patterns (`offline_patterns.json`): PA = two disjoint 8-cell sets allocated where the graph is densest (local search maximising the weakest member's in-pattern ceiling input); PR = two disjoint random 8-cell sets (LIFtest's "any pattern").
- Training sim (`run_stdp.py`, STDP on, Dt 1 ms, precise spike times, as LIFtest defaults): LIFtest schedule exactly (T 80 s; volleys 70 ms apart alternating p0/p1, 4 per pattern per batch; 50% cue batch (the 4 lowest-index cells of each pattern) 100 ms after each training batch; repeat interval 1,320 ms; 60 repeats = 240 training volleys + 240 cue volleys per pattern). PROTO S = all 8 cells forced in the same step (LIFtest). PROTO D = the same, with every training volley repeated 3 ms later (doublet), to test the index-order effect (LIFTEST_NOTES section 2). Grown weights start at 0.2 (NES Netmorph default); STDP parameters are NES's fixed ones.
- Test sim: fresh load of the same model (copy), STDP off, every AMPA pair whose weight moved in training set to its learned weight (AMPA-only route; NMDA/GABA read back unchanged; no designed values), Dt 0.1 ms. Events 3 s apart, shuffled: per pattern full cue x1, LIFtest 50% cue (lowest 4) x1, 75% (6 cells) x4, 50% (4) x4, 25% (2) x4, single cell x2; plus 4 unrelated 4-cell cues (non-pattern cells) and 4 blank windows. Cue cells forced within 1.5 ms (as partial_cue).
- Neuron arms: U = build values (all cells identical). V = per-cell draw for pyramidal cells (`neuron_dist.py`, NEURON_PARAM_DISTRIBUTION.md): Vrest, Vth (+ adaptive-threshold floor = Vth), Rm, Cm, refractory, reset (AFTER, 2-8 mV below Vth), fAHP and sAHP amplitude and decay; means equal to the build values.
- Jobs (12 jobs = 24 sims): {s66666, s77777} x {U-PA-S, U-PR-S, V-PA-S, V-PR-S, U-PA-D, V-PA-D}. A job that fails before the test sim finishes may be rerun once (DEVIATIONS); no other extra sims.

## Measures (test sim, windows from the first cue spike t)
- complete: every non-cue member spikes in [t, t+30 ms]; recruit: >= 1 non-cue member; spurious: >= 1 non-pattern Pyr spike in [t, t+30 ms].
- event length: last Pyr spike in [t, t+2,900 ms) minus t, over completing/recruiting events; Pyr spikes per member in 450 ms.
- silence: blank windows with 0 Pyr spikes; unrelated cues recruiting 0 pattern members.
- weights: pattern pairs forward (lower -> higher index) and backward, mean weight before/after; number of decreases anywhere; pairs with learned conductance > 6.86 nS; cells whose total Pyr->Pyr AMPA input (sum w x G) > 49.5 nS, before and after training.
- training-phase readout (LIFtest's own test, STDP on): fraction of 50% cue events in which >= 1 / all non-cue members fire within 30 ms, first 10 vs last 10 repeats.
- PASS (per model x arm x pattern): 75% cues complete >= 3/4 for both patterns, 25% cues recruit 0/4, unrelated and blank silent, median event length <= 100 ms.

## Offline expectations (threshold model, learned weights at w = 1; it under-predicted completion in partial_cue B/C)
Random patterns (PR): 0 completions in all 10 models for every cue size, both learning modes. Dense (PA), s66666/s77777, 75%-cue completions of 56 subsets at T 16.5 / 13.8 nS: forward-only (LIFtest) 0/1 and 3/4; both directions 7/24 and 9/17; 25% cues 0 everywhere.

## Predictions (confidence)
- P1 (85%): no AMPA weight decreases beyond float noise (<= 0.001) in any training sim; potentiation only.
- P2 (80%): PROTO S: forward PA pattern pairs end at mean weight >= 0.95; backward PA pairs mean weight < 0.5. PROTO D: both directions >= 0.95.
- P3 (85%): PR (random) patterns: 75%-cue completion 0/8 per model in every arm; PASS in no PR condition.
- P4 (65%): U-PA-S: 75%-cue completion <= 2/8 per model.
- P5 (60%): PA-D completes more 75% cues than PA-S (pooled over models and neuron arms, strictly more).
- P6 (80%): 25% cues recruit nothing (0/8 per condition) in every condition.
- P7 (90%): blank windows have 0 Pyr spikes and unrelated cues recruit 0 pattern members in every condition.
- P8 (60%): where 75% cues complete, the median event length is <= 50 ms (no 200-440 ms reverberation with 8-cell patterns).
- P9 (70%): >= 1 learned pattern pair above 6.86 nS in at least one model (STDP saturates at the grown G, no cap); (85%) >= 1 pattern member above 49.5 nS total input after training in each model.
- P10 (60%): V vs U (same model, pattern set, protocol): 75%-cue completion differs by <= 1 of 8 in every comparison.
- P11 (50%): training-phase LIFtest 50% cues: in PA-S, >= 1 non-cue member fires in >= 50% of the last 10 repeats' cue events in at least one model.
- P12 (70%): no condition PASSes.
