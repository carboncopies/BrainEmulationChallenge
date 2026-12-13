# Standalone passive cable prototype for Atlas #03: result

- **Task:** tmxknn6yv5k, 2026-12-12. It follows c03 (point-neuron surrogate, `../RESULT.md`), whose §4b listed 7 criteria only a cable model can test.
- **Files:**
  - `SOURCES.md`, `PREREG_cable.md` (written before any simulation), `DEVIATIONS_cable.md`;
  - code: `model.py`, `bes.py`, `validate.py`, `criteria.py`, `fit.py`, `netmorph_cell.py`, `explore.py`;
  - data: `results/*.json`, `results/C7_vm_sites_DSH.npz`, `morph/netmorph_cell0.swc`.
- **To rerun:** `.venv/bin/python <script>.py`. Each script runs in under 40 s on one core.

## 1. Verdict
- **The prototype is a valid passive cable model.** NEURON 9.0.2 and an independent numpy backward-Euler solver (`bes.py`) both pass all 5 analytic gates (§3). The largest fine-grid error is 0.5 %.
- **All 7 cable-only criteria are now computable, and each separates the cable from the c03 point-neuron surrogate.** On a ball-and-stick cell and on a NetMorph-grown cell, the cable shows:
  - latency, attenuation and rise time that grow with distance;
  - geometry interventions that move them, and move the veto window, as cable theory predicts;
  - Rm, Ri and Cm recovered with no delay parameter;
  - shunting that depends on its location;
  - Vm at every site.
- **The point neuron with a stamped delay fits the soma Vm within 0.5 % but fails the moment geometry changes or branch Vm is read.** That is the Atlas falsifier, now shown on numbers.
- **Predictions: 13 of 15 hit.** The two misses are C5b (soma-only data also identified Rm, Ri and Cm) and DS-S (a geometry flaw in my preregistration; §2).
- **The main new finding:** in a passive cable, the delay and the attenuation come together. A distal inhibitory input arrives 11 ms later in the veto timing, but at 2 nS it only reduces the soma peak by 39 %. A full veto (≥ 90 %) needs about 50 nS, 100 times A's excitatory conductance. The Atlas pathway target ("delay … and inhibitory conductance sufficient to veto, not just modulate") is therefore a real design tension in a passive dendrite, not a given.

## 2. Criteria (`results/criteria.json`, `fit.json`, `netmorph_cell*.json`)

### C1–C3: latency, attenuation and low-pass vs distance

The ball-and-stick dendrite is 600 µm × 1 µm (L = 1.04 λ). Each row is a single synapse at x; the readings are soma Vm.

| x (µm) | AMPA peak (mV) | onset latency (ms) | time to peak (ms) | 10–90 % rise (ms) | local/soma peak |
|---|---|---|---|---|---|
| 0 (soma) | 1.81 | 0.45 | 5.2 | 2.8 | 1.0 |
| 150 | 1.24 | 1.04 | 7.8 | 4.0 | 1.6 |
| 300 | 0.94 | 1.86 | 11.3 | 5.8 | 2.4 |
| 450 | 0.82 | 2.89 | 13.6 | 6.9 | 3.5 |
| 600 | 0.78 | 3.43 | 14.3 | 7.0 | 5.5 |

| x (µm) | GABA (E −75) peak (mV) | onset latency (ms) | time to peak (ms) | 10–90 % rise (ms) |
|---|---|---|---|---|
| 0 | −1.10 | 0.67 | 10.7 | 5.5 |
| 300 | −0.68 | 2.50 | 18.2 | 9.8 |
| 600 | −0.55 | 4.26 | 21.2 | 10.8 |

- Every measure is strictly monotonic in x, for both transmitters (13 sites).
- **C1 HIT:** tip minus soma time to peak is 9.0 ms (predicted 3–10).
- **C2 HIT:** local/soma ratio at the tip is 5.49, against a threshold of ≥ 5. This is close to the line.
- **C3 HIT:** rise ratio 2.53 (≥ 2).
- The c03 surrogate gave the same IPSP (−2.236 mV, rise 2.1 ms) at every stamped delay.
- The numpy solver matches NEURON at 3 sites: peak within 0.005 %, time to peak within one step (0.025 ms).

### C4: geometry interventions
- **C4a HIT (cable scaling identity).**
  - Doubling the length and quadrupling the diameter leaves L unchanged (1.039). The normalised waveform at x = 0 after a tip pulse is identical (max difference 8 × 10⁻¹³, time to peak identical).
  - The amplitude scales by exactly R∞(4 µm) / R∞(1 µm) = 0.125.
  - A model with a free delay has no reason to obey this identity.
- **C4b HIT.** For a tip AMPA input, soma time to peak:
  - is 14.3 ms at base;
  - falls to 8.5 ms (−40 %) with the diameter ×4;
  - rises to 24.2 ms (+70 %) with the length ×2.
  - Soma peak goes 0.78 → 0.42 → 0.22 mV.
- **C4c HIT.** Doubling the diameter moves the DS-H veto optimum Δt* from −15 to −12 ms (+3). The prediction from the distal IPSP time-to-peak change was +4.3 ± 1.5.

