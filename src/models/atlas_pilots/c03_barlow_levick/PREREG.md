# c03 Barlow–Levick detector, point-neuron surrogate: preregistration of criteria (stage 1 of 2)

- **Written:** 2026-12-12 15:25Z, before any design computation and before any simulation.
- **Follows:** `../PROTOCOL.md` v0.1 for `../SPEC_03.md` (Atlas `circuits.json` id 3), using the two-stage preregistration proposed in `../c02_reichardt/PROTOCOL_FEEDBACK_c02.md` F3.
- **Stage 2:** design values (conductances, E_GABA, the modulate-control conductance, interneuron drive) and numeric predictions come from the offline step 7. They are fixed in `PREREG_design.md` **before the first NES sim**. Nothing in this file changes after that; departures go in `DEVIATIONS.md`.
- **Decision (John, 2026-12-12):** build #03 **without** a cable model first. The Atlas marks the strict build BLOCKED, because NES LIFC cells are single-compartment (SPEC_03 "Feasibility").
- **What this means for the result:**
  - It can PASS only as the **surrogate** (SPEC option (a)). The Atlas calls this the falsifier: "point neuron with inhibitory synapse + hard-coded delay".
  - The Atlas strict criterion (SPEC "What success means" 2: delay from the cable) is **not testable here**. It is listed item by item in section "Criterion 2" below; that list is the input for a later ask to Randal.

## Function as a test
- **Inputs:** three forced input neurons A, B, C (SetSpecificAPTimes), at positions 1, 2, 3 of a row. Δt = t_B − t_A in the paired-flash grid.
  - **Preferred direction is A→B** (Δt > 0); null is B→A (Δt < 0).
- **Detector (build V): one Barlow–Levick subunit.** The output cell O_V receives:
  - excitation (AMPA) from A with onset delay 1 ms;
  - inhibition (GABA_A) from the neighbour B through an inhibitory interneuron IN_B (B → IN_B AMPA, then IN_B → O_V GABA).
  - **Dale's law kept:** B itself is excitatory and never releases GABA.
  - The stamped GABA onset delay is chosen in step 7 so that the effective inhibitory lag D_eff equals 8 ms. D_eff is the time of IN_B's GABA onset at O_V after B, minus the 1 ms AMPA onset delay from A.
  - In the null direction, B's delayed inhibition arrives together with A's excitation and vetoes it. In the preferred direction, A's excitation arrives before B's inhibition, and the cell fires.
- **Output:** spikes of the readout cell(s) in one fixed window [15, 105] ms of each 120 ms trial (as c02 D3). t_A nominal is 40 ms.
- **Paired-flash grid:**
  - Δt = −20 … +20 ms in 1 ms steps, 30 repetitions each;
  - per seed: 30 A-only, 30 B-only, 30 C-only and 60 blank trials;
  - array trials (below), 30 each.
  - Trial order shuffled (seeded). Per-trial Gaussian jitter σ = 1 ms on each input spike. Independent background Poisson excitation to each output cell, as in c02 (4 × 100 Hz × 2 nS, 3 ms dead time; it may be retuned in step 7, and that is declared).
  - 3 seeds (jitter, noise, order).
- **Array (interrupted motion; Atlas proposal; Barlow & Levick 1965 sequential stimulation).** Two subunits:
  - U1: E from A, I from B via IN_B;
  - U2: E from B, I from C via IN_C.
  - Readout ARR = spikes of U1 + U2. Step 8 ms between positions.
  - Conditions:
    - `arr_pref`: A, B, C at 40, 48, 56 ms;
    - `arr_null`: C, B, A at 40, 48, 56;
    - `arr_null_int`: C at 40, A at 56, B omitted;
    - `arr_pref_int`: A at 40, C at 56, B omitted.

