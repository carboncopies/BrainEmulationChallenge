# WEIGHTS_PREREG: weights-only recall test (written 2026-11-26 BEFORE any sim; not edited afterwards)

Question: with the grown topology left alone, do designed member-pair weights (<= 6.86 nS per pair, <= 49.5 nS per cell) let a 6- or 8-cell set complete from partial cues on realistic-p graphs, and what member in-degree is the minimum that works?

## Models (existing saved NES models, e2e farm; no growth)
regrow_s12345/s23456/s34567 (p 0.038-0.043), c1f_r1/r2/r3 (p 0.105-0.122), final_s12345/s23456/s34567 (p 0.118-0.135), e4ctrl_s45679 (p 0.245, dm 0.9, positive control).
**Limitation (stated up front):** only these 10 NES models were saved. The dm-high growths at p <= 0.10 exist only as offline D-scans of NetMorph output, not as NES models, so "the best dm-high growth at realistic p" cannot be tested here; e4ctrl at its native p 0.245 stands in for the hub-rich case.

## Sets (offline, `w1/pick_sets.py`, `w1/sets.json`)
For each model, per K in {8, 6}: two disjoint sets chosen by max-min in-pattern in-degree on the pair graph (then pairs present). Min member in-degree d: regrow 1; c1f/final 2-3; e4ctrl 4-6. One sim per (model, K) with the 2 sets as patterns: 20 sims.

## Programming rule
Only AMPA pair conductances of present member->member pairs are set (API BatchSetPrePostStrength, as in e2e stage 6 test sim; NMDA/GABA untouched; the API zeroes NMDA on programmed pairs). c_ij = 6.86 nS (the pair cap) for every present member pair; if a member's total input (in-pattern programmed + 0.2 x grown g from all other pyramidal cells, the e2e background) would exceed 49.5 nS, that member's programmed inputs are scaled down proportionally to land on 49.5. All other pairs keep the e2e background (0.2 x g_peak_sum); Pyr->Int and inhibition unchanged. STDP off. No other tuning, no second attempt per set.

## Recall protocol (from e2e/stage6 test_events, cue timing 1.5 ms linear ramp, events 3 s apart, Dt 0.1 ms)
Per pattern: full cue; 75% cue (K=8: 6 of 8; K=6: 5 of 6, the nearest subset to 75%), 4 random subsets each; 50% cue (4 of 8 / 3 of 6) x4; 25% (2 of 8 / 2 of 6... K=6: 2) x4; 1-cell x2; plus 4 unrelated 4-cell cues (non-member pyramidal) and 4 blank events. Scoring = analyze_e2e definitions: complete = every non-cue member fires within 30 ms of the first cue spike; last spike = last pyramidal spike within 2.9 s.

## Pass criterion (same as E4, per set)
75% cues complete >= 3 of 4; completing events end (last pyramidal spike) <= 50 ms; unrelated and blank events silent (no pyramidal spikes after the cued cells). Also reported, not part of the criterion: 50% cues (complete / 4), 25% recruitment, spurious non-member spikes, learned-cap check (max member input).
"Minimum member in-degree that works" = the smallest min in-degree d among passing sets (per K), with the pass/fail pattern across d.

## Predictions (all estimated; confidence in %)
- regrow (d = 1): 0 of 12 sets pass (95%). No set recruits more than a cell or two.
- c1f / final (d 2-3): K=8 sets pass: d = 3 sets 25%, d = 2 sets 8%; K=6: d = 3 35%, d = 2 12%. Expected passes among the 18 sets at p ~0.12: 2 (0-5).
- e4ctrl (d 6/4 for K=8, 5/4 for K=6): K=8 d=6 passes 75%, d=4 50%; K=6 d=5 65%, d=4 40%. Main failure mode (25%): ignition, i.e. blank/unrelated not silent or non-member recruitment, because every pair sits at the cap.
- Minimum working in-degree at the 75% rule: 4 (80% interval 3-5) for K=8, 3 (2-4) for K=6. Reasoning: with 2 cues missing a cell with in-degree d keeps (d-2) cued inputs of 6.86 nS, needing >= 13.7 nS (d >= 4); K=6 with 1 missing needs d >= 3.
- 50% cues: complete >= 3/4 only on e4ctrl d >= 5 sets (35%); nowhere else (90%).
- Verdict if my predictions hold: weights alone rescue the p ~0.12 graphs only marginally and not the p ~0.04 graphs; the route needs min in-degree >= 4, i.e. p >~ 0.15-0.25 at 96 cells.

## Resources / rules
One own nesfarm instance (nes-linefix build, stdp_lif/inst.sh pattern) on ports 8800-8804, `taskset` to <= 8 cores, models symlinked read-only from the e2e farm, sims deleted after each run, instance stopped at the end. Main NES 3156209 / API 1972355, ports 7999-8001 and days_b's 8700-8762 untouched.

## Deviation log (added after the first sim, e4ctrl K=8; main arm otherwise unchanged)
- D1: e4ctrl hubs have grown background input (0.2 x g, all pyramidal inputs) up to 116 nS, above the 49.5 nS cell cap on its own. The preregistered scaling rule therefore programmed 0 nS onto members 67 and 91 (and 1.8-5.6 nS onto others), so those sets cannot complete by construction. The main arm is kept as preregistered for all 20 sims. A second arm "prog-cap" (cap applied to the programmed in-pattern input only, <= 49.5 nS, background not counted) will be run after the main arm on the sets where the rule zeroed any member. It is a deviation and labelled so.