### C5: fit Rm, Ri and Cm with geometry fixed and no delay parameter
- **C5a HIT.** From soma plus 3 dendritic sites (noise 0.05 mV), all 3 starts (×2, ×0.5, mixed) converge to Rm, Ri and Cm within 0.08 %, 0.15 % and 0.33 %.
- **C5b MISS.** Soma Vm alone also recovers them, within 0.26 %, 1.4 % and 0.19 % (correlation Ri–Cm −0.79). I predicted that soma-only data would not suffice.
  - This holds because the synaptic conductances and sites are known. With unknown synapses, branch Vm becomes necessary. That case is untested here, and the next step should test it.
- **C5c HIT: the falsifier.** A point neuron with a free delay, gain and kinetics per input fits the soma traces to within 0.3–0.5 % RMSE of the peak. Its fitted "delays" are 0.5, 0.5 and 2.3 ms, so the cable latency is absorbed into a delay and a slower kernel. Then:
  - **Branch Vm:** its single Vm misses the true input-site Vm by 15–26 % RMSE of the local peak.
  - **Diameter ×2 intervention, tip input:** the truth's time to peak changes by 3.8 ms. The point model, which has no geometry, predicts no change, so it is wrong by 3.8 ms (gate ≥ 1 ms). Its peak error is 18 %, under that 20 % threshold; the gate passed on time to peak.

### C6: shunt location
- **HIT.** Excitation is at 300 µm with shunting inhibition (E = rest, 2 nS); best Δt in [−5, +5]. Soma EPSP reduction:
  - on the path (150 µm): 29.9 %;
  - distal (450 µm): 16.5 %;
  - co-located: 33.6 %.
- The on-path/distal ratio is 1.81 (≥ 1.5), as Koch, Poggio & Torre predict. A point neuron gives 1.0 by construction.

### C7: Vm at several sites
- **HIT.** All 28 sites (soma plus 27 dendritic segments) are recorded in every run.
- In the DS-H trial at Δt*, the largest deviation is 4.8 mV at 544 µm, against 2.3 mV at the soma (ratio 2.09).
- The traces are in `results/C7_vm_sites_DSH.npz`, ready to be "released" as the Atlas data type.

### DS tests (no stamped delay anywhere)
- **DS-H HIT (the Atlas literal design: inhibition travels down the cable).**
  - A's AMPA is at 50 µm. B's GABA (E −75, 2 nS) is at 550 µm, or at 50 µm as the control.
  - The suppression optimum Δt* is −15 ms for the distal input and −4 ms for the control: the cable adds 11 ms. The prediction from the IPSP time to peak was 9.7 ± 1.5 ms.
  - **The delay is now in the morphology:** it changed by 3 ms when only the diameter changed (C4c).
  - **But the veto is weak:** S_max is 0.39 distal vs 0.96 control, and the peak-based DSI at ±8 ms is 0.20 distal vs 0.83 control.
  - **The control is already direction-selective** through GABA kinetics alone (10 ms decay vs 3 ms). DS itself does not need a cable; the cable sets where the window sits.
- **DS-S MISS (Koch–Poggio–Torre design).**
  - A is at 450 µm; a shunt sits on the path at 200 µm or distal at 550 µm. Max suppression is 0.312 on the path vs 0.321 distal.
  - My preregistered geometry was asymmetric: the distal site was 100 µm from the excitation, the on-path site 250 µm. With symmetric distances (exploratory E1: 350 vs 550) it is 0.352 vs 0.321. C6, the preregistered symmetric version, passed.
- **E2 (exploratory): conductance needed for a veto.**

  | g_I (nS) | 2 | 5 | 10 | 20 | 50 | 100 |
  |---|---|---|---|---|---|---|
  | DS-H S_max (distal, E −75) | 0.39 | 0.59 | 0.73 | 0.84 | 0.93 | 0.97 |
  | DS-S S_max (on path, shunt) | 0.31 | 0.54 | 0.70 | 0.82 | 0.92 | 0.96 |

  A veto in the sense of c03 (≥ 90 % suppression) needs about 50 nS of distal or on-path inhibition, against 0.5 nS of excitation. Real DS cells spread inhibition over many synapses close to the excitation (Taylor et al. 2000). A single distal synapse is the weakest arrangement.

### N1: NetMorph-grown cell (`morph/netmorph_cell0.swc`)
- **The cell:** neuron 0 (pyramidal) of our own growth `202611120842`, dendrites only. It has 6 roots, 3,152 nodes and 15.8 mm of dendrite. Maximum path length is 931 µm, maximum electrotonic distance 2.27 λ.
- **Diameters:** NetMorph's Rall model holds. The 3/2-power ratio at the 37 branch points has median 0.998 (p10–p90: 0.87–1.17).
- **Results with AMPA 0.2 nS at 60 terminal and branch sites,** Spearman ρ against electrotonic distance:
  - time to peak 0.99 (predicted ≥ 0.8);
  - soma peak −0.96 (predicted ≤ −0.8);
  - rise time 0.98; onset latency 1.00; local/soma ratio 0.95.
  - Soma time to peak ranges 3.8–24.9 ms. **HIT.**
