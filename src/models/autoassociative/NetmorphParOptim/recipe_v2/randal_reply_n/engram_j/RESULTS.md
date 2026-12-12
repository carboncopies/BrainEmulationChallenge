# Task J: memory feasibility with iterative recruitment and an outcome-defined engram: results (2026-12-11)

Preregistration: `PREREG.md` (written before any computation). Basis: Randal's Dec 11 email (Gmail msg 1a266735d279871d), which names the four checks: size, consistency, distinctness, containment (same as REC-02 in STEP1_ASSUMPTIONS_v2). Networks H1-H3 (`combo_h`, seeds 63121-63123). Offline computation only: no NES, no growth, no source change, nothing pushed or emailed. **M** = measured by computation on the grown synapse lists; **E** = estimated. Loader cross-check: p 0.117 / 0.136 / 0.141 and 1.71 / 1.81 / 1.61 synapses per pair, the same as design_i and combo_h. Realism tester from BEC origin/main a64e910e (`rt_main/`).

## Bottom line
1. **Even under the relaxed rules, the grown H networks do not reach a 13-cell engram (M).** That uses Randal's relaxed basis (retrieved members add their input in further rounds; engram = cells retrieved in >= 80 % of cue draws) and preregistered step-by-step recruitment. The largest outcome engram is **7 / 8 / 5 cells** (H1 / H2 / H3) at a 75 % cue and 2 / 5 / 2 at a 50 % cue. The preregistered minimum is 13 (K/N 0.10). None also passes consistency (Jaccard 0.75-0.79 against 0.80). Distinctness and containment pass everywhere. Capacity is **0 memories on every seed**.
2. **Recruitment hardly grows a memory on these graphs (M).** From seeds of 6-12 cells, a cue recruits on average 0-1.4 outside cells; on H1 and H3 at a 50 % cue, none. Extra rounds add little: on the Dec 8 best sets they raise uncued coverage by only 0.02-0.08 (P3), because few members get enough input from the cue to start a cascade.
3. **Post hoc (not preregistered): searched fixed sets do better.** A set of 25-40 cells chosen by search (COMP-01), with the same outcome rule and checks, passes all four checks at a 75 % cue on **H2 (engram 16-21) and H3 (14-21)**. H1 reaches 17 cells at K = 40 but has Jaccard 0.79. At a 50 % cue, consistency fails on every seed (Jaccard 0.55-0.71). So one memory of about 14-21 cells is within reach on 2 of 3 seeds, but only with a 19-30-cell cue (75 % of a 25-40-cell set). E that this holds in simulation.
4. **Several memories do not fit, even with stronger pairs (M).** Under (a), with pair conductance x 2 (COMP-06), every seed holds exactly **1** memory (engram 24-26 cells at a 75 % cue). A second memory, even started from cells outside the first, is recruited back into the same dense core: 14-24 shared cells, engram Jaccard 0.54-0.89 against 0.39-0.61 for the encoded sets, so distinctness fails. With x 3, unrelated cues retrieve 67-90 % of the engram at a 75 % cue (runaway; distinctness fails).
5. **(a) versus (b): what this supports (updated 2026-12-11 with the fair (b) arm, M offline, not grown).** By the preregistered rule the answer is **"still short" for both**: neither reaches 3 memories per seed, and **neither gives 2**. **Both give one memory per network:**
   - **(a) x 2 pair conductance (COMP-06):** 1 memory on all 3 seeds at a 75 % cue, engram **24-26 cells**; at a 50 % cue on H2 and H3.
   - **Fair (b), p raised to 0.22 / 0.24 / 0.25 (D_PP 0.05) with the grown synapses-per-pair distribution (mean 1.6-1.8, inside A-08):** 1 passing memory on all 3 seeds at a 75 % cue, engram **35-40 cells** (27-31 % of N). On H1 and H3 it comes from only 9 and 4 of 160 seeds, and only from random seeds. On H2 70 of 160 seeds pass, and H2 also passes at a 50 % cue. At p 0.31-0.33 (D_PP 0.1) recruitment runs to the 64-cell cap and the engram is 51-64 cells, half the network. At p 0.17-0.20 (D_PP 0.03) only H2 passes.
   - **Several memories:** in every arm a second memory is recruited into the first one's core: 14-24 shared cells under (a), and 33-53 under (b) (`posthoc_b2_second.py`: 0 of 40 random second seeds pass on any seed). On H3 at D_PP 0.05 the second engram collapses to 1 cell instead. So for several memories the limit is the encoding rule (recruitment always grows into the same dense core), not only p or pair strength (E). This links to Randal's pending theta/ACh answer.
   - **Smaller departure:** (b) keeps A-08 and changes p by about +85 % (0.13 to 0.24), but it needs new growth settings, and the engrams are larger than the 13-cell minimum by about 3x. (a) doubles the pair conductance, breaks A-08 in conductance terms, and gives smaller engrams. CAP-03: both put 133-299 nS on members, against the provisional 49.5.
