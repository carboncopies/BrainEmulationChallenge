# Summary for Randal (DRAFT for review by John; NOT sent. M = measured in grown/simulated networks, E = estimated by model)

**Bottom line.** Within the current hard limits, growth gives neither the interneuron-arbor targets at natural axon length nor a completing memory at realistic p (2-10%).
Arbor: reach >= 390 um only with interneuron axons 4-10x the length target; ball never <= 2. Memory: 6-8-cell groups need p ~0.25; 30-40-cell groups at p ~0.09-0.10 recall only partially.
**Levers only you can set:** pyramidal count above 128; the p band and memory size we should target; growth_F / growth_nu0 (fixed by the team); limits for interneuron B_inf / tau / E (none exist yet); what counts as natural arbor length.

**Arbors (days_b, 30 growths, 23 finished; M).** Reach >= 390 um in 2 networks: s0024 414 um and s0029 399 um, but with interneuron axon length 226,000 and 203,000 um against the 21,000-59,000 um target (4-10x); ball 5.5 / 5.2. Ball <= 2 in none (best 5.2; surrogate: 0% of the box). Best natural-length network s0009: reach 383 um, axon 54,000 um, ball 10.4, Int->Pyr 1.64 synapses per pair. Reach is driven by interneuron branching (B_inf +76 um, tau -69, E -46 over their ranges), not by days (+14 um). 7 of 30 growths were too slow at high branching and were stopped (5.9-7.5 h).

**Memory (all at <= 128 pyramidal unless noted).**
1. **More cells do not rescue 6-8-cell memories (E).** At p 0.05 the best 8-cell group has ~19 / 24 / 30 of 56 connections at 100 / 400 / 1600 cells; it needs ~52 and 13.7 nS onto the weakest member.
2. **Growth knobs cannot break p vs synapses per pair (M, 76 growths).** At p 5% it is 1.03-1.21 per pair; ~2 appears only at p 0.2-0.25. Best knob: pyramidal dm 1.0 (+0.12).
3. **Steering gives 2-3x, not 12-18x (M, 12 growths).** Per-cell attractors raised the in-group pair rate from 0.044 to 0.12 (best group 0.27); 0 of 76 groups reached the needed in-degree.
4. **Programmed weights at the 6.86 nS cap need min in-degree 4-5 for 6-8-cell groups (M, 22 NES sims)**: nothing completed at p 0.04-0.135; the p 0.245 control did.
5. **Large memories: an estimate, and NES says marginal.** The model predicted that a searched 30-40-cell memory completes at 128 cells, p ~0.10. **NES test (M, 3 networks of 128 pyramidal cells, p 0.088-0.104, 6 memories): 0 of 6 pass.** 75%-cue recall reaches 45-69% of members (best 2 of 4 events complete), unrelated and blank cues stay silent, no non-member recruitment. Why: a member fires only with ~6+ cued inputs (P = 0.77 at 6, 0.95 at 7, 1.0 at >= 8), about double the 3 that sufficed for 6-8-cell groups, so each member needs in-degree >= 8-9 (only 47-60% did). **Revised estimate (E, indicative):** completion needs p ~0.15 at 128 cells, or >= 500 pyramidal cells at p 0.10 (>= 500-1000 at p 0.05 with 60-100-cell memories). Capacity is small: ~4-16 memories of 60-100 cells per 2000 cells (E).

**Questions for you**
1. May the pyramidal count go above 128 (to ~500-1000)?
2. Is p up to ~0.15 acceptable, or should we keep p <= 0.10 and use 30-100-cell memories?
3. Is reach 383 um at natural length good enough, or must the ball be <= 2 (not reachable so far)?
4. Is it legitimate to choose a memory's members by searching the grown connectome?

Details (internal): scale_a/ (README, LEVER, WEIGHTS_RESULTS, STEER, LARGE, K40), days_b/README.md. Nothing has been sent.
