# nmda_gaba_exp: recall with NMDA on, GABA x0/x1/x2/x5, set through the patched API (preregistration, 2026-11-23, written before any simulation of this task)

Context: John approved the NMDA/GABA experiments. Randal (thread 1a1ce43946326354): GABA should silence the network after a pattern fires (stop reverberation, space successive patterns; theta later); partial cues should complete (biology). Earlier recall runs all had NMDA = 0 because the legacy `SetPrePostStrength` zeroes NMDA (gaba_vm/API_NEEDS.md). The patched build (gaba_nmda_api/PATCH.md) sets one receptor type per pair.

## Setup (fixed)
- Instance: patched build only, NES 8011 / API 8010, patched Python client (`wt/pythonclient-receptor-strength`). Main NES 3156209 / API 1972355 untouched. At most 3 simulations at a time. Every simulation deleted in a `finally` block. No model-file edits.
- Models (E4 = V1, 20 interneurons, Pyr D 0.0175, Int D 0.03, no regrowth): **s33333, s66666, s77777** (headline_i models). Chosen because they have 3, 3 and 4 disjoint 6-cell memories (groups_D42, 4 cue + 2 non-cue); the other headline_i models have 2.
- Programming order per simulation (API only): (1) AMPA = R3 recipe (`ovlib.pair_list_ov`, identical to dyn2 for disjoint memories) with the legacy batch call (this zeroes NMDA on those pairs); (2) NMDA = r x programmed AMPA conductance on every programmed Pyr->Pyr and Pyr->Int pair that has an NMDA group, `Neurotransmitter='NMDA'`; r = 0 means step 2 is skipped (NMDA stays 0, the old condition); (3) GABA on every Int->X pair = f x 0.2 x grown GABA peak sum, `Neurotransmitter='GABA'` (f = 0 "off", 1, 2, 5). Whole connectome read back after programming; any AMPA/NMDA/GABA mismatch aborts the run. NMDA above a group's grown peak is capped by the simulator (Neuron.cpp:152); I record the number of capped pairs and the achieved mean r per pair class (cue->non-cue, loops, background, Pyr->Int), and report r as nominal.
- Simulation: abstracted LIFC, precise spike times, STDP off, Dt 0.1 ms, cue cells driven by `SetSpecificAPTimes` at offsets 0, 0.5, 1.0, 1.5 ms (partial cues use the first k offsets in cell-ID order of the subset). Spike times recorded for all cells; Vm recorded only in the figure runs (section F).
- Biological status, stated before results: GABA x1 is about the literature mean interneuron->pyramidal conductance (gaba_vm README), x2 above it, **x5 outside the natural range (diagnostic only)**; x5 = weight 1.0 = the grown peak, the most the API allows. **r = 1.0 is at or above the usual measured NMDA/AMPA range and is treated as an upper bound; I did not check it against literature in this task.** r = 0.56 is the build's own per-synapse peak ratio (0.55/0.98 nS).

## Experiments
**A. Single recall, 3-cell silence and partial cues (questions 1 and 4).** Per seed, per memory: full cue (4 cells), all 4 three-cell cues (25% missing), all 6 two-cell cues (50% missing). 11 events per memory, 800 ms apart, first event at 20 ms (s33333 33 events, s66666 33, s77777 44). The first event is always the full cue of memory 0. Conditions: c = 0, 0.15, 1.5, 3.0 nS x r = 0, 0.56, 1.0 x GABA f = 0, 1, 2, 5 = 48 per seed, **144 simulations**.

**B. Overlap / cross-trigger with NMDA (question 2).** ripple_overlap_j F2 designs (pairwise overlap <= 2) for the same three seeds (16, 16, 20 memories, all cued), schedule `ov` of ripple_overlap_j (per memory: full cue, 3-cell cue a, 3-cell cue b) but 800 ms apart (ripple_overlap_j used 500 ms and Dt 1.0, so my r = 0 runs are the baseline, not the stored runs). Conditions: c = 0, 1.5 x r = 0, 0.56, 1.0 x GABA f = 0, 1 = 12 per seed, **36 simulations**.

**C. Second-cue discard and pacing (question 3).** Per seed: each memory alone; every ordered pair of different memories with the second full cue at delta = 5, 10, 20, 50, 100 ms after the first; trains: each memory's full cue repeated 5 times at interval I = 10, 20, 50, 100 ms. Events 1000 ms apart (s33333 3 + 30 + 12 = 45 events, s66666 45, s77777 4 + 60 + 16 = 80). Conditions: c = 0, 1.5 x r = 0, 0.56, 1.0 x f = 0, 1, 2, 5 = 24 per seed, **72 simulations**.

