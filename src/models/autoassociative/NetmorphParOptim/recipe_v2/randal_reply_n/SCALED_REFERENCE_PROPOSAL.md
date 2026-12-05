# Reference values for a scaled-down CA3-like model (proposal, DRAFT)

Draft for Randal, 2026-12-04. Not sent. Offline work only: no growths, no simulations, no NES calls.
M = measured on our stored data. E = estimated or derived by us. Paths are relative to `recipe_v2/randal_reply_n/`. Literature rows are cited as `[#n]`, the index in the `literature` list of `realism_tester/profiles/ca3_verified.json`. Their evidence is described in `realism_tester/profiles/VERIFICATION_NOTES.md`.

## Why this note

We scored 96–300-cell patches against whole-CA3 numbers. A real CA3 pyramid gets about 12,000 recurrent synapses `[#45]`, mostly from cells outside any patch. That row is secondary and unverified. If a 128-cell patch keeps tissue p, each cell is left with only a handful of partners. The fix is to sort every tester measure by what it means at patch scale:

- **Group A, scale-invariant.** Per-cell or per-pair properties. Biology holds at any patch size.
- **Group B, function-preserving.** Network quantities. Set them so the patch keeps a functional property of CA3, then derive p from N.
- **Group C, geometry-limited.** Quantities capped by the disc. Set them relative to R, or mark them "not testable".

N below means pyramidal cells. Interneurons are added on top, as in our builds (128+27, 300+63). Geometry is as built: R200/T50 for both N, and R120/T30 for E4 (96+20).

## 1. Proposed classification and reference values

### Group A: same value at any N

| measure | rule | reference at N = 128 and N = 300 | literature row |
|---|---|---|---|
| interneuron fraction | absolute | 0.07–0.125, i.e. 10–18 interneurons at 128 and 23–43 at 300 (NES minimum is 16) | `[#0]` Aika 1994, Woodson 1989, Czeh 2013, Keller 2018 (V) |
| cell density | absolute | 165,200–172,400 /mm³. At T50 this needs R ≈ 74 µm (128) or 114 µm (300) | `[#3]` Jinno & Kosaka 2010, mouse (V) |
| interneuron axon length | absolute; slice value, so a lower bound | 21,535 ± 12,042 µm | `[#7]` Ascoli 2009 (V) |
| interneuron dendrite length | absolute; span of the verified PV means | 4,300–9,032 µm | `[#13]` Gulyas 1999 (CA1), `[#10]` Tukker 2013 (CA2/3) (V) |
| pyramidal dendrite length | absolute | 9,300–15,800 µm | `[#19]` Ishizuka 1995 (V) |
| interneuron dendrite reach | absolute (dendrites are not confined to the disc, `../knob_scout/FABLE_ANALYSIS.md` §4.7) | 392 ± 89 µm | `[#18]` Ascoli 2009 (V) |
| synapses per connected pair | absolute | PP 1–2; PI 1–3; IP 11; II 1 | `[#33]` Guzman, `[#34]` Sik/Gulyas (V); `[#35–36]` are CA1 model values |
| neurite density shape (ball index) | absolute shape; design tolerance | 0.5–2.0. Edge effect alone gives at most 1.0–1.9 for our arbors and discs (E, `scaled_ref/ballmc_out.txt`) | `[#41–44]`: no literature |

### Group B: hold a function, derive p from N

| measure | rule | N = 128 | N = 300 | basis |
|---|---|---|---|---|
| Pyr→Pyr p | p = d* / (N − 1), with d* = mean recurrent in-degree in the band 18–30 | 0.142–0.236 | 0.060–0.100 | lower edge (M): K40 nets failed at d ≈ 11–13 (`scale_a/K40.md`), V2T140 passed at 17.9 (`overnight/check/scores_goal/V2T140_c1/report.md`). Upper edge 30 is E: G300W_D013 over-recruited at 25 % cues with d 28.8 (`scores_goal/G300W_f1`) |
| memory member in-degree (from other members) | min ≥ 6 | 6 | 6 | M: a non-cue member fires with P 0.77 at 6 cued inputs and 0.00–0.11 at 0–4 (`scale_a/K40.md`). G300W completed 6/6 with d_min 6 |
| inhibitory contacts per pyramid | absolute, because basket input is local | ≥ 140 | ≥ 140 | `[#37]` Takacs 2015 (V; mouse, somatic basket terminals only) |
| pyramidal inputs per interneuron | d_PI ≥ 24, so p_PI ≥ 24 / N | ≥ 0.19 | ≥ 0.08 | E from one net: V2T140 at d_PI 24 passed the GABA stop test (first interneuron spike 5.2 ms, `scores_goal/V2T140_c1`). The literature row is an Ecker model parameter |
| Int→Pyr and Int→Int p | follow from the rows above; report only | — | — | `[#31–32]` are Ecker 2022 model parameters (0.25), not anatomy |

