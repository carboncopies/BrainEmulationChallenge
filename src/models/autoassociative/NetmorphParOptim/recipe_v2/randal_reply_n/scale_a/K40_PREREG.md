# K40_PREREG: NES test of 30-40-cell memories on 128-pyramidal networks at p ~0.10 (written 2026-11-26 BEFORE any growth of this test)

## Question
LARGE.md (estimated) says that at N = 128, p = 0.10 a searched K = 30-40 memory has min member in-degree 3.5-4.6 (5th percentile 4.5-5.2, mean 6.7-7.6) and completes from 75% cues in the threshold cascade with probability 0.95-1.0. Does that survive NES (real LIF cells, inhibition, grown background)?

## Networks
3 growths, 128 pyramidal (hard limit) + 27 interneurons (the e2e 96:20 proportion), seeds 62001-62003, e2e regrow config (radius 183, thickness 38, minneuronseparation 15, days 22, interneuron axon dm weight 0.1078) with **pyramidal dm.weight 1.0**; D_synmax PI 0.03, IP 0.15, II 0.03 (hard limits) and **D_PP 0.009** (guess for p ~0.10 from the 96-cell dm-high growths: D 0.0075 -> p 0.091, D 0.01 -> p 0.109). After growth: D-scan on each model's own arbors. If the model's p at its grown D is within 0.085-0.115 it is used as grown (reported as "p at grown D"); otherwise I regrow that seed once with the scanned D_PP (arbors identical in e2e C2). D_PP stays <= 0.0175 (limit 1.5). Ports 88xx block of my own nesfarm tag, <= 4 slots (2 instances x 2), pinned to cores 0-15, load checked first; one NES sim at a time per instance.

## Memories and programming (deviation-D1 rule from Part 1)
Per network, from the grown Pyr->Pyr pair graph: K = 40 and K = 30 sets chosen by the search of `large.py` (maximise sum_j min(d_j, 6) over members; 3 restarts), disjoint. One sim per set (6 sims). Every present member->member AMPA pair set to min(6.86, 49.5/d_j) nS where d_j is the member's in-set in-degree (cap per pair 6.86 nS; programmed input per cell <= 49.5 nS; background and everything else as grown; STDP off; NMDA/GABA untouched; verify read-back).

## Recall protocol (as Part 1, scaled to K)
Per memory: full cue; 75% cue x4 random subsets; 50% cue x4; 25% x4; 1-cell x2; unrelated 4 events (cue = round(0.2 K) random non-member pyramidal cells, i.e. 8 / 6); blank x4. Cue spikes in a 1.5 ms ramp, events 3 s apart, Dt 0.1 ms. complete = fraction of non-cue members firing within 30 ms of the first cue spike; last spike = last pyramidal spike within 2.9 s.

## Pass criterion (per memory)
(a) 75% cues: >= 3 of 4 events with >= 75% of the non-cue members firing within 30 ms; (b) in those events the last pyramidal spike <= 50 ms after the cue; (c) unrelated and blank events silent (no pyramidal spikes beyond the cued cells); (d) few or no non-member recruits: non-member pyramidal cells firing in the 30 ms window <= 2 cells (median over the 75% events). Also reported, not part of the criterion: 50% cues (same completion test), 25% recruitment, full-member completion (all non-cue members), fraction recruited, any runaway (pyramidal spikes after 100 ms).

## Predictions (E; confidence)
- Selected sets on these graphs: min in-degree K = 40: 4.6 [3-6]; K = 30: 3.5 [2-5]; p5 K = 40 5.2 [4-6]; mean 7.6 [6-9] (K = 30: 6.7 [5.5-8]). dm-high hubs may help: mean +0.5.
- Cascade (offline, same graphs) P(all members from 75% cue): 0.95-1.0 for K = 40, 0.9-1.0 for K = 30 (80%).
- **NES pass (criterion above), per set: K = 40 55%, K = 30 40%.** Expected passes among the 6 sets: 3 (range 1-5). Main failure modes: feedback inhibition from many co-active pyramidal cells truncating completion (30%), non-member recruitment through grown background / hubs (20%), members with d <= 3 failing to fire (15%).
- 50% cues: >= 75% completion in 2 of 4 events on at least one K = 40 set: 35%. Unrelated/blank silent in all sims: 85%.
- p at grown D_PP 0.009: 0.10 [0.075-0.13]; probability that at least one seed needs a regrow: 45%. spp 1.2-1.4 (dm 1.0).
- Minimum member in-degree among passing sets: 4 (range 3-5).
Decision: if >= 2 of 6 sets pass, the large-memory route is supported inside the hard limits at p ~0.10; if 0-1 pass, LARGE.md's cascade overestimates (report which failure mode dominates).

## Deviation log (written before any K40 sim; selection is offline)
- D1 (2026-11-26): the first selection pass (5 restarts, K=30 chosen disjoint from K=40) gave K=40 sets with min in-degree 2 and 3 (mean 10.2-10.3, p5 2-5) and K=30 sets with min 0 (mean ~2): disjointness removed the dense cells. Because each set gets its own sim, disjointness is not needed. Change: K=30 and K=40 are each selected independently (overlap allowed), 12 restarts x 300 iterations, best by (min in-degree, then objective). Grown networks: p 0.092 and 0.088 at D_PP 0.009 (inside the 0.085-0.115 rule: used as grown, no regrow), spp 1.33-1.34. K128_3 still growing. The prediction "mean in-degree 7.6 for K=40" is exceeded by these dm-1.0 graphs (mean ~10), min in-degree is the number to watch.
