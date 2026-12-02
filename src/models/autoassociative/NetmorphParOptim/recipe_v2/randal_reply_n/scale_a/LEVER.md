# LEVER: what could give more synapses per connected Pyr->Pyr pair (spp) and/or hubs at low p?

Offline only; nothing grown. **M** = measured from saved growths (read only), **E** = estimated. Hard limits respected: <= 128 pyramidal (the 300 exception is NOT used). Files: `dscan_all.py`, `dscan_all_*.json`, `regress.py`, `lever_fig.py`, `dmin.py`, `lever_rows.json`, `fig_lever.png`.

## Short answer
1. **No growth parameter tested so far breaks the p-spp coupling (M).** Re-thresholding D_PP on 76 saved growths (60 e2e + 16 days_b scored by 10:38; days_b models read only) to p = 0.05 gives spp 1.03-1.21 (median 1.06). Max spp at p <= 0.10 anywhere in the 76 growths x 15 D values: 1.39 (s0018). spp 2 only appears at p ~ 0.19-0.25.
2. **Best measured lever: pyramidal dm.weight (log dm: t = 7.5 on spp at p 5%, t = 13 on in-degree var/mean, R2 0.67-0.84).** Going dm 0.1 -> 1.0 (hard limit) raises spp at p 5% from 1.05 to ~1.15 (E, regression, resid SD 0.03), hubs (in-degree var/mean) from 3 to ~14 (E), and the best 8-set at p 10% from 25 to 34 of 56 pairs (M, terciles n = 20/19/11). The best single growth reaches 44/56, 5.9 nS at p 0.106 (e4ctrl). **It is far short of 52/56 and 13.7 nS (M).**
3. **Radius, thickness, days, minneuronseparation, interneuron W: no useful effect (M).** radius +0.013 spp per SD (t 3.4, small); the rest |t| < 2. days_b varies only interneuron-axon branching: spp at p 5% = 1.052 +- 0.023 (n = 16), i.e. inert for Pyr->Pyr (M).
4. **Only one NetMorph-legal mechanism can make contacts non-random across pairs by design: per-cell chemical attractors (`idx.In.pyramidal.k.attractors / attractedto`) to steer pyramidal axons onto a designated group (E).** Precedent: for Int->Pyr it raised the own-group synapse share from 0.24 (chance) to 0.51 (M, randal_reply_n/README.md A5). My estimate for an 8-cell group is a 3-10x higher in-group pair rate (E), but the criterion at a 5% background needs ~50x (E, arithmetic below). Probability it reaches the strict criterion: ~3%.
5. **The more promising route is not growth but weights (E):** the 13.7 nS criterion is a ceiling at weight 1. The NES API sets any weight (no bound enforced) and the pair cap is 6.86 nS, so 13.7 nS needs only 2 inputs per cell at the cap. The best 8-set at p 5%, N = 128 has min in-degree 1.9 (sim, 12 draws, range 1-2) and at p 10% 2.8 (2-3); real realistic nets 1.0. See section 4.

## 1. Data and the coupling (M)
For every growth: one candidate pass (Dmax 0.3 um), Pyr->Pyr p/spp/in-degree at 15 D values 0.001-0.3 um, best 8- and 6-set (my search = the e2e allocator, validated in README.md) at D giving p ~0.05 and ~0.10. Pooled over all 76 x 15 points: log(spp-1) = 1.29 log p + 1.04 (so spp 1.06 at p 0.05, 1.47 at p 0.25 by this fit; the e4ctrl at its own D is above the line: 2.0 at p 0.245). Any knob that only scales arbor overlap moves a growth along this curve. See `fig_lever.png` (left: all 76 curves; colour = pyramidal dm).
Coverage: sampled knobs were pyramidal dm 0.1-1, radius 100-200, thickness 20-50, days 20-25, minsep 10-15, interneuron W 0.1-1 (e2e, 50 growths, LHS) and interneuron B_inf/tau/E (days_b). **Never varied in any growth with Pyr->Pyr read-out: pyramidal-axon B_inf/tau/E, dendrite branching, veer angles, history_power, growth_F/nu0 (fixed by team), per-cell attractors, single_attractor_per_growthcone.** The headline_h/i, linefix*, capacity_d runs are E4 (p 0.25-0.42, spp 2.0-3.6 at D 0.0175-0.05; D 1.5 saturates); they sit on the same coupling curve at high p and have no saved models to rescan (older runs; spp at p 5% not measurable there).
Regression of spp at p 5% (standardised, 50 e2e growths): log dm +0.028 (t 7.5), radius +0.013 (3.4), thickness +0.003, days -0.004, minsep +0.002, log W -0.006; seed SD of the residual 0.026. Max over the box = 1.21.

