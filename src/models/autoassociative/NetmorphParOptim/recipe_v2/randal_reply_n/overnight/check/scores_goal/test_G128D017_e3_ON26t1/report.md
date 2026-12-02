# score_goal: G128_D017 (test_G128D017_e3_ON26t1)

Assumptions named: Q1,Q2,Q4,Q5

**Verdict: NOT EVALUABLE FOR A HIT (legacy network or missing GABA-off file); items {'item1': False, 'item2': 'fallback', 'item3': False, 'item4': None, 'item5': True}**

- item1: {"length": 51256.94594180054, "reach": 362.5871489869753, "ball": 8.890436192569677, "source": "tester", "ok": false, "ball_le_2": false}
- item2: {"p": 0.13004429133858267, "n_pyr": 128, "verdict": "fallback"}
- item3: {"p75_complete_end": "4/4", "p50_complete_end": "2/4", "full_complete_end": "0/0", "recruit": {"p25": "0/4", "p1": "0/0", "unrel": "0/2"}, "strict_zero_spike": {"p25": "0/4", "p1": "0/0", "unrel": "0/2"}, "blank_pyr_spikes": "0/2", "strict_all_member_completion": "0/8", "completing_events": 6, "median_last_spike_ms": 5.82373046875, "max_last_spike_ms": 11.661920547485352, "pre_onset_pyr_spikes_total": 0, "confirm_sized": false, "ok": false, "ok_strict_zero": false}
- item4: {"gaba_on_chain": "5/6", "gaba_on_completing_still_active_100plus": "0/6", "first_interneuron_spike_median_ms": 5.0029296875, "ok": null, "gaba_off_ok": null, "gaba_on_chain_ok": true}
- item5: {"setstd_count": 0, "pair_max_effective": {"AMPA": 6.8333, "GABA": 6.86, "NMDA": 1.65}, "programmed_pair_max": {"AMPA": 6.8333, "GABA": 6.86, "NMDA": 1.65}, "n_programmed": {"AMPA": 2163, "GABA": 2976, "NMDA": 340}, "n_cells": 155, "cells_over_49_5_programmed": [], "cells_over_49_5_asbuilt_only": [[0, "interneuron", 171.5], [1, "interneuron", 67.62], [12, "interneuron", 74.87], [19, "interneuron", 52.53], [25, "interneuron", 136.61], [100, "pyramidal", 51.57], [151, "pyramidal", 52.02]], "max_excess_over_49_5_nS": 0.0013, "n_cells_strictly_over_49_5": 23, "tolerance_nS": 0.05, "n_over_by_type": {"pyramidal": 0, "interneuron": 0}, "max_exc_total": {"pyramidal": 49.5, "interneuron": 49.5}, "gaba_total_per_pyramid_median_max": [61.7, 148.1], "mismatch_vs_w2_record": [], "growth_limits": {"radius": 200, "thickness": 50, "pyramidal": 128, "D_PP": 0.017, "D_PI": 0.03, "D_IP": 0.15, "D_II": 0.03, "ok": true}, "ok": true, "parts": {"cells_ok": true, "pairs_ok": true, "setstd_zero": true, "readback_zero_mismatch_w2": true}}
- W2 NES read-back (W2, not independent): {"n_ampa": 2163, "n_nmda": 340, "n_gaba": 2976, "ampa_mismatch": 0, "nmda_mismatch": 0, "gaba_mismatch": 0, "bg_changed": 0, "gaba_mismatch_examples": [], "max_total_interneuron": 49.5, "max_total_pyramid": 49.5, "n_cells_over_49p5": 0}

completion = >= 75 % of members; 9 of 30 members fire within 30 ms in < 25 % of events where they are not cued (ids 27,33,65,69,100,117,120,137,151)

- memory graph (independent, from the connectome dump): {"d_min": 6, "n_members_d_lt6": 0, "d_mean": 11.966666666666667, "p20_d": 8}
