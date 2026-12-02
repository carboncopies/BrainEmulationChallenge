# Job C: fewer growths per pathway model. Results on the growths we already have (2026-11-25)

Preregistration: `PREREGISTRATION_C.md`, written before any fit and not edited since. Scripts: `assemble.py` → `dataset.json` (97 rows), `analysis.py` → `results.json`, `fig.py` → `fig_learning_and_sampling.png`. Tester runs on the 17 stored outputs: `tester/<name>/`. No NES run was made; at most 8 cores were used.

## Short answer
- **One growth gives every pathway statistic at once.** The real question is how many growths one shared design needs, not how many each pathway needs.
- **Few parameters matter for each statistic, and they separate cleanly.**
  - Connection probabilities follow tissue geometry (cell count / volume).
  - Synapses per pair, reach and ball follow axon attraction dm.
  - Each pathway-specific knob (Pyr→Pyr D_synmax; interneuron-only axon weight) moves only its own pathway.
- **With the 2 sensitive inputs we varied (cells, dm), a quadratic or GP model reaches the seed-noise floor at 6–15 growths per statistic.** On a setting it has never seen, the error is 0.5–0.8 seed SD.
- **A sequential search on the model reaches a target region in a median of 5–9 growths** (90th percentile 8–16). Random or Latin-hypercube draws need 8–38, and 5–30% of runs miss within 60 growths.
- **Our estimate: about 40–60 growths in total for all four pathway models plus the search, instead of 700–2,200 per pathway.** That holds only for the parameters tested here. Parameters never varied on the fixed build need a cheap screen first (see Protocol).

## Data
| set | growths | varied | metrics |
|---|---|---|---|
| BASE10 | 10 | seed (E4) | realism tester, run now (8–20 s each) |
| MT1 morph_tests | 24 | all-axon dm 0.9/0.5/0.2/0.1; attraction mode; 4 seeds | tester |
| MT2 morph_tests2 | 39 | cells 116–348 at constant density; dm 0.9/0.2/0.1; density control; 3 seeds | tester |
| FR fresh_run | 7 | Pyr→Pyr D_synmax 0.035 (5 seeds, same arbors as BASE10); pyramidal group steering (2) | tester, run now |
| TOP A/B arms | 17 rows | interneuron-only W 0.3/0.6/1.0, interneuron steering, Pyr D_synmax 0.035/0.05 (2 seeds) | bars.py README values; they match the tester to 3 digits on both shared baselines |

These are 95 growth runs in total (97 rows; the two TOP baselines are BASE10 s33333 and s44444 again). Excluded: re-prunings, post-hoc thinning, and the pre-fix-build arbor runs.

## (a) Sensitivity
Seed noise (BASE10, E4, 10 seeds), as coefficient of variation:
- Pyr→Pyr p 0.284 ± 0.033 (12%); Int→Pyr p 10%.
- Pyr→Int and Int→Int p 22–24%.
- Synapses per pair: Pyr→Pyr 9%, Int→Pyr 11%, Pyr→Int 28%, Int→Int 34%.
- Reach 6%; log ball 5%.

Share of variance on MT2 (size × dm, 3 seeds):
| statistic | size | dm | seed | interaction |
|---|---|---|---|---|
| p, all 4 pathways | 0.63–0.72 | 0.12–0.24 | 0.10–0.14 | ≤ 0.07 |
| synapses per pair, all 4 | 0.03–0.05 | 0.83–0.90 | 0.04–0.09 | ≤ 0.04 |
| interneuron reach | 0.04 | 0.95 | 0.00 | 0.00 |
| log ball | 0.01 | 0.97 | 0.00 | 0.02 |

Effects in units of BASE10 seed SD ("–" = not measured; full table in `results.json` → sensitivity):
| change | p PP | p IP | spp PP | spp IP | spp PI | reach | log ball |
|---|---|---|---|---|---|---|---|
| dm 0.9→0.1 (x1) | −2.8 | +0.7 | −4.3 | −5.1 | −1.7 | +27.6 | −16.4 |
| cells 116→348, dm 0.9 | −4.0 | −3.7 | −1.7 | −2.6 | −0.4 | +8.2 | −1.6 |
| cells 116→348, dm 0.1 | −2.1 | −2.9 | −0.1 | −0.5 | −0.1 | +4.7 | +1.9 |
| half density, 116 cells | −1.3 | −1.6 | −0.2 | −0.4 | −0.1 | +2.4 | +0.8 |
| same volume, half the cells (116 vs 232) | +0.1 | +0.5 | −0.4 | 0.0 | 0.0 | +0.4 | −0.3 |
| Pyr D_synmax 0.0175→0.035 (paired, same arbors) | **+3.6** | 0.0 | **+4.7** | +0.1 | −0.1 | +0.1 | 0.0 |
| Pyr D_synmax →0.05 (2 seeds) | +5.0 | – | +9.1 | – | – | – | – |
| interneuron-only W 0.9→0.3 (2 seeds) | +0.1 | – | 0.0 | **−3.7** | 0.0 | – | – |
| attraction to somata only | −0.6 | +0.9 | −2.6 | −3.2 | −1.0 | +3.3 | −7.5 |
| somata + dendrite nodes | −0.1 | −0.1 | 0.0 | −0.5 | −0.1 | +0.6 | 0.0 |

