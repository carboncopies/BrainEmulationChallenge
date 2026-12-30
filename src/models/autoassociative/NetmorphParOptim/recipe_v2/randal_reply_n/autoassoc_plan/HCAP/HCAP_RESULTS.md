# HCAP results: distinct-pattern O-2 capacity, and H-cap on the ND networks

**PREREG_HCAP.md, sha256 4b2d115c9f9b…**, frozen 2026-12-30T15:21:48Z (BEC commit e324e030).

**Run:** job jmyaclz8t36, 732 jobs in 2,237 s (37 min) on cores 56–63, rc 0. Before it ran, the hash check and unit tests passed. The first attempt was stopped for BLAS oversubscription (DEVIATIONS HCAP-1).

**Analysis:** `analyze_hcap.py` → `analysis_hcap.json`. Everything here is offline (E). Status: John approved option (a); the cap arms, rule D2 and the verdict rules are **John's proposal, not approved**.

**Rules:**
- **D (primary):** stored patterns must have pairwise Jaccard < 0.5; otherwise frozen o2lib.
- **D2 (secondary):** D without o2lib's seed-disjointness rule.
- **Holds P:** median capacity over draws ≥ P on at least 2 of 3 seeds.

## Headline
1. **Regression PASS: both O-2 and ND give a capacity of at most 1 under the distinct rule, under D and under D2.**
   - **O-2 set (300 jobs):** identical to the frozen run job by job: 217 at 1, 83 at 0.
   - **ND set (180 jobs):** all 39 jobs that the frozen rule scored 2–5 now score 1; jobs scored 1 stay 1, and jobs scored 0 stay 0.
   - The fix removes only the duplicate-pattern artefact (ND-1).
2. **H-cap: no cap lets P ≥ 2 distinct patterns fit, at 13.72 or 14.7 nS, under D or D2.** Key question = **no (E)**.
   - Capacity 2–3 occurs in single jobs: under D in 9 of 252 jobs, and under D2 in 16. Most are on seed 63121.
   - **Only two caps reach a median of 2, each on 1 seed** (63121, at 13.72): in-degree 16 and in-load 40. Neither repeats on a second seed, and neither holds at 14.7.
3. **Prediction score:** Brier **0.125**, with 9 of 11 right.

## 1. Regression (rule D; D2 is identical)

| set | jobs | capacity 0 | capacity 1 | capacity ≥ 2 | frozen rule on the same jobs |
|---|---|---|---|---|---|
| O-2 (H1–H3, 5 bases, E_max, 13.72 and 14.7) | 300 | 83 | 217 | **0** | identical: 83 / 217 / 0 |
| ND (3 seeds, ×1/×1.5/×2, E_max, 13.72 and 14.7) | 180 | 14 | 166 | **0** | 14 / 127 / **39** (the artefact) |

## 2. H-cap arms on ND grown

Each cell shows the median capacity per seed (63121 / 63122 / 63123) under D, then D2; ✔ means the arm holds P=2. "E removed" and "spp" (synapses per pair) are medians.

| cap | E removed | spp | 13.72 D | 13.72 D2 | 14.7 D | 14.7 D2 | distinct single attractors at 13.72 |
|---|---|---|---|---|---|---|---|
| none | 0 | 2.63–2.95 | 1/0/1 | 1/0/1 | 1/0/1 | 1/0/1 | 1/0/1 |
| in-load 100 nS | 35–46 % | 2.30–2.45 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 5/7/5 |
| in-load 60 | 57–65 % | 2.21–2.34 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 4/4/4 |
| in-load 40 | 71–76 % | 2.16–2.24 | **2**/1/1 | **2**/1/1 | 1/0/1 | **2**/0/1 | 3/1/2 |
| in-load 30 | 79–82 % | 2.12–2.19 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0 |
| in-degree 32 | 37–54 % | 2.44–2.68 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 3/3/5 |
| in-degree 24 | 52–64 % | 2.43–2.68 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 3/3/5 |
| in-degree 16 | 68–76 % | 2.42–2.67 | **2**/1/1 | **2**/1/1 | 1/1/1 | 1/1/1 | 2/2/2 |
| in-degree 12 | 76–82 % | 2.39–2.63 | 1/0/1 | 1/0/1 | 0/0/1 | 0/0/1 | 2/0/1 |
| in-degree 8 | 84–88 % | 2.38–2.63 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0 |
| out-degree 24 | 51–62 % | 2.53–2.84 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 2/1/3 |
| out-degree 12 | 75–81 % | 2.50–2.82 | 1/0/1 | 1/0/1 | 1/0/0 | 1/0/0 | 3/0/1 |
| spp 2 (A-08 bound) | 39–45 % | 1.59–1.61 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 3/2/2 |
| spp 1 | 62–66 % | 1.00 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0 |
| spp 2 + in-degree 16 | 81–85 % | 1.56 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0 |
| spp 2 + in-load 60 | 58–66 % | 1.55–1.57 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/3 |

