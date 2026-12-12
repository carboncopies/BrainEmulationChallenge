# SPEC 03: Barlow–Levick detector

Source: `circuits.json` id 3 (Atlas, 2026-12-11). Status: draft spec, 0 sims. "Atlas:" marks text taken from the Atlas; everything else is our proposal.

## What it is

- **Family and axis:** Intro, Morphological Detail rung 1. Parent: #02. No children in the 25-circuit map. It is inherited by the "Dendritic computation" proposed path (3 nodes) and by roadmap block `dendrite.passive-cable`.
- **Atlas:** "The delayed arm is implemented as an inhibitory signal traveling through a passive cable rather than as a scalar edge delay." The delay changes sign and moves from an edge parameter into morphology.
- **Atlas build:**
  - Architecture identical to #02, with an inhibitory label on the long arm.
  - Pathway target: the delay difference as in #02, plus "inhibitory conductance sufficient to veto not just modulate" (two-sided and threshold).
  - Mode: stamp (as #02).
  - **Readiness: BLOCKED.**
- **Atlas blocker:** "Needs patch clamp to measure Vm. With delay stamped, GT can be recreated by a point neuron. Row shouldn't be scorable until delay is visible in the morphology."
- **Atlas scoring:**
  - Model class: passive multicompartmental cable.
  - Released: Vm and EM. Withheld: connectome.
  - Metric type: structural.
  - Expected: the same raster as Reichardt, plus a dendritic low-pass Vm signature, with the inhibitory signal lagging.
  - Falsifier: a point neuron with an inhibitory synapse and a hard-coded delay. It has the same function but different internals.

## What success means (measurable)

1. **Function: directional veto.** Use the #02 paired-input protocol, Δt from −20 to +20 ms, at least 30 repetitions.
   - The output responds in the preferred direction and is vetoed (≤ 10 % of preferred) in the null direction.
   - The veto must abolish spikes, not just reduce them. That is the Atlas "veto, not modulate" condition.
   - Also run null-motion interruption trials (Atlas proposal).
2. **Mechanism: delay from the cable** (Atlas, the strict criterion).
   - The latency and attenuation of the inhibitory signal at the integration site grow with branch distance.
   - Changing branch length or diameter shifts the tuning in the direction cable theory predicts.
   - Branch Vm shows a low-pass signature, with rise time and attenuation rising with distance.
   - Fit the membrane and axial parameters jointly to Vm and spikes. Do not let a free delay parameter absorb the morphology (Atlas optimizer plan).
3. **Falsifier (Atlas):** the point neuron with a stamped inhibitory delay. It must match the rasters but fail criterion 2 (wrong Vm signature, no response to length or diameter changes).
4. **Low- and high-speed failure regimes** are reported (Atlas proposal).

## Feasibility with our tools (the main issue)

- NES LIFC neurons are single-compartment. Randal said so for CA3 on Dec 7: "LIFC cells are single-compartment, so location doesn't change the effect". In the NES source we found no axial coupling or passive-cable code in the BallAndStick, SimpleCompartmental or LIFCompartmental classes (a grep for axial, cable and coupling found nothing relevant).
- **So criterion 2 cannot be met in NES as it is.** This is why the Atlas marks #03 as blocked.
- **What NES can do now:**
  - **(a) Surrogate (= the falsifier build):** #02 with the long arm made GABA and a stamped `OnsetDelay_ms`. It meets criterion 1 only. It is useful as the matched null for a later strict build and as a functional stepping stone, but it must be labelled a surrogate.
  - **(b) Morphological delay without a cable:** grow the inhibitory arm with NetMorph. NES then sets the onset delay from the presynaptic hillock path distance / conduction velocity (`Simulation.cpp:305`). This puts the delay in the morphology, but in the axon, not in a passive dendrite. It has no low-pass signature, so it is still not the strict build. Whether it counts is a question for Randal.
- **What a strict build needs:**
  - **(c)** A passive multi-compartment (cable) neuron in NES. That is a simulator change, and it is the owner's decision (Randal; NES MRs go through him).
  - **(d)** Or a reference cable simulation outside NES. NEURON, Brian2 and NEST are not installed here; numpy and scipy are. A small compartmental solver could act as ground truth, and NES only as the surrogate. That splits the challenge across two simulators, which the Atlas hand-off list does not foresee.

## Build plan (if unblocked)

- **Step 2:** cable values: Rm, Ri (the Atlas paper card for #01 gives Ri 100 Ω·cm and Cm 0.45 µF/cm² for human L2/3), dendrite diameter, GABA reversal and kinetics. Barlow & Levick 1965 (rabbit retina) gives function only, not cable values. Mark these values unverified until checked.
- **Step 3:** about 12 entries: the #02 entries, plus the veto gate, the latency-vs-distance slope gate, the attenuation gate and the length/diameter intervention gate.
- **Step 7:** derive the needed distance from cable theory, with the length constant λ and the time constant τ from Rm, Ri, Cm and diameter. Place the inhibitory synapse on the path between the excitatory input and the soma, which gives "on-the-path" shunting. Then design the conductances for a full veto.

## Which simulator

- **Criterion 1 (surrogate):** NES LIFC, exactly as #02.
- **Criterion 2 (strict):** not NES today. It needs (c) or (d) above.
- **dev_frame:** a process tool, not a simulator.

## Estimated cost

| Item | Estimate |
|---|---|
| Surrogate (a) | Same as #02: about 6–10 NES sims, about 0.5 day. |
| Axonal-delay variant (b) | 3 small growths plus about 6 sims, about 1 day. |
| Strict (c) | NES code work of unknown size (a new compartment class and its RPC), plus review. Weeks, not days, and not ours to decide. |
| Strict (d) | A small numpy cable solver, about 1–2 days, plus validation against cable theory. But it is not the challenge's own simulator. |
| Risk | High for the strict build, because of the blocker. Low for the surrogate. |

## Hands on

The Atlas has #03 as a leaf. It feeds the dendritic-branch path through `dendrite.passive-cable`, which is a passive cable baseline. So the cable question decides that whole path, not only #03.