Reading:
- **Connection probability is set by tissue volume and geometry, not by cell count.** The same volume with half the cells changes p by ≤ 0.5 SD.
- **Pathway-specific knobs stay in their pathway.**
  - Pyr→Pyr D_synmax moves Pyr→Pyr p and spp by 3.6–9 SD, and every other pathway by ≤ 0.1 SD. It does not change the arbors (identical segment counts).
  - Interneuron-only W moves only Int→Pyr spp.
- **Each pathway model therefore needs about 3–4 inputs:** volume/cells, dm, and that pathway's own knob(s).
- **Not assessable on our data (never varied on the fixed build):** days, minneuronseparation, interneuron D_synmax, and every growth and branching parameter (van Pelt B_inf, tau, E, elongation). Their sensitivity is unknown, not zero.

## (b) How many growths a surrogate needs
Data: 52 growths at 13 (cells, dm) settings (MT2 plus MT1's dm arms). Random training subsets of size k (60 repeats each). The table gives the held-out RMSE divided by the pooled seed-noise SD. "Noise-limited" means ≤ 1.25.
| statistic | quadratic | GP | 3-NN | leave-one-setting-out, best model (arm-mean RMSE / SD) |
|---|---|---|---|---|
| Pyr→Pyr p | 12 | 12 | 20 | 0.73 (quadratic) |
| Int→Pyr p | 15 | 15 | 30 | 0.54 (GP) |
| Pyr→Pyr spp | 6 | 6 | 12 | 0.77 (quadratic) |
| Int→Pyr spp | 6 | 10 | 12 | 0.51 (quadratic) |
| reach | 15 | 15 | never (≤ 40) | 0.64 (quadratic) |
| log ball | 30 | 10 | 40 | 0.52 (GP) |
- **Best model per statistic: noise-limited at 6–15 growths with 2 inputs.** More data then mainly averages seed noise. Statistics with high seed noise (Pyr→Int, Int→Int; CV 22–34%) need replicates or more growths to pin a mean, not a richer model.
- **Caveats:**
  - These are random row splits of a grid with seed replicates. The leave-one-setting-out column is the fairer interpolation test.
  - Only 2 inputs were tested.
  - The extension to 3–4 inputs is a rule of thumb (quadratic coefficients: 6 for 2 inputs, 10 for 3, 15 for 4; × ~2 growths per coefficient), not measured.

## (c) Sequential vs random sampling (simulated on the GP fitted to all 52 growths, plus seed noise)
Growths until the first one whose true value lies in the target region, over 30 repeats with a budget of 60:
| target (feasible share of the box) | random | Latin hypercube | sequential GP |
|---|---|---|---|
| T1: Pyr→Pyr p ≤ 0.16, reach ≥ 370 µm, Int→Pyr spp ≥ 1.55 (2.3%) | 32 (p90 > 60) | 38 (p90 > 60) | **5 (p90 8)** |
| R1–R4: random ±1 SD boxes (2.2–5.0%) | 18–38 | 14–38 | **6–8 (p90 11–12)** |
- **Sequential search needs 3–6× fewer growths, and it never failed within budget.** Random and LHS missed in 1 to 10 of 30 runs per target.
- **Adding 2 or 5 irrelevant parameters did not change this.** Random sampling is unaffected by dimensions that do not matter. The GP slowed by about 1 growth (medians 5–9).
- The realistic targets (Pyr→Pyr p 0.9–10%, reach 390–870 µm, Int→Pyr spp ≥ 4 together) lie **outside** the region our parameters reach. A 13-setting model already shows that. A 700-sample model would only confirm it.

## (d) Can small tissue predict big tissue?
- **Synapses per pair are not size-free at dm 0.9.** From x1 to x3 (116 → 348 cells), Int→Pyr spp falls 30%, Int→Int 27% and Pyr→Pyr 16%. At dm 0.1 they fall 2–15%.
- **Connection probability falls as a power law in cell count.** Exponents fitted on x1–x2:
  - Pyr→Pyr: −0.66 (dm 0.9), −0.52 (0.2), −0.38 (0.1). Per seed, all 4 sizes: −0.44 to −0.75.
  - Int→Pyr: −0.31 to −0.67.
  - Pyr→Int and Int→Int: −0.6 to −1.3.
- **Predicting x3 from x1–x2:**
  - It works for Pyr→Pyr and Int→Pyr p at dm 0.1 (error 0.1–0.4 SD), for Int→Pyr and Pyr→Int spp (≤ 1.8 SD), and for reach (≤ 1.5 SD).
  - It fails at dm 0.9 for every p (error 5–10 SD). The drop flattens from x2 to x3, which also has a thicker slab (32 vs 30 µm).
  - It fails for Pyr→Pyr spp in SD units: the error is small in % (≤ 3%), but the x3 seed spread is tiny.
- **Verdict:** small growths can stand in for big ones only for synapses per pair and reach at low dm, and for p at low dm with a measured exponent. At least one large growth per dm level is still needed to anchor p.
- **Note on Randal's `sample_growth.py`** (branch rkoene-20261104-schema-tree). It grows only a few neurons per population and reports length, terminals and branch points, with no synapses. It can screen growth and branching parameters cheaply (single cells, seconds to minutes). It cannot give connectivity statistics: those depend on density, which it removes.

## (e) Is the label function free?
- Realism tester: 8–20 s per 116-cell growth (17 runs, 4 at a time), against a growth time of about 45 min. That is 0.3–0.7%.
- Capacity proxy (`morph_tests2/capacity.py`): 1.3 s at 96 pyramidal cells, and 127 s at 288 (sampled lower bound), against 7.7 h of growth (0.5%).
- **Yes, both are essentially free.** Every growth should be scored with both. Then one growth labels all four pathways, plus reach, ball and capacity.

## Prediction scoring (PREREGISTRATION_C.md)
1. Size explains more of Pyr→Pyr p than dm: HIT (0.70 vs 0.15). Ball and reach > 80% from dm: HIT (0.97, 0.95).
2. dm and interneuron W move Int→Pyr spp ≥ 2 SD: HIT (5.1, 3.7). Pyr D_synmax moves Pyr→Pyr p ≥ 3 SD: HIT (3.6).
3. Somata-only attraction moves ball ≥ 2 SD (7.5) and Pyr→Pyr p < 1 SD (0.6): HIT.
4. BASE10 SD of Pyr→Pyr p in 0.02–0.04: HIT (0.033).
5. Noise-limited by k ≤ 15 for p PP, spp IP, reach, log ball: HIT (12, 6, 15, 10). k-NN needs ≥ 2×: 3 of 4 (p PP only 1.7×).
6. Sequential ≤ 0.5× random: HIT (all 5 targets). Gap grows with irrelevant dimensions: MISS (it does not).
7. Pyr→Pyr exponent in [−0.6, −0.3] at every dm: MISS (dm 0.9: −0.66; per seed down to −0.75). x1–x2 predicts x3 p within 2 SD: MISS (fails at dm 0.9). Int→Pyr spp change > 20% at dm 0.9 (−30%) and < 15% at dm 0.1 (−13%): HIT, HIT.
8. Tester < 2% of growth time: HIT (≤ 0.7%).

Totals: 13 clauses, 10 HIT and 3 MISS.

## Protocol: about 50 growths instead of 700–2,200 per pathway
1. **Screen untested parameters cheaply (0 full growths).**
   - Use `sample_growth.py` with single neurons for growth and branching parameters, days and length. Our data shows length is unaffected by the direction knobs.
   - Keep a parameter if it moves length or branching by more than the seed spread.
   - For days, minneuronseparation and interneuron D_synmax, run a one-at-a-time check on small tissue: 2 levels × 3 seeds = 6 growths per parameter, at 116 cells (~45 min each). Keep a parameter if it moves any pathway statistic by ≥ 2 seed SD.
2. **Shared design: 30–40 growths, Latin hypercube or space-filling.**
   - Inputs: volume (2–3 levels only, because large tissue costs ~N² time), dm, and the kept pathway knobs. These are each pathway's D_synmax and the interneuron W; they can all vary in the same growths, because each one moves only its own pathway.
   - Score every growth with the realism tester and the capacity proxy.
   - Fit one quadratic or GP per pathway statistic, on 3–4 inputs each: 10–15 coefficients, so about 20–30 growths per model are noise-limited, and the 30–40 shared growths cover all of them.
3. **Check the model first.** Leave-one-out error should be ≤ 1.25 seed SD.
   - If the target region lies outside the model's range, stop and report it. This is where our CA3 targets stand today.
4. **Sequential search: 5–15 growths.** Pick the next setting by the probability of landing in the target region (a DiCE-style move toward the target, but run on the real simulator).
5. **Confirm: 3 seeds at the chosen setting,** and a full-size growth if the design used smaller tissue.

Total: about 40–60 growths. With 27 at once (9 NES × 3, nesfarm), that is 2–3 rounds: about 3 h of wall time at 116 cells, or about 1 day if a third of the design is at 348 cells (7.7 h each). That compares with 700–2,200 per pathway, i.e. 2,800–8,800 for four.

**What this does not support:**
- Claims about parameters never varied on the fixed build, until step 1 has screened them.
- Extrapolation beyond 348 cells or outside dm 0.1–0.9.
- Precise means for the noisy pathways (Pyr→Int, Int→Int, CV 22–34%): add seeds at the final setting.
- Very narrow target regions (< 1% of the box): the simulated hit rates assume 2–5% feasible volume.
- The 3–4-input numbers are extrapolated from 2-input learning curves.
- Small-to-big extrapolation of p at high dm.
