# B-05 conductance gate and FatigueThreshold (2026-12-11)

This answers your Dec 11 email, items B-05 (your option a) and Fatigue. The entries are in `STEP1_ASSUMPTIONS_v3.json` (readable copy `STEP1_ASSUMPTIONS_v3.md`), built from v2, which is unchanged. No simulations were run for this note; the only computation was an offline read of the V2T140 NES model file.

## 1. B-05: gate on total inhibitory conductance (proposal)

**Per-contact GABA conductance (new entry B-09, our proposal): 0.8 nS** peak conductance per inhibitory contact per presynaptic spike.

| source | what it measured | per contact |
|---|---|---|
| Szabó et al. 2010, Eur J Neurosci (mouse **CA3**, paired recordings) | PV basket→pyramid uIPSC 275 ± 85 pA at −65 mV, CsCl pipette, room temperature. Our arithmetic: E_Cl ≈ −12 mV, so ≈ 5.2 nS per connection. CA3 pairs have 2–6 contacts. | **0.9–2.6 nS** |
| Kraushaar & Jonas 2000, J Neurosci (rat DG, 34 °C) | quantal conductance 1.7 nS, 3–7 release sites, release probability ≈ 0.5 | **≈ 0.85 nS** expected per spike |
| Glickfeld & Scanziani 2006, Nat Neurosci (rat CA1) | unitary basket→pyramid peak conductance 1.1 ± 0.2 nS (CB1R−, n 26) and 1.2 ± 0.2 nS (CB1R+, n 28) | ≈ 0.1 nS with CA1's 10–12 contacts |
| Buhl et al. 1995, Eur J Neurosci (rat CA1+CA3, sharp electrodes) | unitary IPSP conductance 0.95 ± 0.29 nS (0.52–1.16); EM: 10 and 12 contacts in two CA1 pairs; IPSP reversal −74.9 mV | ≈ 0.1 nS |

- **Verification:**
  - Szabó: values read from the PMC full text (Table 1, pipette and ACSF).
  - Kraushaar and Buhl: read from the abstracts.
  - Glickfeld: read from the PMC Results text. Its 32–34 °C is from a summary of the Methods only.
  - Not verified: the "2–6 contacts" for CA3. It is Szabó's Discussion citing Miles 1996 and Biró 2006. Miles 2–6 is also already in A-09.
  - The E_Cl and per-contact figures are our own arithmetic.
- **Why 0.8 nS:**
  - CA3 and DG voltage-clamp data give about 1 nS per contact. CA1 data give about 0.1 nS, because CA1 pairs have 10–12 contacts.
  - The target is CA3, so we took the low end of the CA3/DG range.
  - The literature spans about 10×. **Randal should choose.**
  - If he prefers the CA1 value (0.1 nS), the reference becomes about 14 nS, and V2T140 already meets that at build strength.

**Gate (B-05, rule decided by Randal):**
- Measure: per pyramidal cell, the summed peak GABA conductance (conductance × weight) of its Int→Pyr contacts, read from the NES model.
- Reference: 140 contacts (Takács floor) × 0.8 nS = **112 nS**.
- **Gate on the mean, in 84–140 nS** (tolerance 25 %, as for A-03 and A-08). Report the 10th percentile, median, minimum and p10/mean.
- The synapse count is now report-only (B-05b): mean, p10, and fraction ≥ 140.
- Randal's tester on BEC main already computes this measure (`g_in.pyramidal.from.interneuron`, added Dec 11). It needs the NES model file, plus `--cell-types <Netmorph folder>` for the type names.

**Compensation (COMP-09):**
- Per-contact model conductance = 112 nS ÷ the recipe's declared mean number of Int→Pyr contacts per pyramid.
- The value is fixed per recipe before scoring and is not re-tuned per network.