6. **Per-cell load (CAP-03, report):** members of passing engrams receive 121-299 nS (a x 1.5-2) and 89-196 nS (post hoc, grown) at the final weights, against the provisional 49.5 nS. Any feasible design breaks the provisional CAP-03 value by 2-6x.

## Four checks per seed (main settings: recruitment R-cue, cumulative rounds, G_needed 19 nS, floor 0.1, K_min 13)
The best memory per seed (largest engram, then highest Jaccard), from 160 seeds (80 random, 80 cluster) per network and cue.

| cue | seed | encoded E | engram size (>= 13) | consistency: Jaccard (>= 0.80) | distinctness: unrelated cues retrieve (<= 10 %, 0 complete) | containment: active outside E (<= 10 %) | P(all engram cells) | all four |
|---|---|---|---|---|---|---|---|---|
| 75 % | H1 | 19 | 7 FAIL | 0.75 FAIL | 0 %, 0 PASS | 0.0 % PASS | 0.99 | no |
| 75 % | H2 | 20 | 8 FAIL | 0.76 FAIL | 0 %, 0 PASS | 0.0 % PASS | 1.00 | no |
| 75 % | H3 | 12 | 5 FAIL | 0.79 FAIL | 0 %, 0 PASS | 0.0 % PASS | 0.97 | no |
| 50 % | H1 | 6 | 2 FAIL | 0.59 FAIL | 0 %, 0 PASS | 0.0 % PASS | 0.95 | no |
| 50 % | H2 | 12 | 5 FAIL | 0.67 FAIL | 0 %, 0 PASS | 0.0 % PASS | 0.94 | no |
| 50 % | H3 | 12 | 2 FAIL | 0.51 FAIL | 0 %, 0 PASS | 0.0 % PASS | 0.89 | no |
| 25 % | all | | 0-1 FAIL | 0.26-0.45 FAIL | PASS | PASS | | no |

Pass counts at lower minimum sizes (grown, 75 % cue, all four checks): K_min 5 gives 2 / 42 / 0 memories of 160 (H1 / H2 / H3); K_min 8 and above gives 0. At 16 nS the best engram is 9 / 11 / 6; at 20 nS it is 7 / 8 / 5. With floor 0 the best engram is 5 / 7 / 5. Recruitment rule "R-full" (whole set active during encoding) gives 5 / 7 / 5. Tables: `summary.txt`, `diag.txt`.

### Post hoc: searched fixed sets, same checks (75 % cue, G 19; `posthoc_search.json`)
| seed | K searched | engram | Jaccard | unrelated | outside E | P(all) | all four |
|---|---|---|---|---|---|---|---|
| H1 | 40 | 17 | 0.79 | 0 % | 0 % | 0.82 | no (consistency) |
| H2 | 25 / 30 / 40 | 16 / 18 / 21 | 0.86 / 0.84 / 0.83 | 0 % | 0 % | 0.93 / 0.95 / 0.91 | **yes** |
| H3 | 25 / 40 | 14 / 21 | 0.84 / 0.82 | 0 % | 0 % | 0.87 / 0.90 | **yes** |
At a 50 % cue no searched set passes; the engram reaches 13-15 at K 30-40 on H2 and H3, but the Jaccard is 0.64-0.68.

