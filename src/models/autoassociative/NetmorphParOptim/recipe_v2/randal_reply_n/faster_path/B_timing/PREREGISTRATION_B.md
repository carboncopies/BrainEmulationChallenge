# PREREGISTRATION_B: automatic timing tuning (written 2026-11-25 before any tuning run; not to be edited, deviations go to DEVIATIONS_B.md)

## 0. Question
Can Randal's manual timing tweaks be replaced by an automatic tuner, and how many evaluations does it need? Specifically, take the dense learned assembly A17, LH weights, r 1.0, GABA x1. Its 75% recalls reverberate for 320–400 ms with about 30 spikes per member. Manual tuning there took 14 NES sims and 2.2 h (neuron_reset_ahp) and reached a <100 ms ending in one of two models only. With timing knobs only (weights unchanged), the tuner must reach literature timing. Does a tuner decomposed per objective (Lean DESIGN_CONDITIONS: event length is a separate knob from recruitment) need far fewer evaluations than joint search, and does a solution transfer between the two assemblies (s66666, s77777) without re-tuning?

## 1. What was done before writing this (disclosed)
- **rnt.py**, the reduced model: 17 members plus the 20 real interneurons, true Pyr->Int and Int->Pyr/Int conductances from the model file, and NES per-pair conductance caps (Neuron.cpp:149), ADP, and the threshold floor.
  - Validated against 16 stored NES runs of the manual history (validate_rnt_sim2.json).
  - **Agreement:** completion/recruitment categories 0.78–1.00; spikes per member and event duration within about 10–25%; pyramidal and interneuron latencies within about 0.5 ms.
  - **Key manual case reproduced:** s77777 RS2 r0.56, NES 24 ms vs rnt 25 ms. rnt simulates each event from rest; NES events are 3 s apart and carry history.
  - The earlier rnt without pair caps was 2x off in spike counts (validate_rnt.json): the cap matters.
- **Targets**: lit_timing.md (literature agent; V-FT / V-AB / UNV marked), frozen in targets.json.
- **One feasibility probe**, 2 points per assembly: the default (loss 26–27, dur 320–350 ms, 29 spikes) and the strongest corner. The corner kills events at 4–8 ms, makes one 75% cue fail and makes interneurons fire before the pyramids. No other tuning evaluations were made.

## 2. Objectives (timing.py + tune.objectives; targets.json)
On the tuning event set: full + 3 p75 + 3 p25 + 2 p1 cues of run_pl (first in run_pl order), simulated 1000 ms, dt 0.1 ms. Medians over the p75 events:

| objective | measure | target |
|---|---|---|
| complete | fraction of p75 that complete | 1 (constraint) |
| silent | small-cue events that recruit a non-cue member | 0 (constraint) |
| lat_pyr | non-cue first-spike latency | 2–10 ms |
| dur | last member spike (p75 + full) | ≤ 150 ms |
| spk | spikes per recruited member | 1–3 |
| burst | first-burst length, ISI ≤ 10 ms | 1–3 |
| isi | within-burst ISI, only if bursting | 3–8 ms |
| lat_int | first interneuron spike after first recruited pyramid | 1–3 ms |
| recovery | median member Vm back within 1 mV of pre-event baseline for 20 ms, after the last spike (censored at the window end) | 100–400 ms |

Loss = sum of normalised range violations; the constraints have weight 10. Success = loss 0. Rhythmicity: there is no rhythm target, because one evoked 17-cell event cannot carry ripple/gamma. Band power is reported only.

## 3. Knobs and bounds
All NES-implementable by model-file copy + run_pl programming. Pyramids only unless stated.
- Vth −52..−47 mV, with the AT floor set equal.
- Rm 80–200 MOhm (tau_m 8–20 ms).
- Pyr->Int AMPA weight 0.2–0.4, i.e. x1–x2 (B2).
- GABA onset delay 0.5–2 ms (B2).
- sAHP g 0.5–3 nS, gmax = 2g (≤ 6 nS, nc_study edge).
- fAHP scale x0.5–2.
- GABA factor x1–2 (as instructed).
- GABA decay 3.3–10 ms (lit: 3.3 model value, build 10).
- sAHP decay 300–3000 ms (lit: "a few seconds").

Blocks, from the Lean/toy decomposition:
- **B1** recruitment (Vth, Rm) → complete, silent, lat_pyr
- **B2** interneuron timing (w_pi, GABA delay) → lat_int
- **B3** event length / bursts (sAHP g, fAHP, GABA f, GABA decay) → dur, spk, burst, isi (+ constraints)
- **B4** recovery (sAHP decay) → recovery (+ dur)

STD is not in the NES build used for verification, so it is not a knob; NMDA r and weights are fixed.

## 4. Methods, budget, repeats
- **cma**: joint CMA-ES, all 9 knobs, unit box, start at the default, sigma 0.3.
- **sobolnm**: joint Sobol screen (72 points) then bounded Nelder–Mead.
- **decomp**: blocks B1→B4. Each failing block gets a Sobol screen of 4×dim points plus Nelder–Mead on its own block loss (≤ 40 evals per block visit), then cycles until the total loss is 0.
- Budget 400 evaluations per run. Seeds 1–5 per method per assembly: 30 runs, ≤ 12 cores, one process each.
- **Primary measure**: evaluations to first success (censored at 400 if none) and success rate.
- **Transfer**: the best success from each run is evaluated, without re-tuning, on the other assembly and on the full event set (all 6 p75, 6 p25, 4 p1, plus 6 p50 reported).
- **Sensitivity**: a finite-difference objective × knob matrix (±10% of range) at the default and at one solution. The block-diagonal share of |sensitivity| tests the independence claim directly.

## 5. NES verification
3–5 candidates: the best decomposed solution per assembly, the best joint one, and one transferred. Patched model-file copy, run_pl LH r1, GABA set by run_exp.program with the tuned factor, cue sets as stored. Each candidate runs on both assemblies if budget allows; ≤ 3 sims per own nesfarm instance (nes-linefix, tag btiming, ports 8900+), every sim deleted, the instance restarted above 10 GB RSS. Vm is recorded for the first 6 s (2 events) for the figure. NES pass = the same objectives computed on all NES events, except recovery, which uses the Vm events only.

## 6. Predictions (probabilities)
- P1 (70%): decomp reaches success in ≥ 8/10 runs; median evaluations to success ≤ 120.
- P2 (60%): joint cma reaches success in ≥ 6/10 runs with median evaluations ≥ 2x decomp's.
- P3 (55%): sobolnm success ≤ 5/10.
- P4 (50%): the block-diagonal share of sensitivity is ≥ 0.6 at the default, i.e. the knobs are mostly separable. B3 knobs also move recovery and complete, so it is not fully separable.
- P5 (45%): a solution tuned on one assembly passes all objectives on the other without re-tuning in ≥ 50% of transfer tests.
- P6 (50%): ≥ 2 of the NES-verified candidates pass ≥ 7 of 9 objectives in NES on the tuned assembly. Durations in NES are longer than rnt by ≤ 40%, given the validation bias and the history.
- P7 (65%): the solutions use GABA decay near 3.3 ms and sAHP g ≥ 1.5. GABA strength alone will not end events (as in the manual history: GABA x2 +9.5%).

## 7. What remains manual (stated in advance)
- Choosing targets (Randal's judgement of 'clean' Vm).
- Choosing which knobs are allowed.
- Checking the Vm figure.
- Anything involving STD/GABA-B, which this NES build lacks.
