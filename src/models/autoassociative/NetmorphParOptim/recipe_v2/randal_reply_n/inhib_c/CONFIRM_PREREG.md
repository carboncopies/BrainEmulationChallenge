# CONFIRM_PREREG: confirmatory run of the passing designs (written 2026-11-26, before any new sim)

Frozen as run, no changes. Source of truth: `designs.json`.

## Designs
- I77c and I77k are the SAME parameters (s77777: F(10.45, 2.47), a 0.3, b 0.75, interneuron idx 2,4,5,7,12,15,16,19, no b_nm, no gcap_total). I66d and I66k are the SAME parameters (s66666: F(10.0, 2.3), a 0.8, b 1.0, interneuron idx 0,3,6,7,8,9,11,13,14,15, b_nm 1.0, gcap_total, int_floor). So the 4 passing designs are 2 parameter sets; I run each once on the new key. Names: C77 (= I77c/I77k), C66 (= I66d/I66k), and GABA-off ablations C77x, C66x. The entries were created by a script that asserts equality with the source design except `cuekey` and `gaba`.
- Cue key **M2026c-** (grep shows it was never used). Same event mix as before (1 full, 6 x 75 %, 6 x 50 %, 6 x 25 %, 4 single, 4 unrelated, 2 blank), 9 s spacing, r 1.0, no STD (0 SetSTD calls), same caps and caps checks.
- 4 sims total: C77, C66, C77x, C66x. Own instances k0 (9400) and k1 (9410), <= 4 cores each, one sim at a time per instance. Nothing else is started. Main NES / API and other processes untouched.

## Pass criteria (unchanged, criteria 1-7 of PREREGISTRATION.md)
1. 75 %: >= 5/6 complete (>= 75 % of members within 30 ms) AND end (last pyramidal spike <= 50 ms, none 100-450 ms). 2. 50 %: >= 3/6 the same. 3. 25 % 0/6, single 0/4, unrelated 0/4, blank 0/2 recruiting. 4. Median end of completing events <= 50 ms. 5. GABA-off ablation: >= 80 % of completing events still active at 100-450 ms and completion within +-2 of 12 events of the GABA-on run. 6. Caps hold (pair <= 6.86, member input <= 49.5, no SetSTD). 7. Causal chain in >= 80 % of completing events.
Reported, not required: GABA total per pyramid (s77777 will again exceed 49.5), strict all-member completion.
A design is CONFIRMED only if all 7 hold on key c. The scoring script and verdict code are `analyze_ic.py` as already used (ablation mapping extended to C77/C66).

## Predictions (probability true)
- C1: C77 meets 1-7: 70 %. C66 meets 1-7: 55 % (50 % completion is thin: 5/6 and 4/6 before, one tuned event at 10-11 cells).
- C2: ablation reverberates in >= 80 % of completing events on both: 95 %.
- C3: 50 % cues: C77 >= 3/6: 85 %; C66 >= 3/6: 70 %.
- C4: median end <= 25 ms on both: 90 %.
- C5: 25 %/single/unrelated/blank silent on both: 90 %.
- C6: both confirmed: 40 %.

## Stop rules
No design changes after seeing results. If a load fails, rerun unchanged once. If a design fails it is reported as not confirmed. No further sims.
