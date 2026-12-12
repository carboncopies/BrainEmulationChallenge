# SPEC 01: XOR (anchor)

Source: `circuits.json` id 1 (Atlas, 2026-12-11). Status: draft spec, 0 sims. "Atlas:" marks text taken from the Atlas; everything else is our proposal.

## What it is

- **Family and axis:** Intro, Architecture Depth rung 1. No parents. Children: #02 Reichardt and #06 Line Attractor.
- **Atlas:** "A static non-linear separator with a hidden unit. This is the non-temporal anchor." A hidden node makes the linearly inseparable function possible.
- **Atlas build:**
  - 4 regions (PyrIn, Int, PyrMid, PyrOut).
  - Pathway target: "ConnectionGPeakSum per pre-post pair ≥ single-spike suprathreshold" (type: threshold).
  - Mode: hybrid (grow + stamp), function connectivity-guaranteed, readiness buildable.
- **Atlas scoring:**
  - Model class: point neuron with threshold.
  - Released: spike timing (rasters) for all 4 cases. Withheld: Vm, EM, connectome.
  - No intervention; minimum trial 100 ms; trial order not scored; metric type functional.

## What success means (measurable)

1. **Truth table on held-out trials.** For each case 00, 01, 10 and 11, give at least 30 repetitions with 100 ms trials, spaced well below the fatigue cap. Read out the PyrOut spike count in a declared window, for example 5–40 ms after input onset.
   - PASS if 01 and 10 fire, and 00 and 11 stay silent, in ≥ 95 % of trials each (threshold proposed by us).
   - Report the false positives on 00/11 and the false negatives on 01/10 separately (Atlas proposal).
2. **Robustness (Atlas proposal):** the same holds with held-out input amplitudes (±20 %) and input timing jitter (±2 ms). These ranges are ours.
3. **Falsifier (Atlas):** a single threshold unit with no hidden layer, built and scored under the same protocol, must get at least one of the 4 cases wrong.
   - Build it as a matched null: PyrIn connects to PyrOut directly, with weights fitted to the best possible 3 of 4. PASS for the protocol if the null fails.
4. **Hidden-unit evidence (Atlas, separate evidence condition):** the PyrMid and Int Vm or spikes show which mechanism computes the disagreement.
   - Report it; it is not a gate. The Atlas says the biology paper (Gidon 2020, dendritic dCaAP) is "computational analogy only".
5. **Structure gate:** every pathway the design uses has a grown pre-post pair with summed peak conductance at or above the single-spike threshold (the Atlas pathway target). Measure it from the NetMorph synapse list, with a threshold from a 1-cell calibration run.

## Build plan (PROTOCOL steps)

- **Step 2, reference values:** few values are needed. These are the LIFC neuron parameters (NES defaults, as in Pong) and the AMPA/GABA kinetics. No tissue statistics are gated: XOR is a designed anchor, not a biological circuit.
- **Step 3, assumptions file:** `STEP1_ASSUMPTIONS_XOR_v1.json`, with about 8 entries: the truth-table gate, the null gate, the pathway gate, the decision window, the trial spacing and the fatigue setting.
- **Step 4, mode:** hybrid, as the Atlas says.
  - Grow the reservoir from the existing BEC config: `src/models/xor_lifcnm/nesvbp-xor-res-sep-targets` (4 discs, about 10 cells per region, about 40 cells in total).
  - Stamp the weights.
- **Step 5:** reuse that config unchanged at first. Check with the contact counter (`RN/faster_path/B_hybrid`) that each needed pathway has suprathreshold pairs. Only regrow, or raise D_synmax within its limits, if it does not.
- **Step 7, weights by design:**
  - Use the standard 2-layer XOR. One PyrMid group computes OR. An Int group computes AND and inhibits PyrOut. PyrOut = OR − AND.
  - The weights follow from the calibrated single-spike threshold. Program them only on existing grown pairs, with the Pong transplant rule (`bec-pong src/models/pong_netmorph/pong_transplant.py`).
  - Check the timing offline first. AND inhibition must arrive before OR excitation, or within the PyrOut integration window. This is the same "GABA too late" problem we measured on CA3 (interneurons fired at 6.2 ms against 4.5 ms).
- **Step 8:** NES runs of all 4 cases × 30 reps × 3 grown seeds, plus the null build.

## Which simulator

- **NES (LIFC):** the scored runs. About 40 cells, so each run takes seconds to minutes.
- **Fast pre-design:** a Python LIF stand-in, like `dp_spiking.py` (double pendulum) or the `LIFStandIn` in `~/pendulum_work/harness/pend_nes_harness.py`. Use it for the threshold and timing design, then confirm in NES. In the pendulum work, NES came out 1.69× steeper than the stand-in, so budget one calibration run.
- **dev_frame:** this is the task, worktree and agent process repo (`~/dev_frame`), not a simulator. It fits for organising the work, not for running it.

## Estimated cost

| Item | Estimate |
|---|---|
| Growths | 3 seeds of about 40 cells: minutes each (0.106·N^2.14 s gives about 5 min uncontended; more under load). |
| NES sims | About 10: 1 threshold calibration, 3 seeds × (design + null), and 1–2 robustness runs. Each is under 5 min. |
| Wall time | About 0.5 day, including the spec review. |
| Usage | Low: one Sonnet worker and an Opus review. |
| Risk | Low. BEC already has XOR examples (xor_bs, xor_sc, xor_scnm, xor_lifcnm), and Pong's 64-case truth table passed with blind weights. |

## Hands on to children

- **#02:** the threshold coincidence unit and the trial protocol.
- **#06:** the hidden-unit vocabulary.
- The Atlas lists no proposed-path block that inherits #01.