## Sensitivity arms (labelled; not grown; E for what a regrown network would do)
| arm | what it stands for | capacity H1 / H2 / H3 (75 % cue) | 50 % cue | engram of the accepted memory | unrelated-cue retrieval |
|---|---|---|---|---|---|
| grown | as grown | 0 / 0 / 0 | 0 / 0 / 0 | n/a | 0 |
| (a) x 1.5 | COMP-06 stronger pairs | 0 / 1 / 1 | 0 / 0 / 0 | 18 (H2), 14 (H3) | 0 |
| (a) x 2 | COMP-06 | **1 / 1 / 1** | 0 / 1 / 1 | 25 / 26 / 24 (75 %) | <= 8 % |
| (a) x 3 | COMP-06 | 0 / 0 / 0 (runaway) | 1 / 1 / 1 | 29 / 25 / 46 (50 %) | 67-90 % at 75 % |
| (b) D_PP 0.03-0.1, capped at 2 synapses per pair | p 0.17-0.33, spp 1.4-1.65 | 0 / 0 / 0 | 0 / 0 / 0 | n/a | n/a: **invalid arm** (see deviation 1) |
| **fair (b) D_PP 0.03** | p 0.17 / 0.19 / 0.20, spp 1.64-1.80 (grown distribution) | single-run passes 0 / 4 / 0 of 160; capacity stage 0 / 0 / 0 | 0 / 0 / 0 | 23 (H2) | 0 |
| **fair (b) D_PP 0.05** | p 0.22 / 0.24 / 0.25, spp 1.63-1.81 | **1 / 1 / 1** (single run: 9 / 70 / 4 of 160 seeds pass; the cluster-seed capacity stage finds only H2) | 0 / 1 / 0 | 35 / 40 / 36 (best) | 0 |
| **fair (b) D_PP 0.1** | p 0.31 / 0.32 / 0.33, spp 1.64-1.81 | 1 / 1 / 1 | 0 / 1 / 0 | 59 / 58 / 64 (recruitment at the 64 cap) | 0 |
Fair (b): a second memory from 40 random seeds next to the best first memory passes on 0 of 40 on every seed at D_PP 0.05 and 0.1 (median 33-53 cells shared; `posthoc_b2_second.json`).

## Prediction scorecard (from PREREG.md; none rewritten)
| id | prediction | result | verdict |
|---|---|---|---|
| P1 | grown, 75 %: a passing memory on >= 2 seeds | 0 seeds (post hoc searched sets: 2) | MISS |
| P2 | grown, 50 %: none passes | none | HIT |
| P3 | rounds raise coverage of the Dec 8 best K = 10 sets by >= 0.15 | +0.02 / +0.02 / +0.08 | MISS |
| P4 | random seeds pass in < 10 % | 0 % | HIT |
| P5 | grown capacity <= 2 on every seed | 0 | HIT |
| P6 | containment passes whenever size passes | outside-E share 0 % in every run | HIT |
| P7 | (a) x 2: capacity >= 3 at 75 % on every seed | 1 / 1 / 1 | MISS |
| P8 | (b) D_PP 0.05 capped: capacity >= 3 | 0 (invalid arm) | HIT by letter, not informative |
| P9 | W2 shrinks the best engram by >= 30 % | no change (5 / 7 / 5 vs 5 / 7 / 5, cluster seeds) | MISS |
| P10 | P(complete) of passing engrams < 0.9 | 0.82-0.99, most >= 0.9 | MISS |
Hits 5 (one uninformative), misses 5.

