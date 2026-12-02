# DEVIATIONS_B (PREREGISTRATION_B.md is unedited)

1. **Post-hoc strict criterion (added while the 30 tuning runs were in progress; primary scoring unchanged).**
   - The preregistered `dur` objective is a median over completing events, so one event can still run away. decomp_s77777_2 "succeeded" after 5 evaluations with median duration 16 ms but one event lasting 270 ms (dur_max is report-only in targets.json).
   - The analysis therefore also reports a STRICT success, defined post hoc and labelled as such: preregistered success AND every completing event (p75 + full) ≤ 150 ms. It is computed from each run's evaluation log (runs/*.jsonl), so no extra simulation is needed.
   - Primary scoring (P1–P3) uses the preregistered criterion only.

2. **Exploratory method `decomp2` (post hoc, not preregistered).**
   - **Why:** after the 30 runs, the sensitivity matrices (sens_*.json) showed that the preregistered blocks put the strongest duration knobs (Rm, Vth) in the recruitment block. That block's objectives already passed at the default, so the decomposed tuner never moved them.
   - **What `decomp2` does:** it uses blocks derived from the measured sensitivity. Block G (gain + slow: Vth, Rm, sAHP g, fAHP, GABA f, GABA decay) covers lat_pyr, dur, spk, burst, isi, complete and silent. Block I (w_pi, GABA delay) covers lat_int. Block R (sAHP decay) covers recovery.
   - **Runs:** 5 seeds × 2 assemblies, budget 400, 3 at a time while the NES verification ran.
   - **Scoring:** reported separately; it does not change P1–P3.

3. **Stress-calibrated re-tuning (post hoc, after the NES verification).**
   - **What NES showed:** the rnt-tuned candidates failed in NES (4 of 5 ran 300–430 ms). The cause is a systematic bias of rnt toward ending events: NES members keep firing 10–50 ms after onset while rnt repolarizes, and the validation already showed rnt durations 10–25% short.
   - **What stress fixes:** scaling member->member AMPA/NMDA by 1.15 in rnt (pair caps kept; `BT_STRESS`, `tune.simulate(stress=)`) reproduced the NES outcome category of 5 of 6 verified candidates (stress 1.0: 1 of 6; stress 1.3 overshoots, C2 then reverberates).
   - **The re-tune:** method `cmaS` = the same CMA-ES at stress 1.15, 5 seeds × 2 assemblies, budget 400. Its best candidates go to a second, small NES round as an out-of-sample test of the calibrated pipeline. All of this is exploratory and does not rescore P1–P7.

4. **Robust (two-level) re-tuning (post hoc, after NES round 2).**
   - **What round 2 showed:** the stress-1.15 candidates ended events in NES (6–7 ms) but overshot (one 75% cue failed, 50% lost). Their NES outcome matched UNSTRESSED rnt, so rnt's bias acts near the reverberation boundary only.
   - **The method:** `cmaR` = CMA-ES whose loss is the worse of the losses at stress 1.0 and 1.15. Each candidate costs 2 rnt sims, counted as 2 evaluations.
   - **Runs:** s77777, seeds 1–3, budget 300 evaluations. The best 2 go to NES round 3 (2 sims). Exploratory.