- **Robustness:** reading the diameter column as a radius (×2 diameters) still gives ρ = 0.97 and −0.93.
- **So a NetMorph morphology can be used directly as the cable for #03.**

## 3. Validation (`results/validation.json`; gates on the fine grid, Δx ≤ 0.01 λ and dt 0.005 ms)

| test | NEURON fine | numpy fine | NEURON production | numpy production |
|---|---|---|---|---|
| V1 steady-state attenuation vs cosh(L−X)/cosh L (max error / V0) | 3.2e-5 | 3.2e-5 | 1.8e-4 | 1.8e-5 |
| V2 R_in vs R∞ coth L = 1418 MΩ | 2.0e-5 | 3.9e-3 | 1.8e-4 | 1.5e-2 (read at 11 µm, I1) |
| V3 charging vs erf(√T) | 1.3e-4 | 5.1e-3 | 2.9e-4 | 2.0e-2 |
| V4 infinite-cable time to peak, X = 0.5–2 | 2.2e-3 | 2.2e-3 | 1.2e-2 | 1.2e-2 |
| V4 peak ratios | 5.6e-4 | 5.6e-4 | 3.0e-3 | 3.0e-3 |
| V5 τ = Rm·Cm | 1.2e-4 | 1.2e-4 | — | — |

- All gates (< 1 %, and < 2 % for V4) pass for both solvers.
- Production settings (d_lambda 0.1, dt 0.025 ms), as used in §2, stay at or under 2 % (predicted ≤ 3 %).

## 4. What works, what does not, and the limits
- **Works:**
  - the validated passive solver;
  - all 7 §4b criteria are computable;
  - NetMorph geometry imports directly;
  - the falsifier is cleanly separated from the cable;
  - total cost about 2 CPU-minutes, so it is cheap to iterate.
- **Does not, or not yet:**
  - The veto is weak in a passive cable at 1:4 excitation-to-inhibition conductance (§2 E2).
  - DS-S as preregistered: a geometry flaw.
  - The soma-only fit was not shown to be insufficient: synapses were known.
- **Limits:**
  - The model is passive only: no spikes and no active dendrites. DS is read on the soma peak; the threshold readout c03 used is not modelled.
  - Parameters are textbook-typical and their sources were not opened (`SOURCES.md`, all `verified: false`). They are not fitted to rabbit DS cells, and Barlow & Levick 1965 has no Vm to fit.
  - Exp2Syn kernels differ from NES LIFC receptor kernels.
  - Each test used single synapses.
  - The NetMorph column 9 unit is assumed (results are robust to ×2).

## 5. How this could plug into NES (input to the questions for Randal)
The data path already exists:
- NetMorph writes node coordinates, parents and Rall diameters.
- Its `.synapses` file records the **postsynaptic dendrite fibre piece ID** for every synapse.

So every synapse can be placed on a compartment without new growth code.

**Three options:**
1. **A passive compartmental neuron class in NES (the strict #03 build in NES).**
   - Per cell: a tree of compartments (parent, length, diameter → C, g_leak, axial g), exactly the structure in `bes.py` (`Tree`, about 40 lines of solver).
   - Per step: one implicit tree solve (Hines ordering, O(n)).
   - Receptors target a compartment index instead of the cell. The soma compartment keeps the LIFC threshold and reset. Per-compartment Vm goes into the existing `GetRecording`. OnsetDelay on dendritic paths is set to 0, and axonal delays stay.
   - The NetMorph cell here has 3,152 sections. Measured in NEURON: 60 runs × 4,000 steps in 33 s, about 0.14 ms per step for one such cell, Python overhead included. At dt 0.025 ms that is about 5.5 s per simulated second per cell, so a 100-cell network of full NetMorph trees would be about 9 min per simulated second, before any optimisation. Coarser compartments (d_lambda already gives 1 per edge here; merging unbranched chains would cut the count several-fold) would help.
  - It is feasible, but it is a real NES change: a new class, RPC fields for compartment targeting and recording, and tests. The validation suite in `validate.py` can be its acceptance test.
2. **NEURON as the reference simulator for #03 only, and other single-cell morphology rungs.**
   - #03 is a single-cell circuit, so the whole strict scorecard can be computed with this prototype now. NES is still used for network rungs.
   - This is the cheapest path. It needs Randal and John to accept a second simulator for scoring.
3. **Reduced kernels in NES:** per-synapse-site delay and kernel fitted from the cable.
   - This is the C5c falsifier: it matches soma Vm but fails branch Vm and interventions.
   - It is useful as a better surrogate, and does not satisfy the strict #03.

**Questions for Randal (replacing c03 RESULT §4b i–iii):**
- (i) Is option 1 acceptable in NES, with `bes.py` and `validate.py` as the reference and acceptance test? If yes, who writes it, given that NES merge requests go through him?
- (ii) Until then, may #03 be scored with NEURON (option 2), with the NES surrogate (c03) as the matched null?
- (iii) Is the NetMorph postsynaptic fibre piece ID the intended handle for synapse placement, and is column 9 of the node files the diameter (µm)?
