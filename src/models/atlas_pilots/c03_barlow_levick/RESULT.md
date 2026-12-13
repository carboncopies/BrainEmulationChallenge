# c03 Barlow–Levick detector without a cable model: result

**Task tmxkk7nf6op, 2026-12-12.** John's decision was to try #03 without a cable model before asking Randal for one.

## 1. Verdicts

| scope | verdict | why |
|---|---|---|
| **Strict #03** (Atlas: delay embodied in dendritic morphology) | **PASS (strict cable v2, 2026-12-12)**; no longer BLOCKED | Built outside NES as a passive cable plus LIF soma, with the delay from the cable only. All 19 preregistered gates pass, including the 7 cable-only items: `cable/RESULT_strict_v2.md`. v1 failed on held-out C3 (`cable/RESULT_strict.md`). Earlier status: BLOCKED in NES, because LIFC cells are single-compartment. |
| **Surrogate, as preregistered** (V, V12, ARR) | **FAIL** | C1b, C1c (and so C1f, C5c) and the C3 band fail, all at the fast edge of each band. C1a, C1d, C1e, C3 "moved", C4a, C4b, C5a and C5b pass. |
| **Surrogate, deviation D1** (veto-centred Vc, V12c, ARRc; fixed before any sim) | **FAIL, on C3 "moved" only** | Vc gives a full veto on the whole band (rate 0, DSI 1.00), and ARRc gives null 0 with interrupted motion restored. But V12c still vetoes Δt = −8 at 0.26 of peak. |

- **Both FAILs were predicted before any sim** (P12; 12 of 12 predictions hit; 120 of 120 criterion verdicts match the stand-in). They are not surprises about the mechanism.
- **The criteria cannot all be met together.** With 1 ms input jitter and a 10 ms GABA decay, the veto is 10 ms wide and its fast edge is about 3 ms soft. The preregistered band [−10, −7] and the "moved by 4 ms" check need a veto at most 4–5 ms wide and only 1 ms soft at the edge.
- **The mechanism itself works in NES.** That covers the null-direction veto (not modulation), its locality in interrupted motion, the controls, and the speed failure regimes. Details are in §2.

