# score_goal: V2T140 (V2T140_c2)

Assumptions named: Q1,Q2,Q4,Q5

**Verdict: FALLBACK HIT**

- item1: {"length": 51494.193252236444, "reach": 383.2582505130683, "ball": 7.770863595701335, "source": "tester", "ok": true, "ball_le_2": false}
- item2: {"p": 0.14087106299212598, "n_pyr": 128, "verdict": "fallback"}
- item3: {"p75_complete_end": "6/6", "p50_complete_end": "5/6", "full_complete_end": "1/1", "recruit": {"p25": "0/6", "p1": "0/4", "unrel": "0/4"}, "strict_zero_spike": {"p25": "0/6", "p1": "0/4", "unrel": "0/4"}, "blank_pyr_spikes": "0/2", "strict_all_member_completion": "1/13", "completing_events": 12, "median_last_spike_ms": 10.70654296875, "max_last_spike_ms": 15.0322265625, "pre_onset_pyr_spikes_total": 0, "confirm_sized": true, "ok": true, "ok_strict_zero": true}
- item4: {"gaba_on_chain": "12/12", "gaba_on_completing_still_active_100plus": "0/12", "first_interneuron_spike_median_ms": 5.0244140625, "gaba_off_completing_events": 12, "gaba_off_still_active_100_450": "12/12", "gaba_off_p75_p50_complete": "6/6, 5/6", "ok": true, "gaba_off_ok": true, "gaba_on_chain_ok": true}
- item5: {"setstd_count": 0, "pair_max_effective": {"AMPA": 6.31, "GABA": 6.86, "NMDA": 1.9244}, "programmed_pair_max": {"AMPA": 6.31, "GABA": 6.86, "NMDA": 1.9244}, "n_programmed": {"AMPA": 2167, "GABA": 2850, "NMDA": 1762}, "n_cells": 155, "cells_over_49_5_programmed": [], "cells_over_49_5_asbuilt_only": [[12, "interneuron", 56.64], [24, "interneuron", 73.11], [30, "pyramidal", 74.21], [44, "pyramidal", 118.42], [48, "pyramidal", 111.4], [92, "pyramidal", 328.42], [104, "pyramidal", 73.47], [115, "pyramidal", 53.16], [148, "pyramidal", 114.18]], "max_excess_over_49_5_nS": 0.0024, "n_cells_strictly_over_49_5": 15, "tolerance_nS": 0.05, "n_over_by_type": {"pyramidal": 0, "interneuron": 0}, "max_exc_total": {"pyramidal": 49.5, "interneuron": 49.5}, "gaba_total_per_pyramid_median_max": [59.1, 181.9], "mismatch_vs_w2_record": [["member 58", 37.34, 40.09], ["member 88", 45.81, 49.5], ["member 102", 32.23, 34.43], ["member 118", 22.11, 24.31], ["member 123", 45.81, 49.5]], "growth_limits": {"radius": 200, "thickness": 50, "pyramidal": 128, "D_PP": 0.028, "D_PI": 0.03, "D_IP": 0.15, "D_II": 0.03, "ok": true}, "ok": true, "parts": {"cells_ok": true, "pairs_ok": true, "setstd_zero": true, "readback_zero_mismatch_w2": true}}
- W2 NES read-back (W2, not independent): {"n_ampa": 2167, "n_nmda": 1762, "n_gaba": 2850, "ampa_mismatch": 0, "nmda_mismatch": 0, "gaba_mismatch": 0, "bg_changed": 0, "gaba_mismatch_examples": [], "max_total_interneuron": 49.5, "max_total_pyramid": 49.5, "max_pair_ampa_plus_nmda": 6.86, "n_pairs_combined_over_6p86": 0, "n_cells_over_49p5": 0}

completion = >= 75 % of members; 9 of 30 members fire within 30 ms in < 25 % of events where they are not cued (ids 58,66,88,101,102,118,122,123,137)

- memory graph (independent, from the connectome dump): {"d_min": 3, "n_members_d_lt6": 3, "d_mean": 15.0, "p20_d": 7}
