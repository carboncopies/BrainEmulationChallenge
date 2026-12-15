# ampa-unitary-I: the unitary CA3→CA3 EPSP in NES vs the literature (2026-12-15)

Option I, approved by John on 2026-12-15. Draft by John's AI. Nothing emailed or pushed.

**Run**
- Preregistered before the run: `PREREG.md`, SHA-256 `598ab797…c46b64a` (`PREREG.sha256`, checked by `run_all.sh` before it starts).
- Stack: NES master ba758ff6a, API 8c0cd092c, PythonClient 8b3c6f8.
- Instance: own, on ports 8730–8734, shared Admonishing login, default storage. It was stopped by the exit trap.
- Size: 1 simulation, 76 cells, 84 receptors, 300 ms at dt 0.1 ms. Instance up for 6 s; NES CPU 25 s.

**Output**
- NES model: **`/var/lib/BrainGenix/NES/Admonishing/Models/au-unitary-20261215-115535`**
- Measures: `run/result.json`. Vm traces: `run/vm.npz`. Log: `run/run.log`.

## Answer

**At the recipe's conversion weight (0.2), NES reproduces the measured CA3 unitary EPSP. At weight 1 it is about 5× too large.** The "4×" finding in the literature file therefore applies only to weight 1.

| pair (recipe template: AMPA 0.98 nS + NMDA 0.55 nS per synapse, delay 1.1 ms) | EPSP (mV) | effective peak AMPA g per pair (nS) | literature |
|---|---|---|---|
| 1 synapse, weight 0.2 | **0.358** | 0.196 | inside the IQR 0.33–1.08 mV (Sammons 2024) |
| 1.71 synapses (grown mean), weight 0.2 (E, linear) | **0.606** | 0.335 | ≈ median 0.66 mV; g inside 0.25–0.5 nS per pair |
| 2 synapses, weight 0.2 | **0.715** | 0.392 | inside the IQR |
| 1 synapse, weight 1 | 1.772 | 0.98 | 2.7× the median, above the IQR |
| 1.71 synapses, weight 1 (E) | 3.03 | 1.68 | 4.6× the median |
| 2 synapses, weight 1 | 3.497 | 1.96 | 5.3× the median |

The EPSP shape is the same at every weight:
- time to peak 5.8 ms after onset (6.9 ms after the presynaptic spike, including the 1.1 ms delay);
- 10–90 % rise 3.2 ms;
- decay to 1/e 15.1–15.3 ms.

**Weight that gives the measured 0.66 mV** (amplitude per unit of weight × synapses = 1.772 mV):
- 1 synapse: **0.37**;
- the EM mean of 1.12 synapses: **0.33**;
- the grown mean of 1.71: **0.22**;
- 2 synapses: **0.19**.
- The measured IQR (0.33–1.08 mV) corresponds to weight 0.11–0.36 at 1.71 synapses.
- Weight and PeakConductance are interchangeable below the cap (P4). So the equivalent statement is: at weight 1, an AMPA conductance of **0.21 nS per synapse** (4.3 pS per receptor × 49, or about 10.5 receptors × 20 pS) would match.

Both literature criteria point the same way:
- The model EPSP of 0.66 mV corresponds to a per-pair g of 0.36 nS.
- That g sits inside the measured 0.25–0.5 nS per pair (Watson 2024 0.37–0.40 nS, room temperature; Sasaki 2012 0.45 nS).

## Preregistered predictions (all PASS)

| # | prediction | result |
|---|---|---|
| P1 | NES within ±5 % of the stand-in; times ±0.3 ms; decay ±10 % | **PASS**: amplitudes within 0.006 %; t_peak, rise and decay identical to 0.1 ms |
| P2 | n2/n1 1.95–2.02; w1/w0.2 4.8–5.05; no postsynaptic spike | **PASS**: 1.994 and 4.945; 0 spikes in 38 pairs |
| P3 | NMDA adds 2–5 % at rest | **PASS**: 2.8–3.2 % |
| P4 | 4 pS × 49 at weight 1 = 20 pS × 49 at weight 0.2, within 1 % | **PASS**: identical (ratio 1.0000) |
| P5 | weight 0.2 inside the IQR; weight 1 is 2.7–5.3× the median | **PASS** (table above) |
| P6 | matching weights 0.37 / 0.22 / 0.19 for 1 / 1.71 / 2 synapses | **PASS**: 0.372 / 0.218 / 0.186 |
| P7 | EPSP faster than measured (reported only) | as predicted: t_peak 5.8 ms vs 6–12 ms; 1/e decay 15 ms vs a 61 ms duration (Debanne 1995) |

- **Linearity check:** amplitude ÷ (w × 1.772) runs 1.0135 → 1.0000 from w 0.05 to 1. That is about 1 % sublinear at high weight: the driving force falls as Vm rises.
- **Readback from the saved model:** every AMPA receptor has G 0.98 nS and every NMDA receptor 0.55 nS (equivalence pairs: 0.196 / 0.11 nS). All delays are 1.1 ms. Weights are as set.
- **Deviation from the PREREG:** the run used cores 40–47, not 56–63, because 56–63 are taken by the c12 job. This does not affect any prediction.

## Consequences (E, estimates only; no further runs)