Addendum predictions (fair (b), written before the run): Q1 b2_D0.05 has >= 1 passing memory at 75 % on every seed: HIT (9 / 70 / 4 of 160). Q2 b2_D0.1 capacity >= 3 on any seed: MISS (1 / 1 / 1). Q3 b2 capacity <= 1 on every seed at 75 %: HIT.

## Deviations and limits
1. **(b) arm design flaw (found after the run), now replaced.** "Cap each pair at 2 synapses" lowered the grown network's own spp from 1.6-1.8 to 1.35-1.39, and removed its pairs of 3 or more synapses (14-19 % of pairs, 34-45 % of the member-input conductance). The grown network capped this way gives no engram, so those zeros are kept in the table only as the invalid arm. **Fair (b)** (`run_b2.py`, preregistered in the PREREG addendum, John approved): grown pairs unchanged; new pairs at D_PP get synapse counts drawn from the grown distribution. The first launch ran 8 workers with numpy using all cores in each (server load about 340 on 64 cores). It was killed after the single-memory stage had written its results, and relaunched with BLAS threads 1 and 16 workers; the capacity stage then reused the finished single-memory file (`run_b2_launch1_killed.log`). Both stages are seeded, so the results do not depend on the relaunch.
1b. **The capacity stage tries cluster seeds only.** On the fair (b) graphs, the passing first memories on H1 and H3 at D_PP 0.05 come only from random seeds, so the capacity stage reported 0 there. Capacity is reported here as 1 from the single-memory run. A post-hoc check of a second memory from random seeds (`posthoc_b2_second.py`) found 0 of 40 on every seed.
2. **Capacity seeding.** I implemented "seeded from cells in no earlier E" as disjoint from the earlier *seeds* only. A check that excludes every earlier member from seed growth (`diag2.py`, 16 candidates on H2/H3 at x 2) gives the same result: recruitment pulls the new memory back into the first one's core, and distinctness fails. Capacity 1 stands.
3. **P3 comparison** was preregistered but missing from `run_all.py`. It was run afterwards in `diag.py` with the same functions.
4. **Post-hoc searched-set analysis** (`posthoc_search.py`) is not preregistered and is labelled wherever reported. It uses the fixed offline choice that the brief asked to replace, scored by the new outcome rule.
5. P9 compares cluster seeds only, because W2 ran only on cluster seeds. The best cumulative engrams on H1/H2 (7, 8) came from random 12-cell seeds that grew to 19-20 cells.
6. **Model limits (E):** offline rounds ignore timing and inhibition dynamics beyond the measured 19 nS threshold (volley within 1.5 ms). The cumulative rule sums inputs over rounds (optimistic; W2 gave the same answer here). Potentiated pairs sit at the ceiling and all others at floor 0.1. 0.98 nS per synapse is from earlier work. Recruited cells are added only if retrieved in >= 80 % of encoding cues.
7. **Stage 2 (NES) not run.** No memory passes under the preregistered method on the grown networks, and H1-H3 have no NES model. A small NES check of the post-hoc H2/H3 sets (K 25, 75 % cue, <= 20 spaced cue trials so that FatigueThreshold does not bind) is the natural next step.
8. Resources: 8 worker processes, nice 10; load 2.5-5 at start. Run time: single memories 13 min, capacity 35 min.

## Files
`PREREG.md`, `elib.py` (model), `run_all.py`, `run_all.log`, `results_single.json`, `results_capacity.json`, `summ.py` -> `summary.txt`, `diag.py` -> `diag.txt`, `diag2.py`, `posthoc_search.py` -> `posthoc_search.json`, `G_H*.npy` (pair conductance matrices), fair (b): `run_b2.py`, `run_b2.log`, `run_b2_launch1_killed.log`, `b2_graphs.json`, `results_b2_single.json`, `results_b2_capacity.json`, `posthoc_b2_second.py` -> `posthoc_b2_second.json`, `rt_main/` (tester export, commit a64e910e).