**F. Vm figure runs (question 5), after A-C, fixed now.** Seed s33333, Vm recorded for the whole run (about 4.1 s). Schedule (800 ms apart): G0 full cue, G0 three-cell cue (cells 10, 11, 34), G0 two-cell cue (10, 11), G0 then G1 at 10 ms, G0 train at 20 ms. Conditions: c = 1.5 x r = 0, 0.56, 1.0 x f = 0, 1 (6 runs) and c = 0 x r = 0.56 x f = 0, 1 (2 runs) and c = 3.0 x r = 0.56 x f = 0, 1, 5 (3 runs): **11 simulations**. Figures plot Vm of the 4 cue cells, the 2 non-cue cells and the interneurons that fire, plus offline-reconstructed g_GABA and g_NMDA (from presynaptic spikes and read-back weights, NMDA with NES's Mg block B(V) = 1/(1 + 0.33 exp(-0.062 V)) at the recorded Vm), labelled as reconstructed.

Total 263 simulations.

## Measures (all windows from cue onset t of the event; second cue onset t2)
- **Completion** of memory m: every non-cue member of m spikes in [t, t + 30). Also reported with a 10 ms window (the old definition). Latency = first spike of each non-cue member.
- **Silence** of a partial cue: no non-cue member of the cued memory spikes in [t, t + 30). Partial completion = completion as above.
- **Late member spikes**: member spikes in [t + 15, t + 450). **Non-member Pyr spikes**: spikes of Pyr cells in no memory in [t, t + 450). **Runaway**: more than 50 Pyr spikes in [t, t + 450).
- **Cross-trigger (A, C single events)**: a non-cue member of another memory spikes in [t, t + 30). **B** uses ripple_overlap_j's definitions: own completion, any cross, full cross (all exclusive non-cue members of another memory fire within 10 ms), clean; I add the 30 ms window version.
- **Contamination (fixed now, learned from gaba_vm)**: an event is contaminated if the network fired more than 60 Pyr spikes in the 1,500 ms before its onset. Contaminated events are excluded from the rates below and counted separately; raw counts with them included are also reported.
- **Discard (C)**: pair event valid = not contaminated, the first memory completes, and the second memory's solo event in the same simulation is valid and completes. Discard = valid and the second memory does not complete within [t2, t2 + 30). Pre-firing (second memory's non-cue cells firing before t2) is counted separately.
- **Pacing (C)**: discard window W = largest tested delta at which at least 50% of valid pairs are discarded (W = 0 if none). Trains: number of the 5 cues after which the memory completes (non-cue members all fire in [t_k, t_k + min(I, 30))), and the intervals between successive completions.

## Predictions (scored pass/fail on non-contaminated events; numbers fixed now)
- **P0 (sanity)**: in the A runs for s33333, c = 1.5 or 0, r = 0, f = 1, the first event (G0 full cue at 20 ms) gives the same spikes in [20, 520) ms as gaba_vm's B_x1_c1.5 / A_x1_c0 run (max difference <= 0.01 ms, same cells).
- **P1**: full cues complete in 100% of events for c <= 1.5, every r, f = 0, 1, 2; >= 90% for f = 5.
- **P2**: at c <= 1.5 with f = 1, full-cue events do not reverberate (late member spikes = 0 and <= 2 non-member Pyr spikes) in >= 95% of events at every r. With f = 0 at r = 1.0, c = 1.5, at least one full-cue event over the three seeds has late member spikes > 0.
- **P3**: at c = 3.0, f = 0, at least one runaway full-cue event per seed at r = 0.56 and at r = 1.0; f = 1 reduces the total late + non-member Pyr spikes of full-cue events by >= 90% vs f = 0 at the same r (pooled seeds).
- **P4 (3-cell silence)**: r = 0: silence 100% at c = 0 and 0.15, >= 95% at c = 1.5. r = 0.56: silence >= 90% at every c <= 1.5. r = 1.0: partial completion > 0 in at least one seed at c = 1.5, but < 50% of 3-cell events pooled over c <= 1.5.
- **P5 (2-cell cues)**: completion 0% at c <= 1.5 for every r and f; <= 10% at c = 3.0.
- **P6 (GABA gates partial completion)**: in every (c, r) cell where f = 0 gives >= 4 completed 3-cell events (pooled seeds), f = 1 gives fewer, and f = 5 gives at most half of f = 0.
- **P7 (overlap)**: full cross-completion (10 ms window, pooled seeds, F2, GABA on, c = 0) at r = 1.0 is >= 5 percentage points higher than at r = 0, and at r = 0.56 not lower than at r = 0. At r = 0, GABA on vs off differ by < 10 points (as in ripple_overlap_j).
- **P8 (discard, c = 0)**: f = 1 discards >= 25% of valid pairs at delta 5 and 10 ms and <= 10% at 20, 50, 100 ms, for each r; f = 0 discards 0%; f = 2 and 5 discard >= 75% at 5 and 10 ms.
- **P9 (discard, c = 1.5)**: f = 1 discards < 25% at every delta for r = 0 and 0.56. At r = 1.0, f = 1: runaway in >= 25% of the delta-5 pair events; f = 5: no runaway.
- **P10 (pacing window)**: W <= 20 ms in every condition, i.e. GABA in this model does not impose an interval near theta (>= 100 ms). In trains at c = 0, I = 100 ms, >= 90% of cues complete in every f for r <= 0.56.
- **P11 (trains)**: at c = 0, r = 0.56, I = 10 ms: f = 1 gives on average <= 3 completions of 5; f = 0 gives >= 4.

## Reporting
Every prediction is reported as pass or fail with its numbers. Deviations from this plan go to DEVIATIONS.md, not into this file. Non-biological conditions (f = 5; r = 1.0 as an upper bound; anything with weights capped) are flagged in every table where they appear.
