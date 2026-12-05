# Pyramidal dendrite tuning to natural length (2026-12-05)

Preregistration: `PREREG.md` (written before any growth; Addendum A after the screen, Addendum B after the search, both before the next stage). Assumptions Q1–Q5. No NES source change. Nothing emailed, pushed or uploaded. 18 of 20 growths used.

## Question
Can the pyramidal dendrites be brought into the natural CA3 length (per-cell mean AND median 9,300–15,800 µm, Ishizuka 1995, `ca3_verified` #19) while the V2/G300W interneuron arbors stay as they are (axon 21,000–59,000 µm, interneuron dendrite 4,300–9,032 µm)?

## Answer (M)
**Yes, with one change: apical tuft branching `pyr1.tuft.B_inf` 25 → 10.5 (×0.42).** All three confirm seeds (128 pyramidal + 27 interneuron, R200/T50, days 22, V2 axon recipe) pass the acceptance test.

| seed / growth | pyr dendrite mean | pyr dendrite median | int axon | int dendrite |
|---|---|---|---|---|
| C1 (63121) | 12,098 | 11,195 | 51,277 | 5,681 |
| C2 (63122) | 12,563 | 11,912 | 52,328 | 6,632 |
| C3 (63123) | 12,681 | 11,627 | 53,583 | 5,832 |
| band | 9,300–15,800 | 9,300–15,800 | 21,000–59,000 | 4,300–9,032 |
| V2 reference (one seed, default tuft 25) | 20,246 | 15,292 | 51,494 | 5,738 |

Hard limits: no hard limit covers any dendrite parameter; days 22, D_synmax PP 0.017 (limit 1.5), other pathways unchanged (0.03 / 0.15 / 0.03). Files: `scores/C*.json`, `tester/C*/report.html` (realism tester, profile `ca3_verified`), `dscan_C.json`, `outcomes.txt`.

## Limits first (M)
- Team limit table (`overnight/grow/bio_ranges_Q1.json`): none for B_inf / tau / E / nu0 of any dendrite class; growth_F and growth_nu0 are fixed by the team and were not touched. The 0.25–2× rule therefore applied (all tested values inside it; E ≤ 1).
- Defaults in use (`days_b/design/sheets/modelfile.netmorph`): basal `all_dendrites` B_inf 2.52, tau 259,680, E 0.73 (4–8 stems); apical trunk `APD` B_inf 0.1, E 0; apical tuft `pyr1.tuft` B_inf 25, tau 400,000, E 0.3; oblique `pyr1.oblique` B_inf 1.5, tau 500,000, E 0.3. Nobody had tuned any of these to CA3.

## Screen (9 small growths, 48 pyr + 16 int; M)
Per-cell mean / median µm: S0 default 20,749 / 16,031; tuft B_inf 6.25: 9,710 / 9,476; tuft 12.5: 13,520 / 12,487; basal B_inf ×0.25: 21,703 / 15,839; basal ×0.5: 26,967 / 16,185; oblique B_inf ×0.25: 25,554 / 14,576; tuft tau ×0.25: 22,542 / 17,682; basal tau ×0.25: 18,500 / 14,439; 4 basal stems: 25,863 / 13,775. Small-net default reproduces V2 (20.7k vs 20.2k), so cell count does not matter for per-cell dendrite length (E, supported).
Reading (E): only the tuft branching moves the length; every other knob is inside the noise (the mean of 48 heavy-tailed cells wanders ±30 %, the median ±10 %). The tuft produces the few very long cells (a tail to 155–220k µm in earlier networks).

## Search (6 small growths; M) and fit
Tuft B_inf 8 / 9.5 / 11 / 11 / 13 / 15 gave means 11.5k / 11.0k / 11.7k / 13.2k / 13.6k / 15.0k (medians 10.6k–13.2k). Fit on 9 points: mean = exp(8.158)·B^0.539, median = exp(8.501)·B^0.362; rule-selected B* = 10.5 (fit mean 12.4k, median 11.5k). The confirm means came out 12.1–12.7k, i.e. within 3 % of the fit (E, the fit transfers to full-size nets).

## Prediction scorecard
| id | prediction | result | verdict |
|---|---|---|---|
| P1 | small-net default 17–23k | 20.7k | HIT |
| P2 | tuft ×0.25 cuts the mean 25–50 % | −53 % (median −41 %) | MISS (a bit stronger) |
| P3 | basal B_inf ×0.25 cuts mean < 15 % | +5 % (no cut) | HIT |
| P4 | oblique ×0.25 cuts mean < 10 % | +23 % (noise) | HIT (by letter) |
| P5 | 4 basal stems cut mean 10–35 % | mean +25 %, median −14 % | MISS |
| P6 | interneuron dendrite and axon within ±10 % of S0 across screen | one point −15 % (interneuron dendrite, S5); rest within | MISS |
| P7 | an acceptable setting exists inside the box within budget | B 10.5, 3/3 seeds pass | HIT |
| P8 | median/mean 0.65–0.85 | 0.92–0.95 (the tail is gone) | MISS |
| P9 | p at fixed D_PP falls in proportion to length (0.6–1.4×) | p rose from 0.104 to 0.112–0.124 although length fell 38 % | MISS |
| P10 | PP synapses per pair 1.4–2.2 | 2.14, 1.68, 1.75 | HIT |
| P11 | dendrite reach 380–520 µm | 547–560 (V2 580) | MISS |
| P12 | axon ball and Int→Pyr p within ±15 % of V2 | ball −19 %, −20 %, −31 % (6.3, 6.2, 5.3 vs 7.8); Int→Pyr p within 5 % | MISS |
| P13 | Int→Pyr spp falls 10–35 % | −13 %, −14 %, −13 % | HIT |
Hits 6, misses 7 of 13. The size of the effect on p (P9) and on the tail was the main surprise (see below).

## Effects on the network (M; V2 is one seed at D_PP 0.017, confirm seeds differ, so single comparisons carry seed noise)
- **Pyr→Pyr p and spp at the grown D_PP 0.017:** p 0.112 / 0.124 / 0.120 (V2 0.104); spp 2.14 / 1.68 / 1.75 (V2 1.78). **p did not fall.** Shorter dendrites did not reduce contacts here; the cut tuft is mostly far from axons, and the pyramidal axon is unchanged (E; not tested separately).
- **D_PP scan (offline counter, `dscan_C.json`):** D_PP for p 0.096 (FULL band middle) is 0.0129 / 0.0115 / 0.0122 (V2: 0.0151); for p 0.141 it is 0.0258 / 0.0207 / 0.0218 (V2: 0.028); for p 0.05 it is 0.0047–0.0052 (V2: 0.0063). All far below the PP limit 1.5.
- **Pyr→Pyr in-degree:** the maximum falls: at D_PP 0.015, 87 / 121 / 119 (V2 124); at 0.01, 76 / 106 / 109 (V2 119). In seed C1 the hubs are clearly smaller; C2 and C3 less so. Mean in-degree (syn_dendrite from pyramidal) 30.5 / 26.5 / 26.6 vs 23.5. The memory search was not run on these networks.
- **Axon ball (interneuron):** 6.3 / 6.2 / 5.3 vs 7.8; reach_max 378.7 / 402.4 / 406.1 vs 383.3. **C1's reach (378.7) is 1.3 µm under the 380 goal**; C2 and C3 pass. Interneuron axon length is unchanged (51–54k). Ball ≤ 2 remains missed.
- **Int→Pyr:** p 0.78 / 0.82 / 0.81 (V2 0.82); spp 3.37 / 3.33 / 3.37 (V2 3.87), −13 %.
- **Dendrite shape:** ball index 1.37–1.45 (V2 1.55); reach_max 547–560 µm (V2 580), still above the 311/269 µm Henze extents (not reach-like-for-like).

## Conclusion
- One knob, the apical tuft branching, sets the pyramidal dendrite length. Setting `pyr1.tuft.B_inf = 10.5` (default 25) gives per-cell mean 12.1–12.7k and median 11.2–11.9k µm on three seeds, inside Ishizuka's 9.3–15.8k, with the interneuron arbors unchanged in length. Cost: 18 growths, about 1.5 h wall (screens and searches 8–15 min each, full confirms 31–33 min).
- The change did not lower the connection probability at a given D_synmax, so no larger D_synmax is needed for the same p; the D needed for a given p is a little smaller (about 15–25 %).
- Not done / limits: the memory search and recall tests on the new networks; a separate test of why p did not fall; only one setting confirmed (B 10.5); dendrite reach (550 µm) is still long in a 200 µm disc; the basal-stem and oblique knobs were screened once at one value each (noise-limited), so "no effect" means "no effect detectable with 48 cells".
- Procedure notes: directives were appended as raw `nm.*` columns (the effective configs show them); the length drop confirms they took effect. Ports: 8250–8252 were in use by another worker, so my three instances used 8270–8294 (checked free with `ss`), pinned first to CPUs 48–63 and, after CoS flagged an overlap with inhib-c, re-pinned to 32–39,56–63 (verified own PIDs, growths not restarted). Instances were shut down with `nesfarm down --tag pds`; all six PIDs verified gone. RAM: nesfarm's machine-wide RAM cap was set to 300 GB because Randal's NES holds 236 GB; my own instances stayed at 1.9 GB each (cap 40 GB).
