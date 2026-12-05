# RESULTS: STDP encode test (run exactly as PREREG_encode.md + Addendum A; 2026-12-04/05)

14 counted sims, all rc 0, one attempt each, no re-tuning, no changes after seeing recall results (`DEVIATIONS.md`: D1 NMDA cell cap rule for V2T140 cell 92, D2 the 75 % cue is trivially complete, D3 instances/ports; all written before the counted sims). Data: `runs/*/raw_*.json`, `results_enc.json` (from `analyze_enc.py`), logs in `logs/`. Own instances E1/E2/E3 (ports 8200/8205/8210) stopped by verified PID at the end; ports 8200-8214 free. No NES source change, nothing sent or pushed.

## Verdict per net
| net | dose | verdict | mechanism |
|---|---|---|---|
| V2T140 (K30) | 180 (primary), 360, biased control 180 | **MISS** (all three) | Input shortfall. 75 % cues "complete" only by the D2 definition (6/6; uncued members firing 1-5 of 7). 50 % cues 0/6 complete: only 0-5 of 15 uncued members fire (mean 7 %). Median learned member input after the cap 26 nS (primary), 28.6 (2x), 17.1 (control) vs T 41; low-degree members (d 3) cannot exceed ~20 nS. 25 %, single, unrelated, blank all silent. No sustained activity without GABA (0 of 7 completing events active at 100-450 ms), so item 4 fails. |
| G300W (K100) | 190 (primary) | **MISS on the preregistered conjunction, but item 3 passes** | Item 3 PASS: 75 % 6/6, 50 % 5/6, 25 % 0/6 recruit, single 0/4, unrelated 0/4, blank 0/2 (GABA on and off). Items 5 and bias gate pass. Item 4 fails: GABA-on chain 10/12 (83 %, pass) but GABA-off still active at 100-450 ms in 0/12 (need >= 80 %). The learned recurrent excitation completes the memory but cannot sustain it, so the activity ends by itself in ~30 ms with GABA off; the stop is not shown to be causal. Not HIT, not FALLBACK (both need item 4). |
| G300W (K100) | 380 (2x, diagnostic) | **MISS** | All 2497 member pairs saturated. 50 % cue 6/6, but 25 % cue recruits an uncued member in 2/6 events (4/6 silent < 5/6 fallback bound): over-completion leak. Same item 4 failure (0/13 active GABA-off; chain 12/13 on). |

Real completion (uncued members firing, not the trivial 75 % rule, D2), mean fraction of uncued members per event, GABA on / off:
| | 25 % cue | 50 % cue | 75 % cue |
|---|---|---|---|
| V2T140 primary | 0 / 0 | 0.07 / 0.07 | 0.36 / 0.43 |
| G300W primary | 0 / 0 | 0.60 / 0.73 | 0.69 / 1.00 |
| G300W 2x | 0 / 0 | 0.72 / 0.92 | 0.75 / 1.00 |
G300W primary at the 50 % cue: event 2 only 16/50 uncued members fire (the one failed event), others 25-50 of 50.

Bias gate (training sims, learned weight gain forward vs backward): R1 AI = -0.0005 (V2T140 180), 0.0 (V2T140 360), +0.0011 (G300W 190), 0.0 (G300W 380); clean pairs |AI| <= 0.013: **gate passes everywhere**. Biased control (simultaneous volley, V2T140 180): AI +0.796 all pairs, +1.000 clean (forward 0.0055 per volley, backward 0.0006). No weight decreases in any training sim (dec 0).

Caps (test sims, post-transfer, read-back audited): 0 pairs over 6.86 nS combined and 0 cells over 49.5 nS in all 8 tests; 0 read-back mismatches. Transfer cut: V2T140 26-30 pairs trimmed (max cut 12.2 nS), 6-9 cells scaled (sum learned AMPA 1067 to 476 nS primary); G300W 0 pairs trimmed, 23-26 cells scaled (sum 3123 to 2093 nS primary). Training-sim exceedances are an NES limitation and were reported, not a fail.

Training stats: spikes outside the member set 1.5k-4.8k per sim and extra member spikes 0.55k-3.0k (these add real, order-dependent learning); Pyr->Int AMPA drifted in 92-1040 pairs per sim (95-100 % of the moved pairs by > 10 %); the test sim reprograms Pyr->Int, GABA and NMDA to the frozen design (disclosed in PREREG section 4).

## Prediction scoring (section 9 + Addendum A updates)
- P1 bias gate in all R1 trainings: HIT.
- P2 control AI > 0.9 and control 75 % complete <= 2/6: AI HIT on clean pairs (1.000), MISS on all pairs (0.796); the 75 % leg MISS (6/6, trivial by D2). The 50 % cue was 0/6 in the control and in R1 on V2T140, so bias did not cost recall there; the net is input-limited.
- P3 V2T140 75 % >= 5/6 (15 % after Addendum A): nominal HIT (6/6), trivial by D2; real completion fails.
- P4 G300W 75 % >= 5/6 (30 %): HIT (6/6, trivial); 50 % >= 3/6 (10 %): **HIT (5/6), a surprise**.
- P5 G300W primary 25 % cue recruits >= 1 event: MISS (0/6). (Secondary: 2/6.)
- P6 chain >= 80 %: HIT (G300W 10/12, V2T140 7/7); GABA-off >= 80 % still active: MISS (0 %).
- P7 transfer trims >= 1 pair over 6.86 in each net: MISS for G300W (0), HIT for V2T140; >= 1 cell over 49.5: HIT both; zero violations after trimming: HIT.
- P8 Pyr->Int AMPA moves > 10 % in at least one pair: HIT.
- P9 2x dose leaks more: HIT for G300W (2/6 vs 0/6), tie for V2T140 (0 and 0).
- P10 goal hit by STDP (5 %): MISS (item 4). Fallback (12 %): MISS.
- P11 no weight decrease: HIT.
- Addendum A: "input shortfall on 50 % cues is the expected failure mechanism": confirmed for V2T140, not for G300W (which recalls despite median saturated input 23.5 nS below T 31).

## Figures
`fig1_uncued_completion.png` (uncued-member firing vs cue size, GABA on/off), `fig2_member_input.png` (median member input before/after cap vs T design), `fig3_fwd_bwd.png` (forward vs backward gain per training sim, including the biased control). Made by `make_figs.py`.

## Honest limits
Forced-spike training, not an environmental stimulus; one memory per net; near-zero start; Pyr->Int/GABA/NMDA reprogrammed at test; deterministic simulator gives one trial per cue set (rates over six cue subsets, not repeated trials). The 75 % leg of item 3 is satisfied by definition (D2). The G300W result shows STDP-learned member weights can complete a 50 % cue and keep 25 % cues silent; what is missing is self-sustained activity without GABA, so the inhibitory stop is not demonstrably what ends the event.