## 2. What the surrogate shows (functional, point-neuron level)
1. **A veto, not modulation.** Inside the veto set the output fires on 0 % of trials (V from −14 to −10; Vc from −13 to −5). The weak-inhibition control Vh at 15 nS still fires on 43–62 % of null trials. With no inhibition, E0 is not direction-selective (null ≈ pref). Since the same scorer separates the three, "inhibitory conductance sufficient to veto, not just modulate" (Atlas build.pathwayTarget) is testable on point neurons, and it is met.
2. **Direction selectivity:** DSI(±8) = 1.00 for Vc and 0.80 for V. V is weak because Δt = −8 is its own edge.
3. **The veto is local** (Barlow & Levick's sequential-stimulation logic).
   - Null motion over 3 positions is vetoed: ARRc 0 spikes vs 3.78 preferred; ARR 0.29 vs 3.74.
   - Removing the middle position restores the response: 0.97 to 1.04 of A alone. So A's subunit is vetoed only by its neighbour B.
   - Preferred motion gives 2.0 × A, because both subunits fire.
4. **Speed regimes.**
   - Every build shows a high-speed failure, where the inhibition arrives after A's spike, and a low-speed failure, where the GABA decays before A arrives.
   - The veto set is 10 ms wide in each, contiguous, and placed by the stamped delay: fast edges at −9, −12, −5 and −10.
   - The 4 ms held-out shift moves the fast edge by 3 ms (V → V12) and by 5 ms (Vc → V12c) (edges read on the 1 ms Δt grid).
5. **Vm signature (C6): this is the falsifier.**
   - The somatic IPSP from the inhibitory arm is −2.236 mV with a 2.1 ms rise at every stamped delay; only the latency moves (exactly +4.00 ms from V to V12).
   - A passive cable would make the later (more distant) IPSP slower and smaller.
   - So the build matches the Atlas falsifier word for word: "same functionality, different innards".
6. **NES matches the Python stand-in:**
   - spike counts agree in 98.2–98.3 % of trial × cell pairs per seed;
   - interneuron spikes agree exactly (1320/1320 and 150/150);
   - first-spike times agree within 0.1 ms.

## 3. Why the surrogate's FAIL is a criteria problem, not a build problem
- **The preregistered build V.** It put the GABA onset 8 ms after A's AMPA onset. A spike needs about 2 ms of AMPA, so inhibition stops A's spike only for Δt ≤ about −8. Jitter (σ 1 ms on each input, so about 1.4 ms on Δt) then spreads that edge over Δt −9 … −6.
  - The band [−10, −7] puts its last two points on the slope.
  - V12 has the same problem 4 ms later.
- **D1 moved the veto 3 ms earlier, so the band sits inside it.** That fixes C1. But the veto set (10 ms wide, set by the 10 ms GABA decay at E_GABA −75 mV and G_I 40 nS) then reaches −5 … −14.
  - A 4 ms held-out shift puts the V12c fast edge at −10.
  - Δt = −8 is 2 ms inside the soft edge, so it stays partly vetoed (0.26).
- **Ways the criteria and design could be made jointly feasible.** These are for a future preregistration only; none was tried here, because that would be retuning after seeing data:
  - a held-out shift ≥ 6 ms (e.g. D_eff 8 → 14);
  - a "moved" probe at the old fast edge + 2 ms rather than at the old design speed;
  - a band defined relative to D_eff (e.g. [−D_eff − 2, −D_eff + 1]);
  - shorter GABA decay (about 5 ms), which narrows the veto but makes it weaker at the slow end.
- **Process lesson:** c02 F6 recurs. The offline check of criterion feasibility came after the criteria were frozen. It should come before (PROTOCOL_FEEDBACK_c03 G1).

## 4. Which Atlas criteria the surrogate can test, and which need a cable or dendritic model
**This list is the input for the ask to Randal.**

### 4a. Testable with NES point neurons (done here)
| Atlas item | how it was tested | result |
|---|---|---|
| Directional veto, "veto, not just modulate" (build.pathwayTarget) | C1 rate criterion + Vh and E0 controls | met for Vc; band-edge FAIL for V |
| Signed-delay suppression surface from paired flashes (proposed_evaluation 1) | Δt −20 … +20 × 90 trials, 8 builds | done (`runs/score_pooled`) |
| Null-motion interruptions (proposed_evaluation 1) | 3-position array, 4 conditions | met (C4a, C4b) |
| Low- and high-speed failure regimes (proposed_evaluation 1) | C2 veto set and edges | present for all builds |
| "Keep threshold nonlinearity and inhibition kinetics as separate components" (optimizer_plan 2) | GABA kinetics, E_GABA and G_I are separate design values; threshold in the LIFC cell | satisfied by construction |
| The falsifier itself: "point neuron with inhibitory synapse + delay (hard coded)" | builds V, V12, Vc, V12c, Vh | built, and characterised by C6 |
| The falsifier's missing signature: "will lack the dendritic low-pass signature" | C6: IPSP rise and amplitude invariant with delay | confirmed (2.1 ms, −2.236 mV at every delay) |

### 4b. Needs a cable or dendritic model (NOT TESTABLE in NES LIFC)
| # | Atlas criterion (source in circuits.json id 3) | what a model needs to test it |
|---|---|---|
| 1 | Latency of the inhibitory signal grows with branch distance (identifying_data; proposed_evaluation 2) | multi-compartment cell with axial resistance; inhibitory synapses at known path distances; Vm at the integration site |
| 2 | Attenuation grows with branch distance (identifying_data; proposed_evaluation 2) | same as 1, plus somatic or branch Vm amplitude per site |
| 3 | Dendritic low-pass signature: rise time grows with distance (scoring.expected "Dendritic low pass"; falsifier) | same as 1; per-compartment Vm at ≤ 0.1 ms |
| 4 | Length and diameter interventions shift the veto as cable theory predicts (falsifier; proposed_evaluation 2; why_structure_is_not_enough) | editable compartment geometry (length, diameter) between runs; output spikes and Vm |
| 5 | Joint fit of Rm, Ri and Cm to Vm and spikes, with geometry fixed and no free delay parameter (optimizer_plan 1) | per-compartment Rm, Cm and axial Ri as fit parameters; no OnsetDelay stamp on the inhibitory path (delay must come from the cable) |
| 6 | Location dependence of shunting: inhibition on the path between excitation and soma vs distal (implied by "delay signal → turns inhibitory at receptor"; Barlow–Levick veto as shunting) | synapse placement per compartment; E_GABA near rest; Vm at several sites |
| 7 | Branch Vm recordable at several sites, matching the Atlas release "Vm, EM" (scoring.released; identifying_data "intracellular voltage along the dendrite") | Vm recording per compartment, and a morphology (EM-like reconstruction) to place compartments on |

- **What would make the strict build "BLOCKED → buildable"** (Atlas blockers: "Row shouldn't be scorable until delay is visible in the morphology"):
  - NES support for a passive multi-compartment cell, at least an axial-coupled chain of compartments with per-compartment Rm and Cm, an axial Ri and synapses targeted per compartment;
  - Vm recorded per compartment.
  - The existing BSNeuron `Vm_mV` recording, read through `GetRecording`, worked well per cell. Per compartment would be the natural extension.
- **Questions for Randal:**
  - (i) Does NES, or a planned NES version, have axial coupling between compartments of one cell?
  - (ii) If not, would SPEC_03 option (b) count: grow the inhibitory arm with NetMorph, so that NES sets the onset delay from axon path length / conduction velocity (`Simulation.cpp:305`)? SPEC_03 estimates about 1 day. It would test latency vs distance (item 1) but not attenuation or low-pass (items 2–3).
  - (iii) For option (c), a passive multi-compartment class in NES (SPEC_03: weeks, his decision), is it worth doing; or would he accept an external passive-cable solver (for example NEURON-style compartments) for #03 only, with NES used for the rest of the ladder?

## 5. Protocol gaps found (detail in PROTOCOL_FEEDBACK_c03.md)
- G1: criteria feasibility is not checked offline before they are frozen. This is the second pilot in a row (c02 F6).
- G2: there is no rule for scoring a held-out parameter whose effect is smaller than the tuning width.
- G3: "per seed" is defined for C1 only; C4a fails on seed 3 alone.
- G6: the usage % is still not visible to the agent (c02 F1).

## 6. Files
- **Preregistration and design:** PREREG.md, PREREG_design.md, DEVIATIONS.md, criteria.json, design.json, protocol.py.
- **Offline model:** offline/ (stand-in, scans, predictions).
- **Runs:** runs/ (raw data, scores, speed.json), analysis/vm_nes.json.
- **Scorecard and assumptions:** SCORECARD.md; step3/STEP1_ASSUMPTIONS_c03_v1.{json,md}; step3/profile_c03.json.
- **Cost:** COST_LOG.csv.
- **Feedback:** PROTOCOL_FEEDBACK_c03.md.

## 7. Follow-up (2026-12-12, task tmxknn6yv5k)
A standalone passive cable prototype (NEURON 9.0.2 plus an independent numpy solver, validated against analytic cable solutions) now computes all 7 cable-only criteria of §4b, on a ball-and-stick cell and on a NetMorph-grown cell. See `cable/RESULT.md`. Its §5 replaces the Randal questions in §4b with updated ones.

## 8. Strict #03 resolved (2026-12-12, tasks tmxknnyavx5 and tmxkv2c03cable)
- **Status:** #03 is no longer BLOCKED. The strict build runs in the standalone cable model (`cable/strict_sim.py`): distal excitation, with a shunt on the path between it and the soma, and no stamped delay.
- **v1 (`cable/RESULT_strict.md`): FAIL, 17 of 19.** The one-number held-out predictor missed one edge of the d 0.6 µm geometry.
- **v2 (`cable/RESULT_strict_v2.md`): PASS, 19 of 19.** A two-edge cable predictor was applied to new held-out geometries with gE ≤ 50 nS: HD (d 0.65) and HL (L 825).
  - HD: fast edge +1 vs predicted +1.0; slow edge +4 vs predicted +4.75.
  - HL: fast edge +1 vs predicted +2.0; slow edge +2 vs predicted +3.75.
- **Caveats:**
  - HL passes at the margin and does not rule out a stamped delay; HD does.
  - The Atlas-literal wiring (distal inhibition travelling inward) remains marginal (DSI 0.78).
  - NES cannot yet host the cell; the hybrid route is in `cable/RESULT_strict.md` §5.

