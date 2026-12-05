# Randal's two morphology questions (2026-12-05)

Labels: M = measured by us, E = explanation or estimate, VERIFIED = source opened (per `realism_tester/profiles/ca3_verified.json` and `VERIFICATION_NOTES.md`), UNVERIFIED = not opened. Offline work only; no NES or growth was run.

## 1. Why are pyramidal dendrites 1.3–3× the literature length?

**Measured (M).**
- Mean pyramidal dendrite length per cell, grown networks:
  - E4 networks s66666 / s77777 (96 pyr, 25 days): 27.2k / 27.9k µm (`realism_tester/README.md` lines 81 and 95; `morph_tests/results_tables.md`; `CA3_MORPH_COMPARE.md` line 19: 27,922, SD 2,898).
  - days_b sweep (23 networks, 96 pyr, 20–25 days): 17.1k–30.3k µm per network mean (`days_b/scores.json`, metric `length.dendrite.pyramidal`).
  - G300W_D013 (300 pyr, 22 days): mean 23.9k, median 17.2k µm (tester run `realism_tester/report/G300W_D013_2026-12-05/summary.txt`). The median is lower because the distribution has a heavy tail (longest cell 155k–221k µm in s66666/s77777).
- Literature used (`realism_tester/profiles/ca3_verified.json`):
  - Ishizuka, Cowan & Amaral 1995, rat CA3 pyramidal, 9,300–15,800 µm (abstract only; VERIFIED as an abstract value).
  - Henze, Cameron & Barrionuevo 1996, rat CA3b, apical+basal 11,394 µm (abstract; sum is my arithmetic).
  - 12,481 ± 2,999 µm attributed to Tecuatl 2021 Table 1: UNVERIFIED (table not opened).
- Ratios: 27.2k / 15.8k = 1.7, 27.2k / 9.3k = 2.9; for G300W 23.9k gives 1.5–2.6. Against 12.5k the ratio is about 2 (`lit_gaps/LIT_GAPS.md` line 30). The "1.3×" end comes from the shorter networks in the sweep set against the top of the Ishizuka range.

**Cause (E).**
1. *NetMorph parameters.* The pyramidal dendrites are not customised: only interneuron axons and dendrites carry our van Pelt parameters (`CA3_MORPH_COMPARE.md` line 6: "Pyramidal arbors are not customised"); pyramids use NetMorph defaults. Defaults were not tuned to CA3 (nobody checked them against Ishizuka before 2026-11-25).
2. *Days.* Total length grows with simulated days. Across the 23 days_b growths the fit is about +1.0k µm per day (r = 0.50, M; other knobs varied at the same time, so it is rough). Moving from 25 to about 20 days would shorten the mean by ~5k µm but costs the interneuron axon length we need (days_b/README.md), so days cannot be used alone.
3. *NES conversion double-counting: not the cause of the number we report.* The converted NES files do store every neurite cylinder twice (`realism_tester/README.md` line 100). The tester reads only one copy, and on s66666 / s77777 the NES-file metrics and the NetMorph-folder metrics are identical (57 metrics, 0 differences; per-cell lengths agree to 0.00 µm; README line 82). The 27k figure also comes straight from the NetMorph folder. So the excess is real in the grown morphology. Anyone summing raw NES compartment lists without the tester's one-copy rule would get about 2× more, but that is not what the 1.3–3× refers to. E, high confidence; I did not re-run the NES comparison today.
4. *A small patch needs longer dendrites to get contacts (E).* Our discs hold few cells per volume: 300 pyramids in R 200 µm × 50 µm = 6.28e-3 mm³ is about 48,000 pyramids/mm³ (128 pyr: 20,000/mm³), against 165,000–172,000/mm³ measured in mouse CA3 (Jinno & Kosaka 2010, abstract, VERIFIED, mouse). With 3.5–8× fewer neighbours per volume, a pyramid must cover more length to find partners at the same Pyr→Pyr probability (our p target 0.02–0.10). So yes: a scaled-down patch with fewer cells plausibly needs longer dendrites to reach the same p, and part of the excess is the price of the small patch rather than an error of the growth rule. Also the dendrites reach 590–700 µm from the soma in a disc of radius 200 (`CA3_MORPH_COMPARE.md` line 49; tester G300W reach 590), which a real CA3 pyramidal cell does not do: Henze gives transverse/septotemporal extents 311 / 269 µm (CA3b, abstract; extents, not soma-to-tip). Reach of CA3 pyramidal dendrites has no verified literature value (TODO in the profile).