The real in-degree cannot be matched in any patch. 12,000 synapses at 1–2 per pair is 6,000–12,000 partners, so p would exceed 1 below N ≈ 6,000 (E). Spread over 210,000 CA3 cells `[#5]`, this implies a global p of 0.03–0.06 (E). That is consistent with the slice values 0.0092 `[#27]` and 0.089 `[#28]`. Those slice numbers are local p between nearby cells. They describe a piece of tissue, not a functional miniature (decision a).

### Group C: geometry-limited

| measure | rule | at R = 200 (both N) | basis |
|---|---|---|---|
| interneuron axon reach | gate only "spans the patch", reach ≥ R. Against biology it is not testable while 2R < 460 µm | ≥ 200 µm | `[#16]` 680 ± 207, `[#17]` 460–660 (V). Axons stay inside the disc (0.01 % of nodes outside; `PROCESS_LOG_2026-11-14_to_12-02.md` §5.4) |
| pyramidal axon length and reach; boutons per pyramid; targets per basket cell; total inputs per interneuron | not testable (whole-cell, mostly outside the patch). Report only; the patch versions follow from Group B | — | `[#23–26]`, `[#38–40]` |
| pyramidal dendrite reach | no source | — | `[#22]` TODO |

## 2. Our networks under full-size versus scaled values

Stored tester output only:

- V2T140: `overnight/grow/cards/V2T140_tester/results.json`.
- G300W_D013: `overnight/grow/cards/G300W_D013_tester/results.json`.
- E4: `faster_path/C_samples/tester/BASE_s*/results.json`, mean of 10 seeds.

Extraction is in `scaled_ref/pull.py` and its output in `scaled_ref/pull_out.txt`. Statuses follow the tester's rule (`realism_tester/rt/compare.py:43-51`): pass inside a range, within 2 sd, or within ±50 % of a single value. "Full" is the current `ca3_verified` row. Where there are several verified anatomy rows, a pass on any one counts as a pass.

| measure | grp | V2T140 (128) value: full / scaled | G300W_D013 (300) value: full / scaled | E4 (96) value: full / scaled |
|---|---|---|---|---|
| interneuron fraction | A | 0.174: F / F | 0.174: F / F | 0.172: P (within 50 % of 0.115, `[#2]`) / F |
| cell density (/mm³) | A | 33,300 (hull): F / F | 67,900 (hull): F / F | 85,500: F / F |
| interneuron axon length (µm) | A | 51,500: F / F | 53,300: F / F | 43,600: P / P |
| interneuron dendrite length | A | 5,738: P (vs 4,300) / P | 6,089: P / P | 6,699: F / P |
| pyramidal dendrite length | A | 20,250: F / F | 23,850: F / F | 27,920: F / F |
| synapses/pair PP, PI, IP | A | 2.19 F, 1.93 P, 3.87 F | 1.29 P, 2.73 P, 4.18 F | 2.05 F, 3.13 F, 4.30 F |
| ball index, axon (int / pyr) | A | 7.8 / 645: F / F | 9.2 / 1,023: F / F | 3,601 / 2,982: F / F |
| ball index, dendrites | A | 1.5 / 1.5: P / P | 1.8 / 1.4: P / P | 1.4 / 1.4: P / P |
| interneuron dendrite reach (µm) | A | 275: P / P | 275: P / P | 309: P / P |
| Pyr→Pyr p | B | 0.141: F / edge (band starts at 0.142) | 0.096: P (vs 0.089) / P | 0.284: F / P (band 0.19–0.32) |
| mean recurrent in-degree | B | 17.9: n/t / edge | 28.8: n/t / P | 27.0: n/t / P |
| median recurrent in-degree (diagnostic) | B | 5 | 9 | 16 |
| inhibitory contacts per pyramid | B | 86: F / F | 228: P / P | 43: F / F |
| Pyr→Int p (inputs per interneuron) | B | 0.19 (24): F / P | 0.18 (54): F / P | 0.33 (32): F / P |
| Int→Pyr p, Int→Int p | B | 0.82 F, 0.32 P / report | 0.86 F, 0.36 P / report | 0.51 F, 0.45 F / report |
| interneuron axon reach (µm) | C | 383: P (Ascoli) / P | 382: P / P | 136: F / P (R = 120) |

P = pass, F = flag, n/t = not testable, edge = within 1 % of the band edge.