**Capacity ≥ 2 in any single job** (the draws show where it occurs):
- **Rule D: 9 of 252 jobs** (seed 63121 6, 63122 2, 63123 1; 13.72 6, 14.7 3).
  - in-load 40: 4 jobs. Seed 63121 at 13.72 gives draws 1/2/3.
  - in-degree 16: 3 jobs.
  - in-degree 24: 2 jobs (seed 63122, one draw at each G).
  - The maximum is 3.
- **Rule D2: 16 of 252 jobs.** D2's extra cases are in-load 40 (8 jobs in all), out-degree 12 (1) and spp 2 + in-load 60 (2).

**What this shows (E):**
- **Caps that fix the hub work up to a point.** Moderate caps (in-load 60–100, in-degree 24–32, out-degree 24, spp 2) split the one ND attractor into 2–7 distinct single attractors. But a second memory never survives next to the first. In those arms, every second-memory trial fails either the `checks` (96–259 per arm) or `pattern_distinct`, where the second pattern is pulled into the first (34–289 per arm). There are no `pair_distinct` failures.
- **Stronger caps** (in-load 40, in-degree 16) are where a second pattern sometimes fits. By then 70–76 % of excitatory input is removed and single engrams shrink (best single 16–64 cells).
- **The strongest caps** (in-load 30, in-degree ≤ 12, spp 1) lose even P=1. In-degree 12 and out-degree 12 lose it on seed 63122.
- **There is no window** where P=2 holds on 2 of 3 seeds at 13.72.

## 3. Predictions (PREREG_HCAP §7)

| # | prediction | p | outcome |
|---|---|---|---|
| 1 | regression D: all 480 ≤ 1 | 0.85 | ✔ |
| 2 | regression D2: all 480 ≤ 1 | 0.65 | ✔ |
| 3 | D: some cap holds P=2 at 13.72 | 0.40 | ✘ (correct direction) |
| 4 | key question yes (D, both G) | 0.30 | ✘ (correct direction) |
| 5 | D2: some cap holds P=2 at 13.72 | 0.50 | ✘ |
| 6 | some cap holds P=3 | 0.15 | ✘ (correct direction) |
| 7 | spp 2 holds P=2 | 0.15 | ✘ (correct direction) |
| 8 | in-degree 16 holds P=2 under D at 13.72 | 0.40 | ✘ (1 of 3 seeds; correct direction) |
| 9 | in-load 30 holds P=1 under D at 13.72 | 0.55 | ✘ (0/0/0) |
| 10 | `none` has D capacity 1 on ≥ 2 of 3 seeds at both G | 0.85 | ✔ |
| 11 | run wall ≤ 75 min | 0.55 | ✔ 37 min |

Brier 0.125; 9 of 11 right. The two misses are 5 (p 0.5, scored as "yes") and 9.

## 4. Limits
- Offline threshold model; no inhibition timing.
- G_needed is from center-line networks.
- The caps are random-order graph edits, not growth rules.
- The recruitment cap of 64 and the 0.5 threshold are fixed.
- One ND arm, which fails A-08.
- The development runs of §6 (seed 63121) are in line with the main run; indeg 16 on seed 63121 at 13.72 gave 2 in draws 0 and 1.

## 5. Conclusion (E)
- With distinct patterns required, P ≥ 2 does not fit on the ND networks with or without H-cap. Across all O-2 and ND networks tested so far, the maximum distinct capacity that holds is 1.
- **Possible next steps (John's proposal, not approved):**
  - Test whether inhibition timing (R2-style, GABA before the target spike) or a lower recruitment cap lets a second pattern survive.
  - Move past the offline model to simulation on the in-load 40 / in-degree 16 graphs of seed 63121, which are the only near-misses.

## Files
`HCAP/results_hcap.json` (raw), `analysis_hcap.json`, `analyze_hcap.py`, `logs/run_hcap.log`, `logs/run_hcap_attempt1.log`.
