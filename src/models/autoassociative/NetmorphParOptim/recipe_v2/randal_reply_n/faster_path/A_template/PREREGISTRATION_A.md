# PREREGISTRATION A (template placement + "shove and wiggle"); written 2026-11-25 BEFORE any contact counting or optimisation
Offline only. No NES, no growth, no sims. <= 12 cores. Inputs read-only: the 10 grown E4 networks (NetMorph folders via realism_tester/roots.json aliases s11111..s77777, 96 pyramidal + 20 interneuron, disc R=120 um, thickness 30 um, patched line-379 build, D_synmax 0.0175 (Pyr->Pyr) / 0.03 (others)), realism_tester rt/ (metrics), profiles/ca3_verified.json, synapse_formation_model.cc (netmorph-line379 worktree, read only).

## Method
1. Templates: per-cell segment lists (soma-centred, axon/dendrite labels from the NetMorph node files; no NES converted files) for pyramidal and interneuron cells of the 10 E4 models.
2. Contact counter: a candidate synapse = axon piece PQ and dendrite piece RS of different cells whose carrier-line closest points both lie inside the pieces and are <= D_synmax apart (the rule the patched C++ implements: conditions A, B1, B2 + frac_T_PQ = tx/PQ). Contacts = candidates (likelihood 1 for every candidate in the C++; receptor probabilities assumed 1 for AMPA/GABA, to be checked in calibration).
3. Calibration (first, before any optimisation): re-count the contacts of each grown model from its own segments and compare with its own .synapses file (AMPAR+GABAR lines), per pathway. Then place the same templates with their own grown soma positions but a random rotation about the vertical axis, and compare pathway statistics with the 10 grown models.
4. Placement + optimiser: place 96 Pyr + 20 Int (as E4) uniformly in the E4 disc with random vertical-axis rotation and a minimum soma distance of 2 x soma radius; templates drawn from the library of OTHER seeds than the one used for comparison. Moves: translate or rotate a cell; scale a cell's arbor (axon and dendrite separately, bounded 0.7-1.5 for Pyr and 0.7-3.0 for Int axon, 0.8-1.25 dendrites); jitter nodes (<= 1.0 um, shared vertices so the tree stays connected). Greedy/annealing on a violation score; per move only the moved cell's pairs are recomputed.
5. Targets per pathway (3 random seeds, all must hold): p(Pyr->Pyr) in [0.009, 0.10] (ca3_verified: Guzman 0.92%, Sammons 8.9%, model 10%); Int->Pyr contacts per connected pair >= 4; interneuron axon reach_max mean in [390, 870] um (UNVERIFIED derived range, ca3_verified); ball index (rt formula, R=120, slab 15 um) in [0.5, 2] for axon and dendrite, both types (design tolerance, no literature). Reported but not targeted: p and contacts/pair of the other pathways, total length change per cell, tortuosity change (path length / end-to-end length of each neurite path) , runtime.
6. Success = all targets met on 3/3 seeds within 2,000 moves per network; plausibility flag = per-cell total length change within +-25% (Int axon allowed up to +200% and flagged).

## Predictions (probability the statement is true)
- P1 Calibration: my counter reproduces the pathway contact totals of each grown model within 15%: 70%; within 5%: 40%. (Risk: growth-time evaluation of provisional segments, receptor probabilities, segment splitting.)
- P2 Random-rotation placement of unchanged templates gives Pyr->Pyr p inside the grown-model spread (+-30% of the grown mean): 65%.
- P3 Scoring one network from scratch takes < 60 s on one core: 60%; < 10 s: 25%.
- P4 p(Pyr->Pyr) can be brought into [0.009, 0.10] by moves alone on 3/3 seeds: 55% (the unmodified E4 value is ~0.3 per morph_tests, so a 3x-30x reduction is needed; only arbor scaling and node jitter can do it, not rotation).
- P5 Int->Pyr >= 4 contacts per connected pair on 3/3 seeds: 50% (the E4 value is ~4.3 but I will shrink arbors).
- P6 Interneuron axon reach in [390, 870] on 3/3 seeds: 35% (needs a 3x radial stretch, which the plausibility bound rules out by design: expect it to need > +200% length, so I expect the plausibility flag to fail).
- P7 Ball index in [0.5, 2] for all four kinds on 3/3 seeds: 30% (the grown models' axon ball 3,000 comes from steering; unsteered templates should be ~2-4 at the disc edge from boundary effect).
- P8 All targets met on 3/3 seeds within the plausibility bounds: 12%.
- P9 networks scored per hour per core: > 100 from scratch scoring: 25%; > 1000 with incremental updates: 40%.
- Verdict prior: "partly" 60%, "no" 25%, "yes" 15%.

## Not claimed
Templates have no activity-dependent growth, no orientation statistics beyond the grown models', no dendritic-axonal co-steering (the E4 axon-to-dendrite-branch-point attraction is in the grown arbors but not re-created after moving); synapse properties (NMDA, weights) are not produced here.
