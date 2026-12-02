# STEER: per-cell group attractors for Pyr->Pyr (Part 2). Design/predictions: LEVER.md section 5 + Addendum A (both written before any steering growth)

12 growths, 96 pyramidal + 20 interneurons, new seeds 61001-61012, e2e rank-1 base (radius 183, thickness 38, minsep 15, W 0.1078, days 22, E4 D_synmax), 2 own instances (ports 8810/8820, nes-linefix, pinned to cores 0-15, 2 slots each = 4 slots), 12/12 completed rc 0, wall 15-20 min each (one 59 min under load), no crashes. Instances stopped. Scoring: D_PP threshold scan on each growth's own arbors to global p 0.05 and 0.10, as in LEVER.md (`steer/steer_score.py`, `steer/scores/*.json`). All numbers MEASURED unless marked.

## Dry run (done before the growths)
`steer/make_steer.py` post-edits the generated modelfile (region line `In.attractedto=NGF_In NGF_In_int` -> `NGF_In_int` only, plus `idx.In.pyramidal.k.attractors/attractedto=NGF_G<g>`). A 16+16-cell growth ran rc 0 and the NetMorph report lists, per neuron, "is attracted to: NGF_In_int NGF_G1 / attracts with: NGF_In NGF_G1" (group 0/1 correctly split, 32 lines); the unsteered control report shows only the region-level lists. So the generator accepts the lines and NetMorph applies them.

## Result: no steered group is anywhere near the bar
Bar (Part 1): in-group min in-degree >= 4 (K=8) or >= 5 for some 6-subset (K=6). **Groups tested: 48 (G8hi) + 24 (G8mid) + 4 (G2) + null blocks in 6 non-steered growths. Groups meeting the bar: 0. The best group's weakest member has in-group in-degree 0 or 1 (max over all groups of min in-degree = 0 at both p 5% and 10%).**
| arm (growths) | dm | steering | global p | spp | in-group pair rate q mean (best group) | background rate | enrichment | free best 8-set min in-degree |
|---|---|---|---|---|---|---|---|---|
| C (2) | 0.13 | none (null blocks) | 0.046 | 1.06 | 0.05 (0.07) | 0.046 | 1.1x | 1, 1 |
| H (2) | 1.0 | none (null blocks) | 0.051 | 1.18 | 0.07 (0.14) | 0.051 | 1.4x | 2, 2 |
| G8hi (4) | 1.0 | 12 groups of 8 | 0.050 | 1.20 | **0.12 (0.27)** | 0.044 | **2.7x** | 2, 2, 2, 2 |
| G8mid (2) | 0.5 | 12 groups of 8 | 0.043 | 1.07 | 0.07 (0.14) | 0.041 | 1.7x | 1, 1 |
| G2 (2) | 1.0 | 2 groups, region attraction kept | 0.048 | 1.19 | 0.04 (0.09) | 0.048 | 0.9x | 2, 1 |
At global p 0.10: G8hi q 0.19 (best group 0.41), enrichment 2.1x, spp 1.39, free 8-set d 3, 3, 3, 2; H q 0.15, spp 1.34; C q 0.08. In-group spp in the best-q groups 1.7 (p 5%) to 2.2 (p 10%) but with 1-3 pairs it says little. Required q for the bar: 0.6-0.7 (typical group) or ~0.5 (best of ~36); observed best of 48 groups: 0.27 (p 5%), 0.41 (p 10%). The needed enrichment is 12-18x; observed 2.7x (G8hi), i.e. steering recovers roughly a fifth of what is needed in log terms.
The null blocks (C, H) give enrichment 1.1-1.4x, so the steered effect is real but small: G8hi 2.7x vs null.

## Preregistered predictions vs outcome
- C: spp at p 5% 1.06 [1.03-1.10]: 1.03/1.10 HIT; best 8-set 19 [16-24] pairs: 17/21 HIT.
- H: spp 1.15 [1.08-1.25]: 1.17/1.18 HIT; in-degree var/mean 14 [8-20]: 11.3 HIT; best 8-set 23 [19-28] pairs at p 5%: 24/21 HIT; 34 [28-44] at p 10%: 30/35 HIT.
- G8hi: in-group q 0.25 [0.10-0.55]: mean 0.12 (low end, in interval), best group 0.27; group spp 1.1 [1.03-1.4]: group mean pooled spp ~1.2 HIT; **P(any group meets K=8 bar) 12%: 0 of 48 MISS-as-predicted-low; K=6 bar 5%: 0; strict pair/nS criterion 3%: 0.**
- G8mid enrichment >= 60% of G8hi: 1.7x vs 2.7x (41% of the log-effect) MISS. G2 within 25% of G8hi: 0.9x vs 2.7x MISS (keeping region-level attraction swamps the group pull).
- Side effects: global p at a given D within +-30% of C: G8hi p at D 0.005 is 0.048-0.053 vs C 0.043-0.049 HIT.

## Part 1 weights test on qualifying groups
Not run: no group meets the in-degree bar (instruction). For orientation only: the free best 8-set at p 10% has min in-degree 3 in G8hi/H/G2 (2 in C), i.e. still below 4, and Part 1 showed d=3 sets do not complete.

## Conclusion and what is left untested
Within the hard limits (dm.weight <= 1.0, 96 pyramidal) per-cell group attractors give about 2-3x pair-rate enrichment for an 8-cell group, an order of magnitude short of the 12-18x the weights route needs, and no group reaches even in-group in-degree 1 for all members. dm 1.0 alone adds spp +0.12 at p 5% (1.06 -> 1.18) and nothing else useful. Not tested (estimated gains small, not expected to close the gap): groups of 6 (fewer, stronger attractors), removing ALL region-level pyramidal attraction (G2 kept it), single_attractor_per_growthcone with per-cell chemicals, pyramidal-axon branching parameters. The measured routes to a completing group at 96 pyramidal cells remain a hub-rich high-p graph (e4ctrl, p 0.245, d >= 4-6) with weights programmed per Part 1, which is outside the 2-10% band.
Files: `steer/` (plan_main.json, make_steer.py, steer_score.py, scores/, main/<arm>/), `farm/steer/jobs/<name>/` (job logs, viz dumps), saved NES models in `farm/steer/i*/out/Admonishing/Models` (kept, for reuse).