## 2. Candidate knobs, ranked
| # | knob (limit) | mechanism | effect on spp at p 5% | effect on hubs / best 8-set | status |
|---|---|---|---|---|---|
| 0 | **Weights up to the 6.86 nS pair cap** (API/STDP; not a growth knob) | ceiling criterion is at w = 1; 2 inputs x 6.86 = 13.7 nS | n/a | needs min in-degree >= 2-3 in the set: sim p 5% N 128 -> 1.9, p 10% -> 2.8 (E) | E; needs the C4c caps question settled (E4 control broke them) |
| 1 | pyramidal `dm.weight` -> 1.0 (hard 0.1-1.0) | stronger pull to dendrite attractor points: axons bundle around targets | +0.10 (1.05 -> 1.15) (E, in sampled range) | hubs x4.4 (M); best-8 pairs +9 at p 10%, +4 at p 5% (M) | **measured, small** |
| 2 | **per-cell group attractors** `idx.In.pyramidal.k.attractors/attractedto` (not a bio_ranges parameter; needs Randal's OK as "designed assemblies") | pulls member axons onto member dendrites only | in-group spp 1.1-1.4 (E) | in-group pair rate 3-10x background -> 8-set 10-30 of 56 pairs at global p 5% (E) | **untested for Pyr->Pyr**; Int->Pyr precedent 2.1x share (M) |
| 3 | `single_attractor_per_growthcone=true` (source: axon_direction_model.cc:718/725; `neuron::NextAttractor` rotates one chemical per cone) | one attractor per cone instead of the sum | a no-op with region-level chemicals (one NGF per region, as in the e2e configs); only meaningful together with #2 | focusing for #2 (E) | untested |
| 4 | days (20-25), radius, thickness | arbor size/volume: moves along the coupling curve | ~0 (M) | ~0 (M) | measured, dropped |
| 5 | pyramidal axon B_inf/tau/E, dendrite branching, veer, history_power | change arbor total length/shape: scales overlap, so mostly along the curve | ~0 to +0.05 (E, no data) | unknown | untested, low prior |
| 6 | `neuron_specific_attraction_switch`, `attraction_moderation_base` > 1 | both REDUCE repeated/hub contacts (source :602-607, :664) | negative | negative | wrong direction, skip |
| 7 | D_synmax PP | pure threshold on the closest crossing; arbors unchanged | moves along the curve only (M, D scan) | none | measured, no decoupling |
Other mechanisms looked for in the source and LEARNINGS: no co-fasciculation or bundling model exists in NetMorph (grep of Source/*.cc: none); multiple synapses per segment pair are "not implemented" (synapse_formation_model.cc:114-116), so a pair's synapse count equals its number of centreline crossings within D and can only rise through geometry (axon wrapping a target) or higher D (capped at 1.5 um for PP, where p saturates). Clustered contacts on one branch (Poirazi-Mel style) cannot be expressed through the pair API (BIO_SCOUT D).

## 3. Why even #2 is unlikely to reach the criterion (E, arithmetic)
Strict criterion: 52 of 56 pairs and 13.7 nS at 0.98 nS/synapse means in-group pair rate ~0.93 and spp ~2 (e.g. mean contacts per pair lambda ~2.6). Background lambda at p 5% = 0.051. Needed enrichment ~50x. Measured steering enrichment: odds 3.1x for 24-cell groups (A5, 0.24 -> 0.51 share); for 8-cell groups the per-pair rate gain could be 3-10x (E, no data). Dm 0.1 -> 1.0 gave hubs x4 but pair-set density only +1.2x at p 5%.

## 4. Non-growth check (E, `dmin.py`)
Best-8 set min in-degree (binary graph, my search): real regrow nets (p ~0.04) 1.0 (6- and 8-sets); real final_s12345 (p 0.12) 3.0; grow_009 (p 0.22) 6; e4ctrl 6. Generator at N = 96 / 128: p 5% 1.4 / 1.9; p 10% 2.3 / 2.8. With pair cap 6.86 nS a cell with in-degree d gets at most 6.86 d nS: d = 2 is the bare minimum for 13.7, but a 75% cue silences some inputs, so d >= 3-4 at ~4-5 nS each is the realistic need (E). That is reachable at p 10%, N 96-128 but not at p 5% or in the realistic nets. A weights-only test on existing graphs (lp_weights/math_run tools) costs no growth.

## 5. Preregistered growth design (written before any growth; <= 12 growths, 96 pyramidal + 20 interneurons, all knobs inside the hard limits; nothing started)
Base = e2e rank-1 setting (radius 183, thickness 38, minsep 15, interneuron W 0.1078, days 22, E4 D_synmax; D_PP scanned offline afterwards). Seeds new (61001-61012). Group = pyramidal indices 8g..8g+7. Steering lines as in `grow_arm.py`: remove region-level `In.attractedto=NGF_In` for steered cells, give each steered cell `idx.In.pyramidal.k.attractors=NGF_G<g>` and `attractedto=NGF_G<g> NGF_In_int`.
| arm | n | dm | steering | purpose |
|---|---|---|---|---|
| C control | 2 | 0.13 | none | same pipeline baseline |
| H dm | 2 | 1.0 | none | lever 1 |
| G8-hi | 3 | 1.0 | 12 groups of 8 | lever 2 |
| G8-mid | 2 | 0.5 | 12 groups of 8 | dose-response |
| G2 | 2 | 1.0 | 2 groups of 8, rest region-level | tests "designated group at low global p" |
| spare | 1 | | | NES crash regrow |
Checks before launch (not done yet): dry-run that the idx lines and raw D directives pass his tool/gen_autonm (the older grow_arm.py pipeline accepted them; the e2e/morph_tests2 generator is untested with them).
Read-outs (all offline): D_PP chosen so global p = 0.05 and 0.10; spp; in-degree var/mean; for steered arms the **designated group's** pair rate, spp, pairs present of 56, weakest-member input, min in-degree; best free 8-/6-set; strict criterion (>= 52/56 and >= 13.7 nS) and relaxed (>= 47, >= 9.8).
Predictions (80% intervals, all E):
- C: spp at p 5% 1.06 [1.03-1.10]; best 8-set 19 [16-24] pairs, 1.96 nS.
- H: spp 1.15 [1.08-1.25]; in-degree var/mean 14 [8-20]; best 8-set 23 [19-28] pairs at p 5%, 34 [28-44] at p 10%.
- G8-hi: designated-group pair rate at global p 5%: 0.25 [0.10-0.55] (14 of 56 pairs [6-31]); group spp 1.1 [1.03-1.4]; best group 22 [12-38] pairs; any group meeting strict criterion: 3%; relaxed: 8%; any group with min in-degree >= 3 within the 8: 35%.
- G8-mid: enrichment >= 60% of G8-hi's: 60%. G2: group rate within 25% of G8-hi's: 60%.
- Side effects: global Pyr->Pyr p at E4 D within +-30% of C (65%); Int->Pyr spp unchanged within 10% (80%); growth time/RAM as e2e (15-30 min, ~2.5 GB each).
Decision rules: G8-hi group pair rate >= 0.6 at p 5% -> a follow-up with 6-cell groups and a weights design; 0.3-0.6 -> combine with weights route (#0); < 0.3 -> steering cannot reach the criterion, drop the growth route and use weights/relaxed p.
Cost: 12 growths ~15-30 min each, 4 slots -> ~1.5-2 h wall, ~3 GB each (~12 GB peak), ~6 cores. Needs its own nesfarm instances on free ports; days-b's instances not touched. I will not start before you confirm.

## ADDENDUM A (2026-11-26, written after Part 1 and BEFORE any steering growth; section 5 above is unchanged)
**Bar for "a steered group qualifies" (from Part 1, WEIGHTS_RESULTS.md):** a designated 8-cell group (or a 6-cell subset) has min member in-degree >= 4 (K=8) or >= 5 (K=6) among its own members, so that programming member pairs to 6.86 nS can complete it. This replaces the earlier ">= 3" read-out. The pair-count/nS strict criterion is still reported.
**In-group pair rate this needs (E, `steer_mc.py`: independent directed pairs with probability q inside an 8-cell group):**
| q | P(8-group has all members d >= 4) | P(some 6-subset has all d >= 5, i.e. a complete 6-clique) |
|---|---|---|
| 0.4 | 0.000 | 0.000 |
| 0.5 | 0.003 | 0.000 |
| 0.6 | 0.064 | 0.000 |
| 0.7 | 0.33 | 0.000 |
| 0.8 | 0.77 | 0.03 |
| 0.9 | 0.98 | 0.36 |
So K=8 needs q ~ 0.6-0.7 (about 0.5 if one of ~36 groups is allowed to be lucky); K=6 needs q >= 0.85-0.9 (d >= 5 of 5 partners is a full clique). Background pair rate is 0.04-0.05 at the global p, so this is a 12-18x enrichment of the pair rate (not of lambda).
**Predicted probability (E):** my earlier in-group pair rate for G8-hi was 0.25 [0.10-0.55]. With that spread, P(at least one designated group in the whole design meets the K=8 bar) = 12% (80% interval 3-30%); K=6 bar 5%; P(typical group q >= 0.6) = 9%. Earlier statement "any group with min in-degree >= 3: 35%" stands as is for that weaker bar. Strict pair/nS criterion: 3%.
**Procedure for Part 2:** dry-run (generator accepts `idx.*` lines, NetMorph report echoes them) -> 12 growths on <= 4 slots in my own farm, one growth never overlapping another on the same NES (no concurrent sims on an instance) -> per steered group report in-group pair rate and min in-degree at global p 0.05 and 0.10 (D scan) -> run the Part 1 weights test only on groups meeting the bar.
