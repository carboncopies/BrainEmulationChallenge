# PREREGISTRATION: short-term depression (STD) in a local NES copy

Written 2026-11-25 after the code was built and before any simulation was run. It will not be edited after the first simulation; changes go in DEVIATIONS.md.

## Build
- **Source:** git worktree `/home/johnjose/BrainGenix/wt/nes-std-local`, local branch `nes-std-local`, created from `nes-receptor-strength` @0ce673cf3 (the commit of MR !268) in `wt/nes-receptor-strength-repo`.
- **Build:** `/home/johnjose/BrainGenix/wt/nes-std-build`. This is a full copy of `wt/nes-linefix`, the build used in the experiments: receptor-strength patch + NetMorph line-379 fix (`ThirdParty/NetmorphCMake/.../synapse_formation_model.cc:379`). Only the 8 changed files were copied in; before the edit they were identical to the build tree (`cmp`).
- **Not touched:** nes-receptor-strength, NetmorphCMake MR !7, `wt/nes-linefix`, main NES 3156209 / API 1972355, shared 2768884/2769516, other workers' instances. Nothing is pushed or merged.
- **Model:**
  - per presynaptic LIFC neuron: x in [0,1] (x = 1 at the start);
  - at each spike: release factor = x (stored with the spike), then x <- x(1-U);
  - between spikes: x recovers toward 1 with tau_rec;
  - the conductance kernel of each past spike is multiplied by its release factor (effective weight w·x_k).

  It applies to receptor types in a mask (default AMPA only; Pyr->Pyr and Pyr->Int AMPA alike). It is set by the new RPC route `Simulation/SetSTD` `{DoSTD, U, TauRec_ms, Receptors}`. **Default off**: with STD off, the old code path runs unchanged.
- **Limits stay as before:** per-pair cap 6.86 nS, NMDA r ≤ 1.0 (r = 1.0 as in the stored runs), GABA x1, input cap 49.5 nS.
  - The stored BASE/CASC designs are as they were. BASE has 1 member at 52.6 nS and CASC 1 at 55.1 nS, the known boosted cells.
  - **E20 is outside the input cap:** 5 members above 49.5 nS, max 68.2 nS. It is a diagnostic arm only (see below).

## Tests
1. **OFF = unchanged.**
   - (a) MR !268 reference: `gaba_vm/run_vm.py V0p 1.5 1 none api` (no SetSTD call) against the stored `raw_V0_api_x1_c1.5.json` (made before the receptor patch). Pass = 512/512 spikes, max |Δt| = 0.
   - (b) The stored P2 BASE s66666 run (`math_tests/rawP2_P2_BASE_s66666.json`, 247 spikes), rerun with the same runner and no SetSTD call. Pass = identical spikes.
   - (c) ON with U = 0 (x stays 1) on the V0 replay. Pass = identical to (a).
2. **Single presynaptic cell.**
   - Model s66666 with grown weights. One pyramidal pre cell is driven by direct stimulation: 10 spikes at 20 Hz (t = 100–550 ms), then probes at 500, 1,000 and 3,000 ms after the burst. Vm is recorded on 3 of its pyramidal targets (its strongest AMPA targets).
   - Run twice: OFF, and ON with U 0.4, tau_rec 300 ms.
   - EPSP amplitude = peak Vm in [t_k, t_k+40 ms] minus Vm at t_k.
   - Prediction (formula above): spike-n factors 1, 0.661, 0.489, 0.402, 0.358, 0.335, 0.324, 0.318, 0.315, 0.314; probes 0.847, 0.971, 1.000.
