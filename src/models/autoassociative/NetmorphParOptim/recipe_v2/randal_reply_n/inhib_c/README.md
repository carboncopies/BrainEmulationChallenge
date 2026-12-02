# inhib_c: delayed feedback inhibition (grown interneurons) as the stopping mechanism, no short-term depression

Date: 2026-11-26. Preregistration: `PREREGISTRATION.md` (written before any NES sim; reduced-model screens preceded it and are disclosed there). Tables: `results_ic.md`, `results_ic.json`, `verdicts_ic.json`. Figure: `fig_raster_I77c.png`.

## UPDATE (confirmatory run, 2026-11-26): see `CONFIRM.md`, `CONFIRM_PREREG.md`, `DEVIATIONS.md`
- `DEVIATIONS.md`: exact sim count = 3 (round 1) + 11 (round 2; preregistered <= 6) = 14 (preregistered <= 12). The earlier PASS verdicts (I66d, I66k, I77c, I77k) are **exploratory**: the designs were tuned after seeing key M2026i- and on M2026j-.
- `CONFIRM.md`: the two frozen parameter sets (I77c = I77k, I66d = I66k), run once with GABA on and once off on a new key M2026c-: **C77 PASS** (75 % 6/6, 50 % 5/6, median end 18 ms, max 97 ms; GABA off: 13/13 reverberate, median 350 ms) and **C66 PASS** (75 % 6/6, 50 % 6/6, median end 9 ms, max 11 ms; GABA off: 13/13 reverberate, median 408 ms). Caps as in the table below, no STD. 4 more sims (18 total), all deleted; instances stopped; no 94xx listeners.
- The "all runs" table and sim counts in the sections below describe the exploratory phase (14 sims).

## Answer (exploratory phase)
**Yes, on both networks, with caveats that matter.** With STD never used, one cap-compliant excitatory design plus feedback inhibition through the grown interneurons (ids 96–115) gives, on new cue sets:

| | s77777 (16 cells), I77c / I77k | s66666 (17 cells), I66d / I66k |
|---|---|---|
| 75 % cues complete (≥ 75 % of members) and end ≤ 50 ms | 6/6 and 6/6 | 6/6 and 6/6 |
| **50 % cues** complete (≥ 75 %) and end | **4/6** and **6/6** | **5/6** and **4/6** |
| median / max last pyramidal spike (completing events) | 17.5 / 82.4 ms; 16.8 / 20.4 ms | 11.3 / 12.2 ms; 9.9 / 14.3 ms |
| 25 % / single-cell / unrelated / blank | 0/6, 0/4, 0/4, 0/2 (both runs) | 0/6, 0/4, 0/4, 0/2 (both runs) |
| first interneuron spike after onset (median) | 6.2 / 5.1 ms | 3.9 / 3.5 ms |
| causal chain (interneuron fires after first member spike, event ends ≤ 30 ms after it) | 11/12, 12/13 | 12/12, 11/11 |
| **ablation: same design, all GABA weight 0** | 12/12 completing events reverberate, median end **337 ms** (peak 399); 30 spikes/member vs 4 | 13/13 reverberate, median **390 ms** (427); 32 spikes/member vs 1.8 |

All seven preregistered criteria are met for I77c, I77k, I66d and I66k (`verdicts_ic.json`). The figure shows one 75 % and one 50 % event, GABA on vs off: members and interneurons fire for about 15 ms, then silence; with GABA off the same cue reverberates in bursts to 350 ms.

**Stopping is by inhibition, not by the design running out:** the ablation of the very same design reverberates in every completing event on both networks (and on s77777 for the original design I77x, 11/11). The interneurons fire first at 4–6 ms and spike 2–3 times each; the pyramidal activity ends 5–15 ms later. Activity ends because inhibition arrives after the memory has started, which is the point Randal made.