**Knob that would bring it down.**
- First choice: the pyramidal dendrite growth parameters, which are currently default (the same van Pelt knobs we vary for interneuron axons, i.e. `all_pyramidal_dendrites.B_inf / tau / E` or the neurite-class equivalents in the sheet). Lowering B_inf (or raising tau) cuts branching and total length. Not tested. Whether these parameters sit inside Randal's hard-limit table must be checked before use (`bio_ranges`); I did not check today.
- Second: fewer simulated days (≈ −1k µm per day, see above); this shortens interneuron axons too.
- Third: raise cell density (more cells in the same disc), which removes the "price of the small patch" and lets shorter dendrites reach the same p. This costs more neurons and a heavier sim.
- Expected side effect: shorter dendrites lower Pyr→Pyr p and synapses per pair; the recipe then needs a larger D_synmax (now 0.01–0.028 against the PP limit 1.5). That may be good news: the extreme small D_synmax was suspected to compensate for the long dendrites (`CA3_MORPH_COMPARE.md` line 57, untested).

## 2. What is the real CA3 interneuron axon reach?

Reach here means the per-cell maximum Euclidean distance soma-to-tip (our `reach_max.axon.interneuron`, mean over interneurons). The 390–870 µm range we used is CA1 and partly derived, so it was the wrong yardstick.

| Value | Source and tissue | Status |
|---|---|---|
| 680 ± 207 µm (type R, n=7); 476 ± 130 µm (type L-M, n=6) | Ascoli et al. 2009 J Comp Neurol 515:677–695, Table 5, soma-to-tip max, rat CA3b interneurons, juvenile slice, not PV-identified, axons truncated by slicing, so lower bounds | VERIFIED (text) |
| about 606 µm (n=12, truncated slice cells) | NeuroMorpho CA3 rat, my own computation (`lit_gaps/LIT_GAPS.md` line 15) | DERIVED, UNVERIFIED (API gave no checkable totals) |
| half-extents 460–660 µm (full extents 1.328 ± 0.279 mm mediolateral, 0.920 mm (± not read) anteroposterior, n=3 partial axons) | Tukker et al. 2013 J Neurosci 33:6809, rat CA2/3 PV basket cells, in vivo | extents VERIFIED (text); halving is my derivation; a bounding-rectangle extent is not soma-to-tip reach |
| 780–1,740 µm "from the cell body", derived to 390–870 µm | Booker & Vida 2018 Cell Tissue Res 373:619, CA1 PV basket, via review wording | UNVERIFIED, CA1, ambiguous (radius or full span); this is the range we used |
| full axon extent 1,185 × 1,042 µm | Sik 1995 / Bezaire & Soltesz, CA1 PV basket | UNVERIFIED (quote seen in a review), CA1 |
| 520–590 µm half-extent | Randal/CA1 reviews (`lit_gaps/LIT_GAPS.md` line 15) | SECONDARY, UNVERIFIED |

No source reports a CA3 PV or other CA3 interneuron axon reach measured on complete in-vivo-filled axons with soma-to-tip distance. CA3-specific verified numbers are slice-truncated (Ascoli) or only extents (Tukker).

**Is 380–390 µm too short, fine, or unknown?**
- Fine to modest, with a caveat (E). Our 382–383 µm (G300W_D013 382.4, V2T140 383.3; `overnight/check/SCORECARD_overnight.md`) lies within 1.5 SD of Ascoli's R mean (680 ± 207, 1.44 SD below) and 0.7 SD below the L-M mean (476 ± 130). Those are slice values that cut axons, so the true in-vivo CA3 reach is at least as large. Compared with Tukker half-extents (460–660) we are 17–42 % shorter. So 380 is not clearly wrong, but it is on the short side of every CA3 number and below the CA1 numbers. The honest label is: short side, true target unknown.
- The goal threshold of 380 µm (Q3) is therefore a pragmatic target set by what the growth could reach, not a literature-derived value.

**Does the R ≤ 200 µm disc cap reach?** Partly (E; I did not test clipping directly).
- A soma at the disc centre can be at most 200 µm (plus ≤ 25 µm vertical) from the edge; a soma at the rim can be up to 400 µm from the far side. The mean farthest in-disc distance for uniformly placed somata is R + E[r] = 200 + 133 ≈ 333 µm. Our mean reach_max of 382 µm exceeds that, so axons are not hard-clipped at the wall (they leave the nominal disc or the cells are not uniform), but a reach much above 2R = 400 µm cannot occur if the region confines growth, and the high ball index (8–9, axon density centre ÷ rim; `overnight/grow/cards/G300W_D013.json`) shows the axon packing in the middle. In short: R=200 puts a soft ceiling near 400 µm and the real reach of 600+ µm would need R of 300 µm or more, which is outside the hard limit (Q1: R ≤ 200).
- Consequence: we cannot show the 680 µm (Ascoli R) or 460–660 µm (Tukker) values in this geometry; 380–390 µm is close to what the disc allows. A real reach comparison needs either a bigger region or an in-region measure such as the fraction of the axon length that lies within the disc.