3. **Assembly grid** (A17 of s66666, M2025 cue set: 1 full, 6 × 75%, 6 × 50%, 6 × 25%, 4 single-cell, 4 unrelated; 9 s spacing; r 1.0; GABA x1; original neurons; `math_tests/p2_run.py` unchanged, through a wrapper that sends SetSTD and redirects the output):
   - U {0.2, 0.4, 0.6} × tau_rec {200, 500, 800} ms × design {BASE (= stored E16.5 + boost recipe, P arm), CASC};
   - ON, AMPA only; 18 sims. OFF references are the stored P2 runs (BASE: 6/6 75%, 0/6 50%, max last 8.7 ms; CASC: 5/6, 0/6).
   - **Added arm (diagnostic, flagged):** E20 (ρ 20.4, which completes from 50% but reverberates about 330 ms OFF). Same 9 grid points, 9 sims.
     - Why: the reduced model (`nc_study/res_M1.json`, E20 f1.0, r 1.0, AMPA only) passes there for U ≥ 0.4.
     - lean_proof `DESIGN_CONDITIONS.md` (b): STD does not move the recruitment window, so the 50% target needs ρ about 20, and STD can only supply termination.
     - E20 breaks the input cap, so a pass there is NOT a compliant design.

## Scoring (per event: `neuron_reset_ahp/analyze_nr.rows_of`, as in P2)
- **complete:** every uncued member spikes within 30 ms.
- **end:** no pyramidal spike 100–450 ms after the cue (`stops100`).
- **completing-with-end** = complete AND end.
- **silent:** no uncued pyramidal cell spikes within 30 ms (`recruit` false).

**PASS (task definition)**, per design × (U, tau_rec):
- 75% completing-with-end ≥ 5/6;
- 50% completing-with-end ≥ 3/6;
- 25% silent 6/6;
- single-cell silent 4/4.

**PASS-strict** additionally requires unrelated cues silent 4/4 and no event with non-member spikes. Contaminated events (more than 60 spikes in the 1.5 s before) are excluded, as before.

## Predictions (probability that the statement is true)
- **P1:** OFF replay (a) 512/512, Δt 0: 97%. (b) identical 247 spikes: 92%. (c) U = 0 identical: 90%.
- **P2:** single cell, ON: the EPSP ratio n/1 follows the predicted x_n within ±10% (relative) for n = 2..10: 75%. The 1 s probe is ≥ 0.9 of the first EPSP: 80%. OFF: all 10 EPSPs within ±5% of the first: 85%. (Summation of tails at 50 ms ISI and conductance-based driving force may bias the ratios.)
- **P3:** BASE and CASC, every grid point:
  - 75% count equals the OFF count (6/6 and 5/6): 75%;
  - 50% completing 0/6: 95%;
  - every completing event ends within 100 ms: 95%;
  - 25%, single-cell and unrelated cues silent: 90%.

  Reason: members fire about 1 spike per event and events are 9 s apart. x recovers to ≥ 0.99999 before every event, and within an event each cell fires once, so STD barely acts. Spike times can still differ slightly (x is not exactly 1).
- **P4:** PASS for BASE/CASC at any grid point: 5% (the 50% target fails).
- **P5 (E20, diagnostic):**
  - every completing event ends within 100 ms at U ≥ 0.4: 55%; at U = 0.2: 25%;
  - 75% completing-with-end ≥ 5/6 at U ≥ 0.4 (any tau): 50%;
  - 50% ≥ 3/6 at U ≥ 0.4: 45%;
  - 25% silent 6/6: 50%;
  - PASS at ≥ 1 grid point: 35%.

  NMDA (r = 1.0) is not depressed and NES has interneurons and 79 non-member pyramids, so I expect worse than the reduced model.
- **P6:** U matters more than tau_rec. Across the E20 grid, the number of PASS criteria met changes more along U than along tau_rec: 65%.
- **P7:** no compliant design (BASE/CASC) passes; if anything passes, it is E20: 90%.

## Resources
- **Instances:** 2 own instances of the STD build (`std_nes/instances/k0`, `k1`; API ports 8400, 8410; NES 8402, 8412), at most 3 sims each, so at most 6 concurrent sims (about 10 cores including idle NES; limit 16).
- **Restarts:** an instance with NES RSS above 10 GB is restarted between waves.
- **Cleanup:** every simulation is deleted in `finally` (runner code). Models are read-only symlinks to the linefix-instance model files.

## Not done
- NetMorph unchanged: STD is a simulator setting, not a model-file field.
- No push, merge, emails or Drive.
