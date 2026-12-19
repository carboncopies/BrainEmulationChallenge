# O-2 rerun at the measured G_needed (13.72 and 14.7 nS): POST HOC, exploratory (E)

**Label: post hoc, E (PROTOCOL v2).** Run 2026-12-18 at John's request (J1, approved). The frozen `PREREG_O2.md` is unchanged, and its verdict and predictions stand as scored in `RESULTS_O2.md`. This rerun swaps in R2's measured G_needed (`../R2/R2_RESULTS.md`) and uses the same method, arms, trims, draws and verdict rule, with the frozen `o2lib.py` and `run_o2.job` unchanged (sha256 checked before the run).
- Settings: cue 0.75 at G = **13.72 nS**, the H′1 median G90, and at **14.7 nS**, the R2 upper bound on H′2/H′3, as a sensitivity check.
- The run: 300 jobs, 801 s, offline, with no NES.
- Comparison rows: G 16 and G 19 from the frozen run.
- Files: `run_o2_gneeded.py`/`.sh`/`.log`, `results_o2_gneeded.json`, `analyze_o2_gneeded.py` → `analysis_o2_gneeded.json` and `tables_o2_gneeded.md`.

Method, arms and verdict rule are John's proposals, not approved. The 13-cell minimum is Randal provisional.

## Verdict (3 lines)
1. **No arm reaches P ≥ 2 at 13.72 or at 14.7 nS.** The maximum capacity on any network, in any arm, trim or draw, is still **1**; P ≥ 3 stays at **no**.
2. A lower G widens P = 1. **15 of 20** arms hold it at 13.72 nS and **12 of 20** at 14.7, against 11 at 16 nS and 6 at 19. The grown graph, inside A-08, holds P = 1 at 13.72 (0/1/1), but not at 14.7.
3. **H-cap still fails:** no trimmed arm reaches capacity 2 on any network. Trimming helps only where an untrimmed arm over-recruits: at 13.72 nS, E_max 240 restores P = 1 for COMP-06 ×2, which is safety, not capacity.

## Capacity per arm (median over trim draws, per network H1/H2/H3; "P=1" means capacity ≥ 1 on at least 2 of 3 networks)

| arm | E_max | G 13.72 (R2, M) | G 14.7 (R2 bound) | G 16 (frozen run) | G 19 (frozen main) | best single engram, 13.72 / 19 |
|---|---|---|---|---|---|---|
| grown (A-08 ok) | none | P=1 (0/1/1) | none (0/1/0) | none (0/0/0) | none (0/0/0) | 9/17/17 / 7/8/5 |
| grown (A-08 ok) | 240 | P=1 (0/1/1) | none (0/1/0) | none (0/0/0) | none (0/0/0) | 9/17/17 / 6/9/6 |
| grown (A-08 ok) | 150 | none (0/1/0) | none (0/1/0) | none (0/0/0) | none (0/0/0) | 7/15/11 / 4/7/4 |
| grown (A-08 ok) | 100 | none (0/0/0) | none (0/0/0) | none (0/0/0) | none (0/0/0) | 5/9/5 / 2/3/3 |
| COMP-06 ×1.5 | none | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (0/1/1) | 26/27/26 / 10/20/17 |
| COMP-06 ×1.5 | 240 | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (0/1/1) | 26/27/26 / 10/20/13 |
| COMP-06 ×1.5 | 150 | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (0/1/1) | none (0/1/0) | 26/27/25 / 5/15/6 |
| COMP-06 ×1.5 | 100 | none (0/1/0) | none (0/1/0) | none (0/1/0) | none (0/0/0) | 5/21/8 / 4/5/4 |
| COMP-06 ×2 | none | none (0/0/1) | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | 34/36/53 / 26/27/26 |
| COMP-06 ×2 | 240 | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | 33/36/53 / 26/27/25 |
| COMP-06 ×2 | 150 | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | none (0/1/0) | 33/36/53 / 6/21/7 |
| COMP-06 ×2 | 100 | P=1 (1/1/1) | none (0/1/0) | none (0/1/0) | none (0/0/0) | 26/25/52 / 4/7/5 |
| fair (b) D_PP 0.03 | none | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | none (0/1/0) | 34/36/40 / 9/23/6 |
| fair (b) D_PP 0.03 | 240 | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | none (0/1/0) | 34/36/40 / 7/19/6 |
| fair (b) D_PP 0.03 | 150 | P=1 (1/1/1) | P=1 (1/1/1) | none (0/1/0) | none (0/0/0) | 34/37/33 / 3/6/4 |
| fair (b) D_PP 0.03 | 100 | none (0/1/0) | none (0/0/0) | none (0/0/0) | none (0/0/0) | 7/24/7 / 2/2/3 |
| fair (b) D_PP 0.05 | none | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | 53/53/55 / 35/40/36 |
| fair (b) D_PP 0.05 | 240 | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | 52/53/55 / 35/40/35 |
| fair (b) D_PP 0.05 | 150 | P=1 (1/1/1) | P=1 (1/1/1) | P=1 (1/1/1) | none (0/0/0) | 52/53/52 / 4/6/4 |
| fair (b) D_PP 0.05 | 100 | P=1 (1/1/0) | none (0/1/0) | none (0/0/0) | none (0/0/0) | 47/48/6 / 2/2/2 |

## Notes
- **Engrams are larger at a lower G.**
  - Best single engram, untrimmed, 13.72 vs 19 nS: grown 9/17/17 vs 7/8/5 (H1's 9 cells is below K_min 13); fair (b) D_PP 0.05 53/53/55 vs 35/40/36.
  - A second memory is still recruited into the first. Of 1,947 rejections at 13.72 nS, 1,929 fail the four checks and 18 fail pairwise distinctness. Same pattern as `posthoc_second.py`: one attractor per network.
- **COMP-06 ×2 untrimmed loses P = 1 at 13.72 nS** (0/0/1). No candidate passes on H1 or H2.
  - Sampled check: 145 of 148 sampled candidates fail the unrelated-cue check. Cues from outside recall the memory, with a median of 31 % (H1) and 16 % (H2), against a limit of 10 %.
  - E_max 240 trims the hubs and restores 1/1/1.
  - This gives the only 2 order violations (G 13.72 < G 14.7, ×2 untrimmed, H1 and H2). Frozen prediction 7 (lower G never lowers capacity) does not cover these G values, so it is not rescored.
- **The arms that hold P = 1 have changed:**
  - The fair (b) D_PP 0.03 arm (p ≈ 0.17–0.20) now holds P = 1 at both values, untrimmed and at E_max 240/150. At 19 nS it held none.
  - The A-08 ≤ 2.0 corrected arms that hold P = 1 at 13.72 are now grown (no Randal change, but marginal: 0/1/1, and none at 14.7), fair (b) D_PP 0.03 and fair (b) D_PP 0.05. The fair (b) arms need Randal's OK for the higher p and a regrowth.
  - COMP-06 still exceeds the corrected A-08.
- **Caveats:**
  - Still a threshold model with no inhibition timing. R2 found that GABA at weight 1 arrives after the target spike (G_needed GABA on = off). So the offline model is no more wrong for leaving out timing, but R2 also found that GABA cuts uncued recruitment from 57 % to 43 %, which this model cannot represent.
  - G_needed was measured on H′1 (D_IP 0.40, new stack, NMDA into targets zeroed). O-2 uses H's Pyr→Pyr graphs, which on seed 3 differ from H′3 (R1-3: p −13 %).
  - One G for all cells.