**Tally of gated rows (M).**

| network | full-size: 18 rows | scaled: 17 rows |
|---|---|---|
| V2T140 | 6 pass | 6 pass + 2 edge |
| G300W_D013 | 9 pass | 10 pass |
| E4 | 4 pass | 8 pass |

**What changes:**

- **Group B rows move from flag to pass for all three networks.**
  - E4 gains the most. Its p of 0.28 at 96 cells is right for a 96-cell patch.
  - Under full-size values, that p was what pushed us to 300 cells.
- **The Group A failures do not move.** They are real morphology gaps, not scaling artefacts:
  - interneuron fraction;
  - density;
  - pyramidal dendrite 1.3–1.8× too long;
  - IP synapses per pair about 4 instead of 11;
  - axon balls.
- **Axon balls are real pile-ups.** The ball index is 8 to over 3,000, while edge effects alone give at most about 1.9 (E).
- **Hub-heavy in-degree.** The median in-degree is 30–60 % of the mean, so half of the pyramids get ≤ 5–16 inputs. This follows from the axon ball. A mean-only Group B target would hide it (decision d).
- **Caveat on circularity.** The lower edge of the d* band was set using V2T140's own recall pass, so V2T140 passing there is not independent evidence. Only K40 (fail at 11–13) and G300W (pass at 28.8) are independent of it.

## 3. The tester as an independent check, not a growth target

Last month the tester's bars served as search objectives. The reach bar was even moved after we saw the data (`PROCESS_LOG...` §5.2). We propose four rules:

1. **Every measure has exactly one role, fixed in the preregistration before any growth:**
   - *input*: set directly through growth parameters;
   - *exploration objective*: allowed to steer a search;
   - *acceptance test*: scored once on finalists and never used to steer;
   - *report only*.
   A measure that steered a search cannot also serve as its acceptance test.
2. **Group B targets become inputs.** This follows Randal's note that targets should be inputs, not outcomes we hunt for.
   - We would set d* (or p) up front through the existing D_synmax-to-p calibration (`overnight/grow/cards/*_dscan.json`).
   - Better still, use NetMorph's option to stop growth once partners connect, which lets d* be given directly. We have not tested this option yet. Its parameters and its effect on arbor length need a check first.
   - The tester then confirms the realised d* and p from the NetMorph output files. Its code is independent of the growth code.
3. **Group A rows are acceptance tests.** The search may explore arbor knobs freely, using its own cheap proxies (card lengths, the dscan). Group A is scored once, with the verified profile and the tolerances fixed in advance, and nothing is moved after the scores are seen.
4. **Group C rows are reported, never gated**, except the "spans the patch" check.

The ball index and the in-degree spread are design checks, not literature values. They stay diagnostics unless Randal promotes them (decision i).

**Small tester fixes (offline, tester code only, no NES):**

- Done 2026-12-05: `--profile` now defaults to `ca3_verified`, and every report shows the profile's verification status (`realism_tester/CHANGES_2026-12-05.md`).
- Add `--n-pyr` and `--radius` options that print the scaled column next to the full-size one. This applies to Tiffany's networks too.

## 4. Decisions for Randal

- **(a)** Is the patch a piece of tissue (keep local p 0.9–9 % and accept that recall will not complete) or a functional miniature (Group B rule)?
- **(b)** Which function anchors Group B: mean recurrent in-degree d*, or member in-degree ≥ 6 for a stated memory size K/N?
- **(c)** Is the d* band 18–30 acceptable? The lower edge sits between a measured fail (11–13) and a pass (17.9); the upper edge is an estimate.
- **(d)** Should the in-degree spread be gated as well, for example median ≥ half of d*? Ours is 5, 9 and 16.
- **(e)** Density or room for arbors? Tissue density means R ≈ 75–115 µm at T50, smaller than an interneuron dendrite. Or keep R200 and treat density as Group C?
- **(f)** Interneuron fraction: must it be ≤ 12.5 %, or is the stated over-representation (17 %) acceptable?
- **(g)** Should ≥ 140 inhibitory contacts per pyramid (mouse, somatic terminals only) and IP 11 synapses per pair (CA1 model) be gates or report-only?
- **(h)** Reach: drop the 380/390 µm bar and gate only on "spans the patch"?
- **(i)** Ball index 0.5–2 (no literature): gate or diagnostic?
- **(j)** May we add the scaled column (`--n-pyr`, `--radius`) to the tester? The default-profile change is already made.
- **(k)** Should the same scaled reference apply to Tiffany's work? Does she use measures not listed here?
- **(l)** Should we test NetMorph's stop-on-connect option as the way to impose d* as an input?