## Builds in the same network (same inputs, same noise statistics; one network per seed, c02 F12)
- **V** (design): E from A (G_E), I from IN_B (G_I), D_eff = 8 ms.
- **V12** (held-out delay): as V with D_eff = 12 ms. Never used to choose any value.
- **Vh** (modulate control): as V with G_I = G_mod < G_I. Rule fixed now: G_mod is the conductance at which the stand-in gives a null-band response rate of about 0.5 (half of trials still spike). So Vh reduces but does not abolish.
- **E0** (no-inhibition null): as V without the GABA input.
- **U1, U2** (array subunits, readout ARR).
- **IN_B, IN_C** (interneurons, relay only; no noise).

## Criteria (statistics on the 3 seeds pooled, 90 trials per condition, unless noted)
Notation:
- r(Δt): mean spikes per trial;
- R_pref: the maximum of r over Δt ∈ [+2, +20];
- rate(Δt): the fraction of trials with ≥ 1 spike;
- rA, rB, rC: single-arm responses.

**C1 Directional veto (Atlas: "inhibitory conductance sufficient to veto, not just modulate"; SPEC 1).** Build V passes if all hold:
- (a) responsive preferred side: R_pref ≥ 0.5 spikes per trial, and mean r over Δt ∈ [+2, +20] ≥ 0.8 × rA. The preferred side carries A's excitation unvetoed.
- (b) veto at the design speed: for every Δt ∈ [−10, −7], r(Δt) ≤ 0.10 × R_pref.
- (c) veto, not modulate: for every Δt ∈ [−10, −7], rate(Δt) ≤ 0.10. Spikes are abolished on ≥ 90 % of trials, not just reduced in number.
- (d) direction selectivity: DSI = (r(+8) − r(−8)) / (r(+8) + r(−8)) ≥ 0.8.
- (e) inhibition alone does not excite: rB ≤ 0.05 and blank ≤ 0.05.
- (f) per seed: (b), (c) and (d) hold on each of the 3 seeds separately.

**C2 Speed regimes (SPEC 4: reported, not gated).**
- Veto set: the Δt < 0 with r ≤ 0.10 × R_pref.
- Report:
  - its fast edge (closest to 0) and slow edge;
  - r in the high-speed failure range (fast edge, 0);
  - r in the low-speed failure range (−20, slow edge).
- The edges are predicted in PREREG_design.md and scored as hits or misses.

**C3 Held-out delay.** V12 passes if:
- for every Δt ∈ [−14, −11], r ≤ 0.10 × R_pref(V12) and rate ≤ 0.10;
- r(−8) ≥ 0.5 × R_pref(V12), so the veto moved and did not just widen.

**C4 Interrupted null motion (Atlas proposal: "null-motion interruptions").**
- (a) null motion vetoed: r_ARR(arr_null) ≤ 0.10 × r_ARR(arr_pref).
- (b) the veto is local: r_ARR(arr_null_int) ≥ 0.8 × r_ARR(A). Removing the middle position removes the veto, because A's subunit (U1) is vetoed only by its neighbour B.
- (c) reported: r_ARR(arr_pref) / r_ARR(A) (both subunits fire, expected about 2) and r_ARR(arr_pref_int).

**C5 Controls must fail where stated; discrimination.**
- (a) E0 fails C1(b) (no inhibition, no direction selectivity): r_E0 on [−10, −7] ≥ 0.8 × rA(E0).
- (b) Vh fails C1(c) (modulates, does not veto): max rate on [−10, −7] > 0.10. Also reported: whether Vh still meets C1(b) on mean counts.
- (c) the identical scorer and criteria classify V PASS on C1(b–d), and E0 and Vh FAIL.
- (d) The Atlas falsifier ("point neuron with inhibitory synapse + hard-coded delay") **is** builds V, V12 and Vh. No NES build can be scored against it, because that needs criterion 2.

**C6 Vm signature of the surrogate (report; it documents that the build is the Atlas falsifier).**
- One short Vm-recorded sim of B-only and A-only flashes. Compare the somatic IPSP from IN_B at V (D_eff 8) and V12 (D_eff 12):
  - onset latency: should differ by the stamped 4 ms;
  - 10–90 % rise time and peak amplitude: should be equal within 0.1 ms and 5 %.
