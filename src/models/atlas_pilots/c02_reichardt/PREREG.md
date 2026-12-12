# c02 Reichardt detector: preregistration (step 0/8)

Written 2026-12-12 07:55Z, before any design computation and before any simulation. Follows `../PROTOCOL.md` v0.1 for `../SPEC_02.md` (Atlas `circuits.json` id 2). Design values (conductances, noise) and numeric predictions come from the offline step 7 and are fixed in `PREREG_design.md` **before the first NES sim**. Nothing in this file changes after that; departures go in `DEVIATIONS.md`.

## Function as a test
- Inputs: two arms A and B, each a forced input spike (SetSpecificAPTimes). Δt = t_B − t_A. Δt > 0 means A first ("A→B motion").
- Detector (design build `R`): one LIFC coincidence cell C_R, receiving AMPA from A with onset delay 1 + d ms and from B with 1 ms. Stamped asymmetry d = 8 ms (the delayed arm is A, so the preferred side is Δt > 0, peak at Δt ≈ +d).
- Output: spikes of the coincidence cell in a fixed response window per trial ([t_A − 5 ms, max(t_A, t_B) + 40 ms]).
- Grid: Δt = −20 … +20 ms in 1 ms steps (41 values), 30 repetitions each; plus 30 A-only, 30 B-only and 60 blank trials per seed. Trial order shuffled (seeded). Trial spacing 120 ms.
- Variability: per-trial Gaussian jitter σ = 1 ms on each input spike, plus independent background Poisson excitation to every detector cell (rate and size set in step 7 so that blank trials give a small nonzero spike rate). 3 seeds (jitter, noise and order).
- Readout per condition: mean spikes per trial, `r(Δt)`; baseline `r0` (blank); single-arm `rA`, `rB`. Response above baseline: `R(Δt) = r(Δt) − r0`.

## Builds in the same network (matched, same stimuli, same noise statistics)
All detector cells are driven by the same A and B input neurons, each with its own noise sources:
- **R** (design): delays A 1 + 8 ms, B 1 ms; G per arm from step 7.
- **L** (mirror, optional Atlas item 5): delays A 1 ms, B 1 + 8 ms; same G. Opponent output R − L computed offline (not a neuron).
- **S** (falsifier 1, symmetric coincidence): delays A 1 ms, B 1 ms; same G as R.
- **N** (falsifier 2, linear sum): delays as R, but each arm alone is suprathreshold (G from step 7, so that a single arm fires the cell on ≥ 90 % of trials).
- **R12** (held-out delay): delays A 1 + 12 ms, B 1 ms; same G as R. The design used only d = 8; d = 12 is never used to choose any value.

## Criteria (from the Atlas success criteria, `circuits.json` id 2, and SPEC_02 "What success means")
Statistics per build over the 3 seeds pooled (90 trials per Δt) unless noted. SE from the per-seed means.

**C1 Signed-delay tuning (Atlas: "Tuning curve should only be alive on one side of Δt = 0").** Build R passes if all hold:
- (a) peak: argmax_Δt R(Δt) lies at Δt ∈ [d − 2, d + 2] = [6, 10];
- (b) null side: for every Δt ≤ 0, R(Δt) < 0.10 × R(peak) (SPEC threshold, ours);
- (c) null side vs single arm: for every Δt ≤ 0, r(Δt) ≤ max(rA, rB) + 2 SE;
- (d) responsive: R(peak) ≥ 0.5 spikes per trial;
- (e) per seed: (a) and (b) hold on each of the 3 seeds separately.

**C2 Non-additivity (Atlas proposal: excess over linear summation, preferred vs null).** Linear prediction without refitting, from single-arm kernels: `P(Δt) = r0 + (rA − r0) + (rB − r0)` (spike counts in the window; the window contains both arms for every Δt in the grid, so the shifted-kernel sum reduces to the count sum). Excess `X(Δt) = r(Δt) − P(Δt)`. **Declared margin:** build R passes if
- (a) preferred: X(peak) ≥ 0.5 spikes per trial **and** r(peak) ≥ 2 × P(peak);
- (b) null direction: for every Δt ≤ −2, X(Δt) ≤ 0.10 spikes per trial (no enhancement in the null direction).
- Declared caveat now: a threshold unit gives supralinearity, not multiplication. C2 tests "exceeds the linear sum", which is what the Atlas proposal scores; it does not test a product (SPEC risk line). A multiplicative fit is reported, not gated: correlation of R(Δt) with the product of the two arm conductance time courses at the cell, computed offline from the stamped kernels.

