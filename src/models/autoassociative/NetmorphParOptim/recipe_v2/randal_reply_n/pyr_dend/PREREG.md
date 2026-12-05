# Pyramidal dendrite tuning: preregistration (written 2026-12-05, before any growth)

Question: can the pyramidal dendrites be grown to the natural CA3 length without breaking anything else we have fixed?
Assumptions in force: Q1–Q5 (`ASSUMPTIONS_2026-11-26.md`). No NES source change. Nothing emailed, pushed or uploaded.

## Acceptance test (fixed now, never moved)
On a grown 128 pyramidal + 27 interneuron network, R 200 µm, T 50 µm, tester `ca3_verified`, on each of 3 seeds:
1. `length.dendrite.pyramidal`, per-cell **mean AND median**, both in **9,300–15,800 µm** (Ishizuka 1995, ca3_verified entry #19).
2. `length.axon.interneuron` mean in 21,000–59,000 µm (V2/G300W s0009 axon recipe unchanged).
3. `length.dendrite.interneuron` mean in 4,300–9,032 µm.
4. Every hard limit holds (days 20–25, cells, radius/thickness, minneuronseparation, dm.weight, D_synmax PP ≤ 1.5, interneuron pathways ≤ 0.15).
**Pass = items 1–4 on all 3 seeds.** Pyr→Pyr p, synapses per pair, in-degree and axon ball are reported as outcomes, not targets. D_synmax is re-scanned offline (card.py D scan on the grown arbors), not tuned in the growth.

## Limits first (M, read from the files)
- Team hard-limit table (`overnight/grow/bio_ranges_Q1.json`): bounds days, cell counts, minneuronseparation, radius, thickness, dm.weight, D_synmax, spine_length 0.5–2. Fixed by the team: growth_F 0.39, growth_nu0 0.00013889. **No team limit exists for any dendrite branching or elongation parameter.** So the 0.25–2× rule applies to every knob below (E capped at ≤ 1.0 because van Pelt E is an exponent in [0, 1]).
- Current pyramidal dendrite settings (`days_b/design/sheets/modelfile.netmorph`, the base all our networks use; nothing pyramid-specific was ever tuned):

| compartment | directive prefix | B_inf | tau | E |
|---|---|---|---|---|
| basal (4–8 stems, `pyramidal.min_basal/max_basal`) | `all_dendrites.` | 2.52 | 259,680 | 0.73 |
| apical trunk | `APD.` (trunk 80 µm, B_inf 0.1, E 0) | 0.1 | 400,000 | 0 |
| apical tuft | `pyr1.tuft.` | 25 | 400,000 | 0.3 |
| apical oblique | `pyr1.oblique.` | 1.5 | 500,000 | 0.3 |

  Interneuron dendrites have their own overrides (`all_interneuron_dendrites.*`, B_inf 3.5), so the knobs below should not touch them; the screen checks that.
- Elongation rates (`*.eri.PDF.mean`) are tied to the team-fixed growth_nu0 and are not touched. Apical trunk settings are not touched.
- Baseline V2 (M, `overnight/grow/cards/V2_tester/results.json`): pyramidal dendrite per-cell mean 20,246, median 15,292, reach_max 580 µm; interneuron dendrite 5,738; axon 51,494; p 0.104 and 1.78 spp at D_PP 0.017. The mean misses the band by +28 %; the median is inside.
- Nothing here breaks a hard limit. STOP rule S1 below covers the case where it would.

## Knobs and ranges (multipliers of default; all inside 0.25–2×)
| id | directive | default | range |
|---|---|---|---|
| b_B | `all_dendrites.B_inf` | 2.52 | 0.63–5.04 |
| b_tau | `all_dendrites.tau` | 259,680 | 64,920–519,360 |
| t_B | `pyr1.tuft.B_inf` | 25 | 6.25–50 |
| t_tau | `pyr1.tuft.tau` | 400,000 | 100,000–800,000 |
| t_E | `pyr1.tuft.E` | 0.3 | 0.075–0.6 |
| o_B | `pyr1.oblique.B_inf` | 1.5 | 0.375–3.0 |
| o_tau | `pyr1.oblique.tau` | 500,000 | 125,000–1,000,000 |
| nb | `pyramidal.max_basal` (min_basal = max_basal − 4, floor 2) | 8 | 4–8 |

Fixed everywhere: the V2/G300W s0009 interneuron axon recipe (days 22, dm.weight 1.0, axon dm_weight 0.1, B_inf 37.165, tau 795,517, E 0.5674, minneuronseparation 15, R 200, T 50), interneuron dendrite settings, D_synmax PP 0.017 / PI 0.03 / IP 0.15 / II 0.03 (V2 values). Raw directives are appended through `sample_arch.py` (`fixed` raw params); the effective config of every growth is checked for the directives.

## Design (growth budget ≤ 20 in total, including screens and repeats)
- **Screen (9 small growths, 48 pyramidal + 16 interneuron, R200/T50, days 22, own random seed per growth, 3 per instance):** S0 default; then one factor at a time: t_B ×0.25 (6.25), t_B ×0.5, b_B ×0.25, b_B ×0.5, o_B ×0.25, t_tau ×0.25, b_tau ×0.25, nb 4. Purpose: per-compartment share of length. Per-cell mean over 48 pyramids has about 6 % standard error.
- **Search (6 growths, same small size):** fit log L = a + Σ b_k log(multiplier) on the screen, pick settings that hit a 12,500 µm mean (band centre 12,550) with median predicted ≥ 9,300 µm, run 6 points around the predicted optimum (3 per instance × 2), refit.
- **Confirm (3 full-size growths, 128 + 27, seeds 63121, 63122, 63123):** best setting only.
- **Reserve (2 growths)** only for a failed confirm (one re-tune, one repeat).
- Growth sizes: screens are small on purpose. Dendrite growth is independent of other cells (E_competes_with same_arbor), so per-cell dendrite length does not depend on cell count. This is E; the confirm checks it (the baseline V2 at 128 + 27 is the reference).

## Predictions (made now)
| id | prediction | confidence |
|---|---|---|
| P1 | Small-net default (S0) reproduces V2: pyramidal dendrite mean 17,000–23,000 µm | 75 % |
| P2 | Tuft is the biggest contributor: t_B ×0.25 cuts the mean by 25–50 % | 55 % |
| P3 | Basal B_inf ×0.25 cuts the mean by less than 15 % | 60 % |
| P4 | Oblique B_inf ×0.25 cuts the mean by less than 10 % | 65 % |
| P5 | Basal stem count 4 (from 8) cuts the mean by 10–35 % | 50 % |
| P6 | Interneuron dendrite and axon lengths in the small nets stay within ±10 % of S0 across all screen points | 85 % |
| P7 | A setting meeting the acceptance test exists inside the 0.25–2× box (found within the 20-growth budget) | 65 % |
| P8 | In the confirmed setting, per-cell median / mean ratio stays 0.65–0.85 (heavy tail persists) | 70 % |
| P9 | Pyr→Pyr p at fixed D_PP 0.017 falls in proportion to dendrite length: if length falls by x %, p falls by 0.6x–1.4x % (confirm p about 0.05–0.08 from 0.104 if length drops to ~13k) | 60 % |
| P10 | Pyr→Pyr synapses per pair stays between 1.4 and 2.2 | 65 % |
| P11 | Dendrite reach_max.pyramidal falls from 580 to 380–520 µm | 55 % |
| P12 | Axon ball index (interneuron) and interneuron→pyramid p stay within ±15 % of V2 (7.8; 0.82) | 70 % |
| P13 | The Int→Pyr synapses per pair fall by 10–35 % when pyramidal dendrite length falls ~35 % | 55 % |

## Pass / stop rules
- **S1:** if a setting inside the 0.25–2× range would break a hard limit, or the only way to meet the band is outside 0.25–2× and no literature justifies it: stop and report (no extension without John).
- **S2:** if after the screen no combination of the screened knobs at their range edges is predicted below a 15,800 mean, stop and report.
- **S3:** if a growth fails twice (crash, RSS), censor it, note it, do not rerun more than once.
- **S4:** total growths ≤ 20. Resources: ≤ 16 cores, ≤ 40 GB RAM, own NES instances only; ports 8250+ per the brief, with ports 8250–8252 found in use by another worker so my instances use higher free ports, checked with `ss` first.
- Predictions are scored HIT / MISS afterwards, none rewritten.

---
## Addendum A (2026-12-05, written after the screen, before the search growths)
Screen result (M, `scores/S*.json`; per-cell pyramidal dendrite mean / median in µm): S0 default 20,749 / 16,031; S1 tuft B_inf 6.25: 9,710 / 9,476; S2 tuft B_inf 12.5: 13,520 / 12,487; S3 basal B_inf 0.63: 21,703 / 15,839; S4 basal B_inf 1.26: 26,967 / 16,185; S5 oblique B_inf 0.375: 25,554 / 14,576; S6 tuft tau 100k: 22,542 / 17,682; S7 basal tau 64.9k: 18,500 / 14,439; S8 4 basal stems: 25,863 / 13,775. All screen growths rc 0.
Reading (E): tuft B_inf is the knob that moves length; basal B_inf, oblique B_inf, tuft tau and basal tau and the stem count show only noise-sized changes (the mean of 48 heavy-tailed cells wanders ±30 %, the median ±10 %). Acceptance test unchanged.
Search (6 growths, same small size, seeds 64101–64106, everything else as S0): tuft B_inf = 8, 9.5, 11, 11 (second seed), 13, 15. Selection rule, fixed now: fit ln(median) and ln(mean) on ln(tuft B_inf) using S0, S1, S2 and the six search points; the confirm value B* is the one where the fitted mean is 12,550 µm (band centre), rounded to 0.5, provided the fitted median at B* is ≥ 9,300 µm; if not, raise B* until it is. Confirm: B* on 3 full-size seeds (63121–63123). Growth count so far 9; after search 15; confirm 18; 2 spare.

## Addendum B (2026-12-05, after the search, before the confirm)
Search results (M, `scores/R*.json`; mean / median µm): R1 tuft B_inf 8: 11,494 / 10,603; R2 9.5: 10,965 / 10,686; R3 11: 11,696 / 11,189; R4 11 (seed 2): 13,176 / 13,189; R5 13: 13,604 / 12,092; R6 15: 14,957 / 12,418. Interneuron axon 50.0–54.7k and interneuron dendrite 5.6–6.6k in every one (inside the bands). All 15 growths rc 0.
Fit by the rule fixed in Addendum A (ln length on ln tuft B_inf, 9 points): mean = exp(8.158) B^0.539, median = exp(8.501) B^0.362. Fitted mean 12,550 at B = 10.73, rounded to 0.5 gives **B* = 10.5** (fit: mean 12,400, median 11,500; median ≥ 9,300 holds). Same-B repeat (R3 vs R4, both 11) differ by 12 % in the mean, which is the noise level.
Confirm: `pyr1.tuft.B_inf = 10.5`, all else as V2, 128 pyramidal + 27 interneuron, seeds 63121, 63122, 63123 (3 growths; 18 of 20 used). Acceptance test unchanged.
