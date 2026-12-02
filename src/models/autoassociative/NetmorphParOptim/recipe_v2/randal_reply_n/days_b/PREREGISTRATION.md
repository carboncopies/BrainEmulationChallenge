# PREREGISTRATION days_b: days + interneuron-axon branching round (written 2026-11-26, before any growth; not edited afterwards)

## Question
Does varying `days` and the interneuron-axon branching parameters get interneuron axon reach >= 390 um (mean over cells of per-cell max reach) with axon ball index <= 2, while Int->Pyr synapses per pair (spp) and Pyr->Pyr p stay usable? e2e best: reach 371, ball 7.8.

## Hard limits (bio_ranges.json + gen_autonm HARD_LIMITS)
Only these are limited: days 20-25, minneuronseparation 10-15, radius 100-200, thickness 20-50, dm.weight 0.1-1.0, D_synmax (<=1.5 PP, <=0.15 others), pyramidal 16-300, interneuron 16-128. `growth_F` and `growth_nu0` are fixed by the team: NOT varied. **The table has no limit for van Pelt B_inf, tau, E.** The ranges below are my own bounds (about 0.25-2x the E4 values), not team limits. They need Randal's confirmation before being called "biological".

## Design: 30 growths, LHS (seed 20261126), seeds random per growth (sample_arch.py)
Varied (4):
| parameter | range | E4 value |
|---|---|---|
| days (integer) | 20-25 (hard limit) | 22 in selected setting |
| all_interneuron_axons.B_inf | 5-40 | 20 |
| all_interneuron_axons.tau | 4e5-5e6, log-uniform | 1,681,541 |
| all_interneuron_axons.E | 0.1-0.8 | 0.319 |

Fixed at the e2e rank-1 selected setting: radius 183, thickness 38, pyramidal dm 0.1303, interneuron W 0.1078 (with the `all_interneuron_axons.direction_model` line, E1), minneuronseparation 15, 96 pyramidal + 20 interneurons, D_synmax at E4 values (scored with the counter; D scan afterwards), pyramidal-axon and dendrite branching unchanged. Files: `spec_daysb.json`, `design/`.
Follow-up (not LHS, max 4 growths, only after the 30 are scored): the best 1-3 settings by the surrogate regrown with W = 0.3 (to see whether spp can be bought back), chosen before they run and logged.
Holdout: sample index mod 5 == 4 (6 growths), never used for fitting.

## Predictions (numbers, confidence)
- P1 days: reach at days 25 exceeds reach at days 20 by >= 25 um in the fitted surrogate (75%). Arbor lengths rise with days, +5 SD or more over the range (80%).
- P2 branching: higher interneuron B_inf lowers mean reach (more tips share the elongation), by >= 20 um over the range (55%). tau and E move reach by < 20 um (60%).
- P3 largest standardized effect on reach is days (55%), on log ball is B_inf or E (50%).
- P4 any grown network has reach >= 390: 40%. Any network has ball <= 2: 8%. Both together: 5%. Lowest ball in the 30: >= 4 (85%).
- P5 pyramidal-driven statistics barely move with the interneuron-axon branching: Pyr->Pyr p within 1 seed SD across B_inf/tau/E, but moves with days (+2 SD, as screened) (65%).
- P6 Int->Pyr spp at E4 D stays at 1.2-2.0 (low W) in all 30 (75%). Regrowth with higher W (follow-up) gets spp >= 2.5 at E4 D but reach drops by >= 20 um (65%).
- P7 holdout RMSE <= 1.25 seed SD for reach and log ball (60%). Counter within 2.5% of real contacts on >= 90% of growths (85%).

## Stop rules
- Success: a grown network with reach >= 390 and ball <= 2. Then the LHS still finishes (sensitivity), the follow-up is replaced by regrowth of that setting on 2 new seeds.
- Futility: none before the 30 are done. After scoring, if no grown network has reach >= 390 and the surrogate (training set, 95% upper band) puts reach < 390 everywhere in the box, I report "not reachable within these ranges" and run no follow-up beyond the W = 0.3 check.
- Hard stops: >= 4 NES crashes, the W check failing (report contrib.w for all_interneuron_axons must equal 0.11, and B_inf/tau/E must show in the report if it prints them), any cap breach (48 cores, 250 GB), or 5 h wall. I report early on any of these.
- Resources: max 7 instances on 8700-8760, pinned CPUs 16-47 (32 cores), <= 3 growths each, build nes-linefix, own sims deleted when scored, saved models kept (-savemodels on every growth).