**C3 Held-out generalisation (Atlas proposal).**
- (a) held-out Δt: all 40 Δt ≠ 8 were not used in design; C1 and C2 on the full grid cover this.
- (b) held-out delay (speed): build R12 passes C1 with d = 12 (peak in [10, 14], null side < 10 % of peak) and C2(a).
- (c) spatial separation: not applicable (one detector pair, no positions). NOT TESTED, stated.
- (d) contrast polarity (reverse-phi): needs ON/OFF signed inputs; optional at rung 1 (SPEC). NOT TESTED, stated.
- (e) filter ablation: not in the build (no filter stage). NOT TESTED, stated.

**C4 Falsifiers must fail where the Atlas says.**
- (a) S (symmetric): responds on both sides of 0: R_S(−2) ≥ 0.5 × R_S(peak) and R_S(+2) ≥ 0.5 × R_S(peak); and S fails C1(b).
- (b) N (linear sum): the linear prediction holds: |X_N(Δt)| ≤ 0.25 spikes per trial for all |Δt| ≥ 4; and N fails C2(a). (Inside |Δt| < 4 the refractory period may make N sublinear; reported.)
- (c) the scorer must classify R as PASS and S, N as FAIL on C1/C2 using identical code (discrimination check).

**C5 Optional mirror + opponent (Atlas item 5).** L passes C1 mirrored (peak in [−10, −6], Δt ≥ 0 side < 10 % of peak). Opponent direction-selectivity index DSI = (R_R − R_L)/(R_R + R_L) at Δt = +8 ≥ 0.8 and at Δt = −8 ≤ −0.8.

**Overall:** the circuit PASSES if C1, C2, C3(b), C4(a–c) pass. C5 reported (optional). C3(c–e) stated as not tested.

## Assumptions declared (step 3; full list in `STEP1_ASSUMPTIONS_c02_v1.json`)
- LIFC point neuron as in `pong_handwired.py` (Vrest −70, Vth −50, Vreset −55 mV, R 100 MΩ, C 100 pF, refractory 2 ms, AHP/ADP off, ResetMethod Onset, ExpEulerCm), AMPA rise 0.5 / decay 3 ms, E 0 mV.
- **FatigueThreshold = 0 (off), declared.** Reason: 1,350 trials per run with up to 2 spikes each would exceed the 300-spike cap that recovers 1 per s (Dec 8 lesson); spacing trials by ≥ 1 s each would make one run about 25 min of simulated time.
- Abstracted functional receptors (SetLIFCAbstractedFunctional): NES merges receptors per (source, target) pair and takes the median onset delay per pair (`Neuron.cpp:84-104`), so each arm keeps its own delay. Peak conductance per pair caps the summed conductance (`Neuron.cpp:150-157`).
- STDP off. No inhibition (none in the Atlas build).

## Budget, order and stop rule
- Simulator: our own NES + API instance (stock `BrainGenix-NES` master build dee7ee406, own ports, own folder, pinned to 4 cores), one sim at a time; Randal's NES/API (rkoene, ports 8000/8001) never touched.
- Sims: 1 smoke (≤ 100 trials, checks delay, conductance and the stand-in) + 3 full seeds = 4 planned; hard cap 10. If the smoke run shows the stand-in is off by more than 2 mV in single-EPSP peak or 0.5 ms in timing, recalibrate once (logged deviation, +1 sim) before the full runs.
- Stop and report if 5-h usage passes 90 % (not visible to the agent: see COST_LOG notes).
- Analysis script: `score_c02.py` (written before the full runs; reads only the run JSON files).
