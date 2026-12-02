# score_goal: inhib_c_C66 (C66)

Assumptions named: Q1,Q2,Q4,Q5

**Verdict: NOT EVALUABLE FOR A HIT (legacy network or missing GABA-off file); items {'item1': None, 'item2': None, 'item3': True, 'item4': True, 'item5': True}**

- item1: {"ok": null, "note": "legacy inhib_c network (E4 arbors), not evaluated"}
- item2: {"verdict": null, "note": "legacy network: no connectome dump"}
- item3: {"p75_complete_end": "6/6", "p50_complete_end": "6/6", "full_complete_end": "1/1", "recruit": {"p25": "0/6", "p1": "0/4", "unrel": "0/4"}, "strict_zero_spike": {"p25": "0/6", "p1": "0/4", "unrel": "0/4"}, "blank_pyr_spikes": "0/2", "strict_all_member_completion": "7/13", "completing_events": 13, "median_last_spike_ms": 9.140625, "max_last_spike_ms": 11.33984375, "pre_onset_pyr_spikes_total": 0, "confirm_sized": true, "ok": true, "ok_strict_zero": true}
- item4: {"gaba_on_chain": "13/13", "gaba_on_completing_still_active_100plus": "0/13", "first_interneuron_spike_median_ms": 3.546875, "gaba_off_completing_events": 13, "gaba_off_still_active_100_450": "13/13", "gaba_off_p75_p50_complete": "6/6, 6/6", "ok": true, "gaba_off_ok": true, "gaba_on_chain_ok": true}
- item5: {"setstd_count": 0, "note": "legacy raw: caps from W2-style flags, no connectome dump, so not a full per-cell audit", "max_pair_pyr": 2.3, "max_pair_gaba": 6.86, "max_member_input_pyr": 49.50000000100003, "members_over_cap": 0, "interneuron_excitatory_totals": {"int96": 49.5, "int99": 10.39, "int102": 49.5, "int103": 49.5, "int104": 49.5, "int105": 6.86, "int107": 20.58, "int109": 6.66, "int110": 27.64, "int111": 7.25}, "n_ints_over": [], "program_mismatch": {"ampa": 0, "gaba": 0}, "ok": true}
- W2 NES read-back (W2, not independent): null

completion = >= 75 % of members; 2 of 17 members fire within 30 ms in < 25 % of events where they are not cued (ids 28,57)

