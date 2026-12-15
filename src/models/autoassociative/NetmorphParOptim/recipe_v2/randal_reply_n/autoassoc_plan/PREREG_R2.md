# PREREG R2: re-measure G_needed with COMP-09 inhibition (GABA weight 1 on H′), plus the weight-1 stop test

Written 2026-12-15, before any H′ model exists or any R2 sim. Runs after R1 passes D1. Plan: `AUTOASSOC_PLAN_2026-12-15.md` §1.3, §4.1 and §5 (R2), approved by John (option A, 2026-12-15). PROTOCOL v2.0.1 step 0 and step 8.

Status:
- Randal provisional (2026-12-15): re-measure G_needed after COMP-09; DYN-03 as a guard that must never act.
- **John's proposal, not approved:** the protocol below, the eligibility rule and the predictions.

Basis: the calib_g protocol (`calib_g/PREREG.md`, Dec 7), with the fatigue result from `calib_g/plateau/RESULTS.md`. Changes from calib_g:
- smaller design;
- DYN-04 spacing and replay;
- GABA at weight 1;
- part B, the stop test.

## 1. Set-up
- **Network:** `H′1_w1` (R1 output, seed 63121) for the full curve. `H′2_w1` and `H′3_w1` for a 3-level check.
- **Stack:** new NES and API (build commits recorded), own instance, ≤ 8 cores, trap stop, default storage, John's login.
- **Simulation settings:** ResetMethod as built (ToVm); STDP off; Dt 0.1 ms; seed 0.
- **Fatigue:** FatigueThreshold 300 / 1000 ms kept as built (DYN-03 guard).
- **GABA on** = all GABA groups at weight 1 (as saved). **GABA off** = all GABA groups at weight 0. Same trials in both.
- **Targets:** pyramids whose summed weight-1 Pyr→Pyr AMPA input (sum of g_peak_sum over present pairs) is ≥ 40 nS.
  - On H: 20 / 24 / 25 eligible.
  - Draw 8 with RandomState(crc32('r2-targets-<net>')).
- **Cue pool per target:** presynaptic pyramids in random order (crc32('r2-pool-<net>-<target>')) until the pool's sum is ≥ 40 nS. Pool pairs at weight 1 (CAP-02), every other Pyr→Pyr pair at weight 0. NMDA into the targets is zeroed, as in calib_g (AMPA-only threshold).

## 2. Part A: threshold curve
- **H′1:**
  - levels 5–40 nS in 2.5 nS steps (15 levels) × 4 cue subsets × 8 targets = 480 trials, plus 24 blank trials;
  - cue cells forced over 1.5 ms;
  - random order.
- **Spacing (DYN-04):**
  - a pilot of 20 trials measures s_max;
  - inter-trial interval = max(3 s, s_max × 1 s), rounded up to 0.5 s.
- **Run length:** the protocol runs as consecutive simulations of at most 60 trials each, because the `g_norm` history scan slows long simulations. Each simulation reloads the saved model, so the fatigue counter is reset; the replay still runs over the whole protocol.
- **H′2 and H′3:** levels 15, 20 and 25 nS × 4 subsets × 8 targets = 96 trials each, GABA on only.
- **Definitions** (unchanged from calib_g):
  - fires = at least one target spike within 30 ms of the first cue time;
  - G90 from a logistic fit per target;
  - **G_needed = median G90 over targets, GABA on**; all-members value = the 90th percentile of G90 over targets; G50 and G95 also reported;
  - a trial is valid if no non-cue cell spiked in the 50 ms before onset.

## 3. Part B: does the event stop at GABA weight 1? (plan §1.3)
- **Assembly:** on H′1, the engram_j-style cluster set: cluster seed from the cell with the highest in+out degree, K = 30. All pairs within the set at weight 1 (inside CAP-02; no COMP-06). Every other Pyr→Pyr pair at weight 0.2 (as converted).
- **Trials:** 20 cues of 75 % of the set (random subsets), GABA on, then GABA off. Spacing per DYN-04.
- **Measures (DYN-01):**
  - last pyramidal spike after the cue onset (event end);
  - spikes per uncued member;
  - fraction of uncued members firing;
  - interneuron spikes per trial.
- This is a dynamics check, not a memory test. No completion verdict is drawn from it.

## 4. Validity (DYN-04)
Offline replay of the fatigue counter over all spikes of the whole protocol. The run is valid only if no cell reaches 300 at any spike. Planning target: maximum ≤ 150. If a cell reaches 300, the affected trials are reported as invalid and the run is redone with longer spacing, logged as a deviation.

## 5. Predictions (confidence)
1. G_needed (median G90, GABA on, H′1) in 16–25 nS (70 %); above 19 nS (50 %).
2. GABA-off median G90 in 14–18 nS, within 1.5 nS of calib_g's 16.3 (70 %).
3. GABA-on minus GABA-off median G90 ≥ 2 nS (45 %).
4. 8 of 8 targets reach P ≥ 0.9 by 40 nS with GABA on (75 %).
5. H′2 and H′3: at 25 nS, ≥ 90 % of trials fire (70 %).
6. Blank trials: no target fires (90 %).
7. Replayed fatigue maximum ≤ 150 in every simulation (75 %); never ≥ 300 (90 %).
8. Part B, GABA on: median event end ≤ 30 ms after onset (70 %). GABA off: median event end ≥ 100 ms, i.e. reverberation (60 %).
9. Part B, GABA on: ≥ 50 % of uncued members fire (55 %). Inhibition at weight 1 may veto late recruits, the plan's §1.3 risk.

## 6. Interpretation rules (fixed now)
- **G_needed for O-2's rerun** = median G90 on H′1 (GABA on), and the all-members value. H′2 and H′3 only bound the spread across seeds.
- **G_needed above 25 nS** (outside the plan's predicted range): report to John before O-2 is rerun, since the designs get harder.
- **Part B, if the event does not stop with GABA on** (median end > 100 ms): weight 1 does not give a working stop. Report it, together with the plan's next structural option (weights between 0.2 and 1 with a higher D_IP). Not tuned here.
- One deterministic run per condition. No retuning or second attempt after seeing results. Deviations go to `DEVIATIONS.md`.

## 7. Feasibility check (PROTOCOL v2 G1), before freezing
- The level range 5–40 nS brackets calib_g's curve (fires from 15 nS, 100 % at ≥ 20 nS) plus the predicted rise to 25 nS.
- 20–25 eligible targets exist on H (M, engram_j matrices).
- Part B's assembly at weight 1 reverberated with GABA off in earlier work (stdp_enc, gaba_vm).
- No criterion is a pass/fail gate, so there is nothing to make jointly feasible.

## 8. Cost (E) and limits
- Cost: about 4–6 simulations, 2–4 h wall, 8–15 core-h.
- Limits:
  - one network for the full curve;
  - AMPA-only volley within 1.5 ms;
  - inhibition comes only from the interneurons the cue recruits;
  - the delays are the corrected grown delays (about 1.1 ms).

## 9. Frozen files (sha256, first 12)
See `PREREG_R2.sha` and the git commit containing this file.
