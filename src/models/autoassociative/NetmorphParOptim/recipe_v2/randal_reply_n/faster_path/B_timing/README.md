# B_timing: automatic timing tuning instead of manual tweaks (2026-11-25)

**Question (Randal):** getting neurons to fire at the right times. This covers when pyramidal cells fire, how fast GABA cells suppress them and how they return to normal; until now that was tuned by hand. **John:** find a faster, systematic way.

**Test case:** the dense learned assembly A17 (LH weights, r 1.0, GABA x1) on two grown models (s66666, s77777). Untuned, its 75% recalls reverberate for 400 ms with 27–32 spikes per member. Manual tuning of exactly this took 14 NES sims / 2.2 h (neuron_reset_ahp) and got a < 100 ms ending in one model only.

**Scope:** NES with the nes-linefix build, LIFC point neurons. Only timing knobs, all applied by model-file copy: pyramidal threshold, membrane resistance, fAHP, sAHP strength/decay, Pyr->Int AMPA, GABA strength x1–2, GABA decay, GABA delay. Weights unchanged; STD/GABA-B are not in this build.

## Short verdict
1. **Automatic tuning works for one of the two assemblies (s77777), NES-verified. It took 3 NES rounds (12 sims), and the reduced model had to be calibrated first.**
   - **Result (robust two-level CMA-ES, NES round 3, candidate R2):** every 75% recall completes (6/6), and the event ends in 8 ms (max 12 ms) instead of 397 ms. Members fire 1.5 spikes (untuned 27). Interneurons fire 0.9 ms after the first recruited pyramid. 25%, single and unrelated cues stay silent, with no non-member spikes.
   - **Misses:** R2 passes 7 of 9 objectives in NES. Interneuron latency is 0.9 ms against the literature 1–3 ms (marginal). Recovery fails because NES keeps members about 1 mV below rest for about 1 s, which rnt does not reproduce.
   - 50% cues complete in 1/6 (untuned 6/6). That is the known C3 limit (rho), and timing knobs do not fix it.
   - **Cost:** about 600 reduced-model sims per tuning run (41 min on one core; 3 seeds in parallel), plus 2 NES sims to confirm. Manual tuning spent 14 NES sims and did not get there in either model.
   - Simple joint CMA-ES (no calibration) needs only 77 evaluations (about 4 min), but its winners failed in NES (round 1: 1 of 5 ended the event).
   - Figure: fig_vm_R2_vs_C1_s77777.png. R2 and the reverberating C1 differ by about 2 mV of threshold, GABA decay and sAHP decay: the timing sits on a sharp edge, which is why hand-tuning was painful.
2. **s66666 was not solved by any method** within the literature bounds (0/5 for every method). Its feasible window, if any, is narrower: settings that end its events also lose 75% completion.
3. **Decomposition per objective does NOT save evaluations here.** The preregistered decomposed tuner succeeded in 1/10 runs, the sensitivity-based version (exploratory) also in 1/10, joint CMA-ES in 10/10 on s77777.
   - The objective × knob sensitivity is not block-diagonal: the share is 0.52–0.54 at the default and 0.16 at a solution.
   - Membrane gain (Rm, Vth), assumed to be a "recruitment" knob, is the strongest lever on event length.
   - This is what the Lean conditions actually say: the same threshold/weight appears in both the recruitment and the termination inequality (s·w < T ≤ m·w and (k−1)·w < Ts). Only the slow variable is separable, and only once gain is fixed.
4. **Solutions do not transfer between assemblies without re-tuning** (0 of 12 transfer tests pass all objectives). s77777 solutions on s66666 either keep reverberating (unstressed tuning) or lose completion (stressed tuning).
5. **The reduced model is the speed-up, and its bias is the main risk.**
   - **Validation:** `rnt` was checked against the 16 stored NES runs of the manual history. Latencies agree within about 0.5 ms; spike counts and durations within 10–25%, rnt shorter.
   - **The trap:** the optimizer parked candidates exactly where rnt ends events and NES does not. NES round 1 passed 1 of 5.
   - **The fix:** a 15% recurrent-excitation margin ("stress 1.15") reproduced the NES outcome category of 5 of 6 round-1 candidates. Tuning under it gave NES round 2, which ended every event.

