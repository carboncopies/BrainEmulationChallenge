# PREREG O-2: offline multi-memory estimate (P = 1, 3, 5) with the H-cap arms

Written 2026-12-15 before any O-2 result exists. The one run made before freezing is the smoke/timing job in §6 (a known engram_j result). Plan: `../AUTOASSOC_PLAN_2026-12-15.md` §4.3 (John approved, option A, 2026-12-15). PROTOCOL v2.0.1, step 0 (two-stage preregistration). Offline only: no NES, no growth. Status: **John's proposal, not approved** (method, arms, verdict rules). Randal provisional: GEN-04 K/N ≥ 0.10 (13 cells).

## 1. Question
Which arm, if any, makes P ≥ 3 memories look feasible in the grown 128-pyramid H networks? The arms combine:
- the CAP-03b trims (H-cap: removing excess hub input could stop a second memory from being recruited into the first one's core);
- COMP-06 (stronger pairs);
- fair (b) (higher p).

## 2. Status of the inputs: this is a **preview**
- **G_needed.** Main value 19 nS (M: calib_g/plateau, 90th percentile over targets of G90, V2T140, GABA at build strength, about 14 nS per pyramid). COMP-09 raises GABA to about 97 nS per pyramid (E). G_needed with COMP-09 is R2's job and is not measured yet. So every O-2 verdict is a preview, with sensitivity:
  - G 16 nS (M: the median G90);
  - G 23 nS (E: +20 %, inside the plan's predicted 16–25 nS).
- **Pyr→Pyr graphs.** The grown H1–H3 graphs (engram_j `G_H*.npy`, 0.98 nS per synapse at weight 1, M). H′ (D_IP 0.40) changes only Int→Pyr synapses in the candidate pass, so its Pyr→Pyr graph is assumed equal to H (E; R1 checks this).
- **Inhibition** enters only through G_needed, the threshold for a volley within 1.5 ms, as in engram_j. There is no timing and no inhibitory dynamics offline (REC-04 note).

## 3. Arms (3 networks each: H1, H2, H3)
- **Base graphs** (`o2lib.base_graphs`, identical to engram_j):
  - `grown`;
  - `a_m1.5`, `a_m2`: COMP-06, pair conductance ×1.5 / ×2 (needs Randal);
  - `b2_D0.03`, `b2_D0.05`: fair (b), new pairs at D_PP with the grown synapses-per-pair distribution; p about 0.17–0.20 / 0.22–0.25 (COMP-03; needs regrowth and Randal).
- **CAP-03b trim** (`o2lib.trim`) on each base graph: E_max ∈ {none, 240, 150, 100} nS.
  - It is applied to the arm's own weight-1 matrix, so the ×2 arms are trimmed on their doubled loads.
  - Unit: whole pairs. Order: seeded random per cell. 3 draws (0, 1, 2) for each E_max.
- **Conditions:**
  - main: cue c = 0.75 at G 19;
  - cue c = 0.5 at G 19;
  - c = 0.75 at G 16;
  - c = 0.75 at G 23.
- **Total:** 4 conditions × 3 networks × 5 bases × (1 + 3 × 3) = **600 jobs**.

## 4. Method (fixed)
- **Model and checks:** engram_j `elib.py`, unchanged:
  - recruitment R-cue, cumulative rounds, floor weight 0.1, member threshold 80 % of draws (REC-02, REC-04, REC-05);
  - K_min 13;
  - four checks: Jaccard ≥ 0.80; unrelated cues ≤ 10 % and 0 complete; ≤ 10 % active outside E;
  - pairwise distinctness: J_eng ≤ J_E + 0.05 and cross ≤ 20 %.
- **Capacity** (`o2lib.capacity`), sequential encoding:
  - Candidate seeds: 20 random seeds per K0 plus cluster seeds from every cell, K0 ∈ {6, 8, 10, 12}. That is 592 per graph; engram_j used cluster seeds only (its deviation 1b).
  - Candidates are ranked by passing alone, then engram size, then Jaccard.
  - A new memory is accepted only if, after encoding it, **every** memory passes the four checks and every ordered pair passes distinctness.
  - Seeds may not overlap earlier accepted seeds.
  - Stop after 30 rejections or 6 memories.
  - Rejection reasons are logged.
- **Verdict per (arm, condition):**
  - capacity per network: for trimmed arms, the median over the 3 draws (min and max reported);
  - the arm **holds P** if capacity ≥ P on at least 2 of 3 networks.
- **Overall question, "does P ≥ 3 look feasible?":**
  - **yes (preview)** if some arm holds P = 3 at the main condition **and** at G 23;
  - **conditional** if some arm holds P = 3 at the main condition but not at G 23;
  - **no** otherwise.

  Arms outside A-08 / B-02 (COMP-06, fair (b)) are named as needing Randal.
- **Reported per arm:** capacity, number of single-memory passes, best single engram, rejection reasons, cells trimmed, share of excitatory g removed, union of E, the excitatory load on members (load_max), and the four-check values of the final memory set.

## 5. Predictions (confidence)
1. **Reproduction, main condition, untrimmed:**
   - `grown` capacity 0 on 3 of 3 (85 %);
   - `a_m2` capacity 1 on 3 of 3 (75 %);
   - `b2_D0.05` capacity ≥ 1 on 3 of 3 (70 %: random seeds are now candidates, which engram_j's capacity stage missed).
2. No arm holds P = 3 at the main condition (75 %).
3. No arm holds P = 5 in any condition (90 %).
4. E_max 240 leaves capacity unchanged in ≥ 80 % of (base, network) pairs at the main condition (65 %).
5. E_max 100 lowers the best single engram by ≥ 20 % for `a_m2` and `b2_D0.05` on ≥ 2 networks (60 %).
6. H-cap: some trimmed arm reaches capacity ≥ 2 on any network at the main condition (25 %).
7. Capacity at G 23 ≤ G 19, and at G 16 ≥ G 19, in every (arm, network) (85 %).
8. Capacity at c 0.5 ≤ c 0.75 in every (arm, network) (85 %).

## 6. Feasibility, smoke and timing check (done before freezing; PROTOCOL v2 G1)
- One job: H2, `a_m2`, untrimmed, c 0.75, G 19 (`smoke.json`).
- Result: capacity 1, best single engram 27, accepted engram 26 cells (engram_j: 26), Jaccard 0.92, unrelated 8 %, 37 s per job on 1 worker.
- So the criteria are jointly reachable for P = 1 by a known arm, and the method reproduces engram_j. Whether any arm reaches P = 3 is the open question, so no criterion is changed.

## 7. Run and limits
- Command: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NWORK=16 nice -n 10 python3 run_o2.py`, registered with the job runner.
- Expected run time about 25–35 min; load is checked before launch.
- Analysis: `analyze_o2.py`, written after the run but limited to the rules in §4; any extra view is labelled post hoc.
- Deviations go to `DEVIATIONS.md`.
- Limits:
  - offline threshold model;
  - no inhibition timing;
  - the trim is applied to the weight-1 graph, while recall uses the potentiated weights (so trimmed cells can only have less input);
  - one G_needed value is used for all cells.

## 8. Frozen files (sha256, first 12)
(filled in by the freeze command; see `PREREG_O2.sha` and the git commit that contains this file)