## What the passing designs are
- **Excitation (Pyr→Pyr), no STD:** the c_cap flat block **F(T4 = 10.45, c = 2.47)** on s77777 (hub cell 3 dropped, as c_cap) and **F(10.0, 2.3)** on s66666. NMDA r 1.0, member pair ≤ 2.5 nS, every member's total Pyr→Pyr input ≤ 49.5 nS. This is 5 % (s77777) / 11 % (s66666) less recurrent excitation than the F(11, 2.6) design that reverberates without a stopping variable.
- **Pyr→Int AMPA:** member → selected interneurons at a × G per pair (a 0.3 on s77777, 0.8 on s66666), pair ≤ 2.4 / 5.5 nS (limit 6.86). The unprogrammed grown weight is 0.2 G. This is a few nS per interneuron from the memory: an interneuron needs several member spikes, hence the 4–6 ms delay.
- **Int→Pyr GABA:** the same interneurons → every pyramid at b × G (b 0.75 s77777, 1.0 s66666), pair ≤ 6.86 nS (reached).
- **Which interneurons:** by rank of member drive. s77777: 8 cells, ranks 3–10 (idx 2, 4, 5, 7, 12, 15, 16, 19 = ids 98, 100, 101, 103, 108, 111, 112, 115). s66666: 10 cells, ranks 0–9 (idx 0, 3, 6, 7, 8, 9, 11, 13, 14, 15). Everything else (Int→Int, other interneurons) as grown (GABA 0.2 G).
- **s66666 extra (D2):** several interneurons already get ≥ 49.5 nS from non-members as grown (int 96: 80 nS, int 103: 52 nS). To keep the 49.5 cap and still let the memory drive them, the non-member → interneuron AMPA was lowered toward 0.1 G (same floor rule as the pyramid background): int 96 80 → 40 nS, int 103 52 → 26 nS, int 102 36 → 18 nS.
- Receptors/settings: only `BatchSetPrePostStrength` per receptor (AMPA / NMDA / GABA), the NES !268 per-receptor strength build with the local STD patch present but never switched on. Every run sent 0 `SetSTD` calls (checked in the logs). No GABA rise/decay/reversal or GABA-B is exposed, so none was changed. No NES source change.

## Cap compliance
| item | I77c / I77k | I66d / I66k |
|---|---|---|
| max Pyr→Pyr pair (cap 6.86) | 2.47 | 2.30 |
| max Pyr→Int pair | 2.39 | 5.49 |
| max Int→Pyr pair | 6.86 (at the cap) | 6.86 (at the cap) |
| max member Pyr→Pyr input, programmed + as-built background (cap 49.5, the "3T" rule, not D1) | 49.5, 0 over | 49.5, 0 over |
| max interneuron AMPA input (selected) | member part + non-member part ≤ 49.5 | ≤ 49.5 (after D2) |
| **total GABA onto one pyramid** | **up to 75.9 nS (5 members above 49.5)** | **≤ 49.5** |
- **The GABA total is the one place a strict reading fails on s77777.** The stated cap is 6.86 per pair and 49.5 per cell; I read it as excitatory input (that is what the 3T/D1 rules define) and imposed 49.5 on GABA myself. On s77777 the passing design has up to 75.9 nS GABA on a heavy member (the selected interneurons are capped at 49.5 and the as-built 0.2 G from the other interneurons adds up to 26 nS). **When I enforced 49.5 on the GABA total (I77d) it failed: 0/6 75 % events ended, 12/12 completing events reverberated.** The s66666 design meets the strict reading. If the cap applies to GABA too, s77777 does not pass.
- Dale, contacts only: yes. No synapses were added.

## All runs (14 sims; all deleted; 0 SetSTD)
Cue sets: `M2026i-` (I77, I66, I77x), `M2026j-` (all others except k), `M2026k-` (I77k, I66k; never seen before they ran). 9 s spacing, 6 × 75 %, 6 × 50 %, 6 × 25 %, 4 single, 4 unrelated, 2 blank, 1 full. ce = complete (≥ 75 % of members within 30 ms) and end (last pyramidal spike ≤ 50 ms, none 100–450 ms).