**1. What the 4× really means.**
- The recipe's structural value (49 × 20 pS) at the conversion weight 0.2 is a literature-matched *unpotentiated* CA3 synapse.
- Randal's reading, "weight 1 = maximum after early LTP", makes a fully potentiated pair **4.9× its unpotentiated strength** (1.772 / 0.358).
- So the profile needs one of these:
  - (a) **Keep PeakConductance; declare weight 0.2 = unpotentiated, matched to the unitary EPSP (this run), and weight 1 = 5× potentiation.** The 5× needs a literature reason. We have not yet looked up the measured LTP ceiling of CA3→CA3 unitary synapses. If it is well below 5×, the weight cap would have to be lower than 1 for AMPA, and stated.
  - (b) **Rescale at conversion** (receptor count or pS), so that weight 1 = the measured unitary value. This is structure-derived and matches "PeakConductance from structure". But every excitatory number below shrinks 4.6×.
  - (c) Keep it as it is and declare it a compensation. This is the weakest option, because the run shows the build value already fits the data.
- **Recommendation for John to put to Randal: (a).** It needs no code change, and it keeps morphology and function tied.

**2. E and I are calibrated at different weights.**
- GABA_A matches the literature at weight 1 (0.8 nS per contact, B-09; the literature file §2a).
- AMPA matches at weight 0.2.
- So "set GABA to weight 1" (COMP-09 step 1) and "AMPA at weight 1" are not the same biological state. Any E/I statement should say at which weights it is made.

**3. G_needed** (16 nS; 19 nS for all members; plan §0, measured on V2T140 with build-strength GABA):
- = **44–52 coincident unpotentiated, literature-sized pairs** (16–19 / 0.365 nS);
- = 9.5–11 weight-1 grown-mean pairs (1.68 nS).
- The platform draft cites 10–50 coactive inputs to reach threshold (Cash & Yuste 1999). 44–52 is at the top of that range. With a 20 mV gap to threshold and a 0.66 mV unitary EPSP, about 30 perfectly synchronous inputs would be needed (linear). The re-measured G_needed with GABA at weight 1 (R2) should be stated in both units.

**4. Recall by recurrent completion (B-01: p·c·(K−1)·G_pair ≥ G_needed, G_needed 16 nS, c 0.75):**

| G_pair | p 0.131 (grown) | p 0.24 | p 1 (all-to-all) |
|---|---|---|---|
| 0.365 nS (unpotentiated, data) | K ≥ 448 | K ≥ 245 | K ≥ 60 |
| 1.68 nS (weight 1, 5× potentiated) | K ≥ 98 | K ≥ 54 | K ≥ 14 |

- With unpotentiated, literature-sized pairs no memory can be recalled in a 128-cell network, even all-to-all at K/N 0.46.
- Even at 5× potentiation, K/N ≥ 0.10 (13 cells) needs p of about 1. This is why the plan's §4.2 cases need 9–22 synapses per pair.
- So the example depends on potentiation. **The size of the potentiation ceiling becomes the key literature value**, more than the build conductance. The scaled-down network (C of about 17–27 recurrent inputs per cell, against 14,300 in tissue) is the structural reason, and it has to be declared. CA3 tissue recall uses many more, weaker inputs.

**5. B-05 / CAP-03 balance, in data units (divide weight-1 AMPA by 4.6–4.9):**
- **Grown excitatory input:** a mean of 25–31 nS at weight 1 becomes **5.1–6.7 nS unpotentiated**. The p99 of 213–332 nS becomes 43–72 nS.
  - The recruited CA3 SWR excitation (22–31 nS, Hájos 2013) corresponds to 60–85 unpotentiated pairs firing together.
- **CAP-03:** E_max 240 nS at weight 1 = **49–52 nS of unpotentiated-equivalent g**. Against I of about 97 nS (B-05 at GABA weight 1), that gives E/I ≈ 0.5–0.54. This is at the top of the E/I recruited in CA3/CA1 events (0.2–0.5; Hájos 2013, Gan 2017, Atallah 2009).
  - So "2.45 at weight 1" equals about 0.5 in data units. That is a stronger reason for CAP-03 than LIFtest.py, and it can go in the profile once (a) is accepted.
- **CAP-03b balancing:** unchanged in nS at weight 1. Only the cells above E_max are trimmed, which is 1–4 cells per network at 240 nS.

**6. Timing caveat (P7).**
- The model EPSP decays in 15 ms against a measured duration of about 60 ms, because τm is 10 ms in the model and 50–61 ms measured (LIT_GAPS 4a).
- So temporal summation across a theta-length cue window is underestimated. Inputs must arrive within a few ms to sum.
- This is a separate profile item (Cm/Rm), not changed here.

## Files
In `randal_dec15/ampa_unitary/`:
- `PREREG.md`, `PREREG.sha256`
- `standin.py`, `prereg_predictions.json`
- `run_au.py`, `run_all.sh`, `inst_au.sh` (a copy of `a2_stack/inst_a2.sh` with ports 8730–8734, cores 40–47)
- `run/result.json`, `run/vm.npz`, `run/run.log`

Local commit: `wt/bec-autoassoc`, branch autoassoc-prep-2026-12-15 (not pushed).