| network | contacts per pyramid (mean / p10) | per contact | × tissue | × build (0.16 nS) | p10 total |
|---|---|---|---|---|---|
| **H recipe (128 + 18 int)** | 45.4 / 16.9 | **2.47 nS** | 3.1 | 15.4 | 42 nS |
| V2T140 (128 + 27 int) | 86.2 / 27.7 | 1.30 nS | 1.6 | 8.1 | 36 nS |
| G300W_D013 (300 pyr) | 228 / 76 | 0.49 nS | 0.6 | 3.1 | 37 nS |

- **Where we are now (measured):**
  - Every built GABA contact is 10 receptors × 80 pS × weight 0.2 = **0.16 nS**. Every GABA record in the V2T140 file confirms this.
  - V2T140 totals 13.8 nS per pyramid (p10 4.4). The H recipe has about 7.3 nS.
  - All current nets fail the new gate until COMP-09 is applied.
- **How to apply it:**
  - Scale GABA PeakConductance in a copy of the model file and keep weight 0.2. No NES source change.
  - Raising the weight does not work: NES clips each receptor group at its peak sum, so weights above 1 do nothing, and a high weight removes the room for repeated spikes to add up.

**Consequences:**
1. Each Int→Pyr pair in the H recipe becomes about 7.9 nS, above the 1–5 nS unitary range in tissue. This is the "fewer, stronger" trade Randal described.
2. G_needed (about 16 nS) was measured at build GABA strength, so it must be **re-measured with COMP-09 applied** before the memory feasibility estimate is redone.
3. Inhibition that arrives within about 3 ms vetoed recall in earlier runs. GABA 15× stronger may cut off late recruits in iterative recruitment. This needs one small calibration simulation once Randal accepts the value.

## 2. FatigueThreshold (DYN-03, DYN-04)

- **Value in all our runs:** FatigueThreshold **300**, FatigueRecoveryTime_ms **1000**, for pyramids and interneurons alike.
  - These are the NES Netmorph-build defaults (`NetmorphManagerThread.cpp` LIFCNeuronPars).
  - The V2T140 file has 300 in all 155 neurons.
- **What the code does** (`LIFCNeuron.cpp` spike / check_spiking / Update):
  - Each spike adds 1 to a counter. The counter falls *linearly* by 1 per second, down to 0.
  - While the counter is above 300, the cell cannot fire from synaptic input or spontaneously.
  - Forced cue spikes still fire, and still add to the counter.
  - Setting it to 0 switches the rule off.
  - **Below 300 it has no effect at all.** Runs with it on and off were spike-for-spike identical (calib_g/plateau).
- **Proposal:** declare 300 / 1000 ms and keep it. It is the model's own default, and with the spacing rule below it never acts in recall tests. The G_needed calibration, which ran with fatigue off, is recorded as an exception that is equivalent below the cap.
- **Trial spacing (DYN-04):**
  - Inter-trial interval ≥ max(3 s, s_max × 1 s), where s_max is the most spikes any cell fires in one trial, measured in a pilot trial.
  - s_max seconds bring the counter back to 0. The 3 s floor covers the other slow state: threshold floor (tau 500 ms), slow AHP (300 ms), ADP (300 ms) and NMDA (100 ms).
  - Examples: GABA-on recall about 6 s; GABA-off ablation about 16 s.
  - Every multi-trial run gets an offline fatigue replay. Valid if no cell exceeds 200 at any trial onset; otherwise fatigue is declared as acting.
- **To check:** the Dec 4–5 STDP encoding runs used 180–380 training volleys and may have pushed cells past 300. Replay them before reusing those results.

## 3. Memory-design decisions (Dec 11)
Your Dec 11 memory-design decisions are in v3: GEN-04 (minimum engram 13 cells, K/N 0.10), REC-02 (member if retrieved in >= 80 % of smallest-cue draws), and the new entries REC-04 (iterative rounds in offline estimates) and REC-05 (iterative recruitment). v3 is built by `rescore/make_step1_v3.py`.