| run | what | 75 % ce | 50 % ce | completing events still active 100–450 ms | median last ms |
|---|---|---|---|---|---|
| I77 (i) | s77777 F(11, 2.6), a 0.3, b 0.75, 8 ints | 4/6 | 0/6 | 5/11 | 81 (max 425) |
| I77x (i) | I77 with GABA off | 0/6 | 0/6 | 11/11 | 364 |
| I77b (j) | I77 + full-strength GABA to non-members + total-GABA cap 49.5 | 0/6 | 0/6 | 12/12 | 419 |
| I77e (j) | I77 + full-strength GABA to non-members only | 3/6 | 1/6 | 7/12 | 403 |
| **I77c (j)** | **F(10.45, 2.47), a 0.3, b 0.75** | **6/6** | **4/6** | **0/12** | **17.5** |
| I77cx (j) | I77c with GABA off | 0/6 | 0/6 | 12/12 | 337 |
| I77d (j) | I77c + total GABA ≤ 49.5 on every pyramid | 0/6 | 0/6 | 12/12 | 430 |
| **I77k (k)** | **I77c, new cues** | **6/6** | **6/6** | **0/13** | **16.8** |
| I66 (i) | s66666 F(11, 2.6), a 0.8, b 0.75, 10 ints | 0/6 | 0/6 | 13/13 | 424 |
| I66b (j) | + b 1.0, interneuron background lowered, non-member GABA full, total GABA ≤ 49.5 | 0/6 | 4/6 | 8/12 | 450 |
| I66c (j) | I66b with F(10.45, 2.47) | 1/6 | 5/6 | 5/12 | 17 (max 450) |
| **I66d (j)** | **I66b with F(10.0, 2.3)** | **6/6** | **5/6** | **0/12** | **11.3** |
| I66dx (j) | I66d with GABA off | 0/6 | 0/6 | 13/13 | 390 |
| **I66k (k)** | **I66d, new cues** | **6/6** | **4/6** | **0/11** | **9.9** |

## What the failures taught
1. **Inhibition alone is on a knife edge when excitation is the full flat design.** I77 (excitation F(11, 2.6)): half the completing events stop at ~15 ms, half re-ignite. In every re-ignited event the dropped hub cell 3 (a non-member) fired at 13–95 ms, and the interneurons fired 10–16 times without stopping it. A 5 % cut in recurrent excitation (I77c) turns that into 0/12 reverberating events.
2. **More GABA on non-members did not help** (I77e, I77b): the problem is the member loop, not the hub cell. Capping the total GABA per member to 49.5 lowered the GABA on the heaviest members by up to 35 % and everything reverberated (I77b, I77d). The balance is set by total shunting conductance against excitation: E_GABA = V_rest = −70 mV in these LIFC neurons, so GABA only shunts and needs a conductance comparable to the 49.5 nS of excitation.
3. **s66666:** the round-1 design was mis-built because the 49.5 interneuron cap zeroed the member drive of its two strongest interneurons (int 96, 103); only 5 of 10 selected interneurons fired and 6 non-members (10, 11, 22, 30, 53, 61) were recruited (I66). Lowering their non-member background (D2) restored the drive, and then 5–11 % less excitation made it work (I66c → I66d).
4. **The reduced model (rnt, stress 1.15) was optimistic about s66666** (it predicted a pass at a 0.8 / 0.75 where NES reverberated), as in c_cap; it was right that s77777 has a wide window.

## Deviations from the preregistration (all after seeing NES results; details above)
- **D1 (round 2):** non-member GABA, total-GABA cap (I77b, I77d, I77e) as diagnostics for the cell-3 re-ignition. None helped.
- **D2:** non-member → interneuron AMPA lowered toward 0.1 G where the interneuron cap needs it (s66666, I66b onwards).
- **D3 (the important one):** **the Pyr→Pyr design was changed** (F(11, 2.6) → F(10.45, 2.47) on s77777, F(10.0, 2.3) on s66666), which the preregistration said would not change. The winning designs are therefore a combination of 5–11 % less excitation and inhibition. It is a legitimate lever (ρ, within the caps and the 0.1 G box), but it was tuned on cue set j and the model, not blind. The held-out replicates (cue set k) held.
- **D4:** budget. I planned ≤ 12 sims and used 14 (the last two, the s66666 GABA-off ablation and the s66666 held-out replicate, were needed to make the s66666 claim). The preregistered ×0.8 inhibition robustness run and the ablations for I66, I77b, I66c were not run.
- **D5:** the ablation for the k replicates is the ablation of the same design on cue set j (I77cx, I66dx).
- The criterion "complete" is ≥ 75 % of the members, as the task asks; the strict "all members" is also in the tables (below).