## Files
| file | what |
|---|---|
| PREREGISTRATION_B.md / DEVIATIONS_B.md | written before tuning, unedited / 4 post-hoc items (strict criterion, decomp2, stress, robust) |
| lit_timing.md | literature targets with V-FT / V-AB / UNV evidence (literature agent) |
| targets.json | frozen objective ranges |
| timing.py | **extractor**: per-event latency, burst/single classification, ISI, duration, interneuron latency, suppression, Vm recovery, band power. Works on NES raw JSON (+ Vm npz) and on rnt rasters. `python timing.py RAW.json [VM.npz]` |
| rnt.py | reduced timing model: 17 members + 20 real interneurons, file conductances, NES per-pair conductance cap, ADP. `sim` = exact copy of rn (test_rnt.py: identical rasters); `sim2` = NES-faithful |
| validate_rnt.py → validate_rnt_sim2.json | fidelity against 16 stored NES runs (validate_rnt_sim.json = old rn without caps: 2x spike counts) |
| tune.py | tuner: knobs/bounds, objectives, methods cma, sobolnm, decomp (preregistered), decomp2, cmaS, cmaR (exploratory); runs/*.json + eval logs |
| sens.py → sens_*.json | objective × knob sensitivity, block-diagonal share |
| analyze_b.py → analysis_b.json | success / evaluations / strict / transfer table |
| run_tune_nes.py, nes_jobs*.json | NES verification on an own nesfarm instance (patched model copy, GABA factor, Vm 6 s) |
| analyze_nes.py → nes_results.json | NES scores next to rnt predictions and the untuned NES baseline |
| figs_b.py → fig_vm_C2_vs_C1_s77777.png | NES Vm for Randal: a candidate that ends the event vs one that re-ignites at about 15 Hz |

## How to use it on a new timing problem (the systematic way)
1. Write the targets in targets.json (from Randal's judgement plus lit_timing.md).
2. Check the reduced model on 1–3 stored NES runs of the same design: `validate_rnt.py`.
3. Tune: `BT_ROBUST=1 python tune.py cmaR <key> <seed> 300`, or `cmaS` with `BT_STRESS=1.15`. Use joint CMA-ES, not block-wise.
4. Verify the best 2–3 candidates in NES (`run_tune_nes.py` via nesfarm) and score them with `analyze_nes.py`. Look at the Vm figure.
5. If NES disagrees, recalibrate the stress level on those NES results and repeat step 3.

## What remains manual
- Choosing the targets: what "clean" Vm means for each event type is Randal's judgement, and the literature gives only some bounds (lit_timing.md).
- Choosing the allowed knobs and their biological bounds.
- Looking at the Vm figure: the metrics missed, for example, the 15 Hz re-ignition pattern's character and the ~1 mV slow sAHP tail. The recovery metric sits on a knife edge at 1 mV.
- The reduced-model calibration step: 1–2 NES rounds per design.
- Per-assembly re-tuning: no transfer.

## Results

### Reduced-model tuning
Budget 400, seeds 1–5 (cmaR: 300 candidates = 600 sims, seeds 1–3). Success = all 9 objectives in range on the tuning events (analysis_b.json).

| method | s77777 success | evaluations to success | s66666 success | best s66666 loss |
|---|---|---|---|---|
| cma (joint) | 5/5 | 167, 69, 81, 77, 71 (median 77) | 0/5 | 1.5 |
| sobolnm (joint) | 2/5 | 33, 112 | 1/5 (tuning set only; fails on all events) | 0 |
| decomp (preregistered blocks) | 1/5 | 5 (lucky; one event 270 ms) | 0/5 | 6.3 |
| decomp2 (sensitivity blocks, exploratory) | 1/5 | 25 | 0/5 | 3.4 |
| cmaS (stress 1.15, exploratory) | 5/5 | 89, 113, 64, 161, 86 | 0/5 | 2.7 |
| cmaR (worst case of stress 1.0 and 1.15, exploratory) | 0/3 (best loss 0.71) | — | not run | — |

- **Strict post hoc criterion** (every recall ≤ 150 ms): cma 3/5, cmaS 4/5, sobolnm 2/5, decomp 0/5.
- **Sensitivity:** the block-diagonal share is 0.52 (s66666) and 0.54 (s77777) at the default, 0.16 at a s77777 solution. The top knob for dur/spk is Rm at the default and Rm at the solution.
- **Transfer without re-tuning:** 0 of 12 tests pass on the other assembly.

### NES verification (analyze_nes.py, all 27 events)
Recovery is judged from the 2 Vm-recorded events.

| run | dur ms (max) | spikes/member | 75% complete | small cues | int lat ms | pass /9 | rnt predicted dur |
|---|---|---|---|---|---|---|---|
| untuned s77777 | 397 (441) | 27 | 6/6 | silent | 1.0 | 4 | — |
| untuned s66666 | 414 (450) | 32 | 6/6 | silent | 1.3 | 5 | — |
| R1: C1 cma s77777 | 336 (365) | 23 | 6/6 | silent | 1.2 | 5 | 12.5 |
| R1: C2 sobolnm s77777 | 20 (21) | 4.4 | 6/6 | silent | 0.8 | 5 | 12.5 |
| R1: C5 decomp s77777 | 408 | 27 | 6/6 | silent | 1.0 | 4 | 16 |
| R1: C1 on s66666 (transfer) | 340 | 24 | 6/6 | silent | 1.5 | 5 | 255 |
| R1: C3 / C4 s66666 | 10 (380) / 431 | 9 / 23 | 4/6 / 5/6 | silent | 1.0 / −0.5 | 4 / 3 | 207 / 15 |
| R2: S1, S2, S4 cmaS s77777 | 6.4–6.7 (≤ 10) | 1.2–1.4 | 5/6 | silent | 0.7–0.9 | 5–6 | 5.8–6.0 |
| R2: S2 on s66666 (transfer) | 324 | 18 | 4/6 | silent | 1.2 | 4 | 11 |
| **R3: R1, R2 cmaR s77777** | **8.6 / 8.0 (15 / 12)** | **1.5** | **6/6** | **silent** | **0.9** | **6 / 7** | 6.9 / 6.4 |

12 NES sims in total, on our own nesfarm tag `btiming` (ports 8900/8910, nes-linefix). Every sim and every model copy was deleted, and the tag is down. Main NES/API and other workers' instances were not touched.

### Preregistered predictions (PREREGISTRATION_B.md section 6)
| # | prediction | outcome | score |
|---|---|---|---|
| P1 | decomp ≥ 8/10, median ≤ 120 | 1/10 | MISS |
| P2 | cma ≥ 6/10, ≥ 2x decomp's evaluations | cma 5/10 (5/5 + 0/5), and fewer evaluations than decomp | MISS (wrong direction) |
| P3 | sobolnm ≤ 5/10 | 3/10 | HIT |
| P4 | block-diagonal share ≥ 0.6 | 0.52–0.54 | MISS |
| P5 | transfer ≥ 50% | 0/12 | MISS |
| P6 | ≥ 2 NES candidates pass ≥ 7/9 (round 1) | max 5/9 | MISS. Post hoc round 3: 1 candidate at 7/9 |
| P7 | GABA decay ≈ 3.3 and sAHP g ≥ 1.5 | winners use fAHP x2, sAHP 0.5, GABA x1.4–2 with decay about 10 ms; Rm low (80) | MISS. "GABA alone does not end it": true |

### Honest limits
- **One design** (A17 LH, r 1.0), **two assemblies.** Events are 3 s apart; NES carries history and rnt simulates each event from rest.
- **The reduced-model calibration** (stress 1.15, two-level loss) was found post hoc on the same two assemblies. It is confirmed only on s77777, in 2 + 2 NES sims.
- **The recovery objective** depends on a 1 mV criterion that NES's slow sAHP tail straddles. The rnt/NES recovery gap (35 ms vs about 1 s) is unexplained.
- **Targets:** several are UNV (spikes ≤ 3, latency 2–10 ms, recovery lower bound). The event-duration lower bound from sharp-wave literature was not applied, because a 17-cell assembly is not a whole sharp wave.
- **Rhythmicity:** no rhythm target. Single evoked events carry none; band power is reported only. The 15 Hz re-ignition seen in C1 is an artefact to avoid, not a target.
- **Knob bounds:** Rm 80 MOhm, fAHP x2 and GABA x2 sit at the bounds in the winners. Wider bounds might help s66666 but would leave the literature range.
