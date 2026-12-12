# SPEC 02: Reichardt detector

Source: `circuits.json` id 2 (Atlas, 2026-12-11). Status: draft spec, 0 sims. "Atlas:" marks text taken from the Atlas; everything else is our proposal.

## What it is

- **Family and axis:** Intro, Dynamic Detail rung 1 (also "Non-additivity"). Parent: #01. Children: #03 and #04 Jeffress.
- **Atlas:** "An asymmetric temporal delay on one input arm feeds a non-additive coincidence operation; direction is read from timing."
- **Atlas build:**
  - 2 input regions, 1 coincidence node, 1 output.
  - Pathway target: "Delay difference between the two arms must land in coincidence window. Not a synapse count."
  - Mode: stamp only, by setting `OnsetDelay_ms` (ModelRPCInterface.cpp). Function tuning-critical; readiness buildable.
- **Atlas scoring:**
  - Model class: point neuron with per-edge delay and a multiplicative node.
  - Released: rasters, with input times marked by Δt. Withheld: Vm.
  - Metric type: functional.
- **Atlas research note:** use multiplicative delay coincidence as the specified synthetic mechanism. Fly data (Haag 2016; Wienecke 2018) also support linear and mixed mechanisms.

## What success means (measurable)

1. **Signed-delay tuning.** Present paired input spikes (arm A, then arm B) at Δt from −20 to +20 ms in 1 ms steps, with at least 30 repetitions each.
   - PASS if the output rate is above a declared criterion only on the preferred side of Δt = 0. The peak should sit at Δt ≈ the stamped delay, and the null side should stay at or below the single-arm response.
   - The criterion is ours: the null-side response is below 10 % of the preferred peak.
2. **Non-additivity (Atlas proposal).** Fit single-arm responses ("kernels") from isolated inputs, then predict the paired responses as their sum without refitting.
   - PASS if the preferred-direction paired response exceeds the linear prediction by a declared margin. The null direction should not.
3. **Held-out generalisation (Atlas proposal).** Test different speeds (Δt values not used in design), spatial separations (when the model has more than one detector), and contrast polarity (reverse-phi). Polarity needs signed (ON/OFF) inputs; it is optional at rung 1.
4. **Falsifier (Atlas).** A symmetric coincidence detector (equal delays) or a linear sum.
   - It must respond on both sides of Δt = 0, or be predicted by shifted single-flash responses.
   - Build it as a matched null by setting the delays equal.
5. **Optional:** a mirror detector and opponent subtraction. The Atlas says to keep it if the build has one.

## Build plan

- **Step 3:** about 8 entries:
  - the stamped delay and coincidence window;
  - the tuning gate;
  - the non-additivity margin;
  - the Δt grid;
  - trial spacing and fatigue;
  - the null build.
- **Step 4, mode:** stamp, as the Atlas says.
  - 2 input spike sources, 1 coincidence LIFC cell, and 1 output (or the coincidence cell is the output).
  - About 4 cells; with a mirror detector, about 8.
- **Step 7, by design:**
  - The coincidence comes from the threshold. Set each arm's peak conductance below threshold alone and above threshold together inside the window W. W comes from the EPSP time course: AMPA rise 0.5 ms, decay about 3 ms in our models.
  - Set the delay asymmetry with `OnsetDelay_ms` on arm A's receptor.
  - NMDA can add a voltage-dependent, more multiplicative term. That is an option to compare, not required.
  - Derive the operating point the way we did for the pendulum (`dp_derive.py`: closed-form LIF rate and slope), then check it on the stand-in.
- **Step 8:** one NES run per seed, covering the whole Δt grid with spaced trials, plus the symmetric null.

## Which simulator

- **NES (LIFC):** for scoring, with `OnsetDelay_ms` set per receptor. The NES source confirms that the field exists and is settable (`Receptor.h:102`, `ModelRPCInterface.cpp:198`).
- **Fast pre-design:** a Python LIF stand-in, which needs an added per-edge delay. The circuit is so small that NES itself is fast enough. Use the stand-in only to pick W and the conductances.
- **Note:** for NetMorph-grown nets, NES derives the onset delay from morphology: synaptic delay plus hillock distance / velocity (`Simulation.cpp:305`). So a grown variant can make the delay morphological, through axon path length. That matters for #03 and #04.

## Estimated cost

| Item | Estimate |
|---|---|
| Growths | 0 (stamp). |
| NES sims | About 6–10: design, null, and 2 held-out sweeps, × 2–3 seeds if noise is added. Each is about 1 min for 4–8 cells and about 40 × 30 trials of 100–200 ms (2–4 min of simulated time per run; more if NES is slow on long recordings). |
| Wall time | About 0.5 day. |
| Usage | Low. |
| Risk | Low for the tuning. Medium for "multiplicative": a threshold unit gives supralinearity, not a product, so the non-additivity margin must be declared before the runs. |

## Hands on to children

- **#03:** the same architecture with the long arm made inhibitory.
- **#04 Jeffress:** delay lines and coincidence detectors as a population.
- The Atlas lists no proposed-path block that inherits #02 directly.