## What is still missing / open questions
- **Completion is partial on s66666 and sometimes on s77777.** With GABA on, s66666 50 % events recruit 10–16 of 17 members (strict "all members" 0/6 and 1/6) because the interneurons start at ~4 ms and cut the cascade short; with GABA off the same cues recruit all 17. 75 % cues reach all 17. The ≥ 75 % criterion is met (5/6, 4/6), but the 50 % cues sit near the edge: two of twelve s66666 50 % events recruited 10–11 cells (< 13) and failed, one s77777 event recruited 10 (before any interneuron fired) and one ended at 82 ms.
- **Evidence strength:** 6 events per class, two networks, one assembly each; a 1-event difference is noise. The designs were tuned in NES on three cue sets, so the held-out set k is the clean test: it passes, but it is one set per network.
- **s77777 needs GABA beyond a strict 49.5 nS per cell** (75.9 on the heaviest member); with the cap applied to GABA I77d fails. **Hard design question for John/Randal:** does the per-cell cap apply to inhibitory input? If yes, s77777 needs either more selected interneurons with their as-built outputs lowered, or lower excitation, and I did not test those.
- **Not in the NES API, so not tried:** GABA rise/decay (Randal's 8–40 nS examples may rely on kinetics and a hyperpolarising E_GABA), GABA-B, and a reversal below V_rest. Interneuron weights are limited to ≤ 1 × G_grown (and 6.86 nS per pair), which is why the interneuron count and which cells matter.
- The weak spot of this mechanism, as in the toy model, is the delay window: interneurons that fire at ~3 ms (a ≥ 0.8) veto completion; at ~6 ms (a 0.3) they do not. On s66666 the window is narrow (the same inhibition with F(10.45, 2.47) failed, I66c).
- Hub cell 3 of s77777 (the dropped member) is still a hazard: it fired in 1/13 events in I77k and in 4/13 in I77c.
- Larger memories (K40 on 128 cells), the interneuron-count rule, and a different inhibitory design for s66666 (e.g. fewer, faster interneurons) are untested.

## Predictions, scored
| # | prediction | outcome |
|---|---|---|
| P1 | ablation fails to stop on both | **right** where run (s77777 I77x, I77cx; s66666 I66dx: 100 % of completing events reverberate); no ablation of I66 |
| P2 | I77 passes 1–7 (55 %) | **wrong**: 4/6, 0/6, half the events reverberated; the I77c variant (D3) passes |
| P3 | I66 passes (15 %) | right (it did not; I66d, with D2/D3, passes) |
| P4 | ≥ 1 network passes after round 2 (65 %); both (25 %) | right; both passed too (after more sims than planned) |
| P5 | first interneuron spike after the first member spike; 4–9 ms | right (3.5–6.2 ms medians; s66666 slightly early) |
| P6 | ×0.8 inhibition still ends events (50 %) | not run |

## Resources and safety
- Own instances k0 (NES 9402 / API 9400) and k1 (9412 / 9410), std build `nes-std-build`, pinned to cores 48–51 and 52–55, one sim at a time each (≤ 8 cores). Port block 9400–9414 was checked free with `ss`. The instances were stopped (no 94xx listeners remain) and all 14 simulations deleted ("deleted … StatusCode 0" in each log). Failed starts (client checksum error) created no simulation.
- Not touched: main NES 3156209, API 1972355, ports 7999–8001, any other process. No git, email or Drive.

## Files
| file | purpose |
|---|---|
| `PREREGISTRATION.md` | written before the NES runs |
| `ic_model.py`, `screen0/1/2.py` (+ `.json`/`.out`), `mkdes.py`, `rank.json` | reduced-model inhibition layer and screens (offline) |
| `designs.json` | every design run (a, b, interneurons, F(T4, c), flags) |
| `ic_run.py` | NES runner (c_run + run_pl path, inhibition tables, blank events, caps asserted) |
| `analyze_ic.py` → `results_ic.md/json`, `verdicts_ic.json` | scoring |
| `fig_ic.py` → `fig_raster_I77c.png` | GABA on vs off rasters |
| `runs/<design>_s<seed>/rawI_*.json` | spikes, events, programmed-weight record per run |
| `logs/`, `make_inst.sh`, `inst.sh`, `instances/` | instance scripts, logs (instances stopped) |