- Expected in a passive cable: a more distant inhibitory input arrives with a longer rise time and a smaller somatic amplitude. Equality here is the point-neuron signature the Atlas says the falsifier shows.
- The same check is run on noise-free copies (the Vm sim turns background noise off; declared).

**Criterion 2 (SPEC 2, Atlas strict): NOT TESTABLE in NES LIFC.** Each item below needs a cable or dendritic model.
1. Latency of the inhibitory signal at the integration site grows with branch distance.
2. Attenuation grows with branch distance.
3. Branch Vm shows a low-pass signature (rise time rising with distance).
4. Length or diameter interventions shift the tuning as cable theory predicts.
5. Joint fit of Rm, Ri and Cm to Vm and spikes, with no free delay parameter.
6. Location dependence of shunting: "on the path" (between excitation and soma) against distal inhibition.
7. Dendritic Vm recordable at several sites (the Atlas releases Vm and EM).

RESULT.md repeats this list with what each item would need.

**Overall:**
- The **surrogate PASSES** if C1 (a–f), C3, C4 (a, b) and C5 (a–c) pass. C2 and C6 are reported.
- The **strict #03 stays NOT TESTED and BLOCKED** in every case.

## Assumptions declared (step 3; full list in `step3/STEP1_ASSUMPTIONS_c03_v1.json`)
- **Cell:** the c02 LIFC detector cell, inherited from #02: Vrest −70, Vth −50, Vreset −55 mV, R 25 MΩ, C 100 pF (τm 2.5 ms), refractory 2 ms, ResetMethod Onset, ExpEulerCm, AHP and ADP off, FatigueThreshold 0. Step 7 may change R if the veto needs it (declared design value, c02 F5).
- **Receptors:**
  - AMPA: rise 0.5 ms, decay 3 ms, E 0 mV;
  - GABA_A: rise 0.5 ms, decay 10 ms (NES Netmorph default kinetics);
  - E_GABA is a design value in [−80, −70] mV, chosen in step 7 (shunting at −70; hyperpolarising below). All provisional and unverified against the retina.
- **Receptor merge (NES source, read 2026-12-12):** NES merges receptors per (source, target, neurotransmitter) triple (`LIFCNeuron.cpp:396-403`). It takes the median onset delay, and each receptor's own reversal potential is used (`Neuron.cpp:58`). AMPA and GABA on one pair would stay separate. We do not rely on this: the inhibition comes from interneurons.
- **Interneurons IN_B and IN_C:** the same cell type, with AMPA from their arm strong enough to fire them on ≥ 99 % of single flashes (G from step 7). No noise.
- STDP off.

## Budget, order and stop rule
- **Simulator:** our own NES + API instance (stock `BrainGenix-NES` master dee7ee406), on own ports 8660–8664, own folder, pinned to 4 cores, one sim at a time. Randal's NES/API (rkoene, 8000/8001) is never touched.
- **`run_all.sh` starts the instance and stops it on exit** (`trap … EXIT`; c02 lesson F11).
- **Sims:** 5 planned, hard cap 10:
  - 1 smoke (≤ 60 trials; acceptance: ≥ 90 % per-trial count agreement with the stand-in);
  - 1 Vm sim (C6);
  - 3 full seeds.
  - If the smoke run fails acceptance: one recalibration (+1 sim, logged deviation).
- **Stop rule:** stop and report if 5-h usage passes 90 % (not visible to the agent).
- **Analysis:** `../c00_shared/fscore_curve.py` (sha256 prefix e2f501910493 at this writing) on `fscore.py` (1bf7afe93f4b), with `criteria.json`.
  - If a stat must be added for rate-based criteria, it is added to `fscore_curve.py` before the first sim. Its new hash goes into PREREG_design.md, and fscore.py is untouched.
