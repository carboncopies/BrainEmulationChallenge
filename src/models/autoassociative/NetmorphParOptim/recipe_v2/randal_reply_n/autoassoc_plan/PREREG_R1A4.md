# PREREG_R1A4: R1 regrown on stack a4 with `netmorph_compat=2026.11`, a determinism test on a4, and the R2 rerun on the a4 networks

w3:p8, 2026-12-30. Task r1-a4-compat (John's choice of stack a4: NES eef6f1819, Randal's Dec 28–29 work). PROTOCOL v2.0.1 (`atlas_circuits/PROTOCOL.md`). M = measured or read from code and files; E = estimated. Frozen (sha256 in `R1A4/FROZEN_R1A4.sha256`) and committed before any R1A4 run. R2A4's scripts are frozen separately before R2A4 runs (§6). Every change after the freeze goes into `DEVIATIONS.md`.

## 1. Questions
1. **Q1:** with `netmorph_compat=2026.11;`, does a4 regrow R1's networks (config and seeds as R1/R1R) with the same contacts and pairs as a3 (R1R arm B, `R1RB-*`)?
2. **Q2:** what changes on a4 in compat mode?
   - Expected: cylinder radii halved (the NES conversion fix, which can't be turned off) and faster growth.
   - To measure: which realism-tester results move, and by how much.
3. **Q3:** is Netmorph growth on a4 deterministic for these 146-cell recipes?
   - On a2 and a3 it was not (R1R-1, R1R-2).
   - p4's 35-cell a4 smoke test repeated exactly.
   - If it is not deterministic, are concurrent growths in one NES the cause?
4. **Q4:** on the a4 networks, the R2 protocol gives what G_needed (against 13.72 nS on R1's Hp1), and does the GABA stop still hold?

## 2. Fixed inputs (M)
- **Stack a4:**

  | component | version | location |
  |---|---|---|
  | NES | eef6f1819 (1.12.0; Netmorph submodule 2bba628) | `wt/nes-master-a4` |
  | API | 7f0133a44 | `wt/api-master-a4` |
  | PythonClient | 1989c65 (1.6.0) | `a4_stack/src/pyclient-1989c65` |
  | realism tester | BEC 0a70345c | `wt/bec-main-a4`; scoring code identical to dd5b9179 (R1R); only `stored_item.py`, server install files, tests and README changed (M, git diff) |

  - Python: the `a4_stack/venv`. The job checks these shas at start and stops on a mismatch.
  - p4's task stack-a4-default may change the a4 env defaults. R1A4 pins the values above explicitly and does not follow later defaults.
- **Config:** R1's model text (`R1/models/Hp{1,2,3}.netmorph`: H′ = H + `D_synmax.interneuron.pyramidal=0.40`, seeds 63121–63123, `fibrediameter=true; neurite_diameter_model=rall;`).
  - The runner asserts that the text is identical to R1's, then inserts one comment line and `netmorph_compat=2026.11;` before `fibrediameter=true;`.
  - Netmorph reads the parameter regardless of its position in the file (M, synapse_formation_model.cc, neurite_diameter_model.cc, fibre_avoidance.cc).
  - Compat sets centre-line synapse distance and no fibre avoidance. The recipe's own `neurite_diameter_model=rall` still applies, because a single-rule switch takes precedence.
- **Steps:** as R1/R1R (`R1A4/r1a4.py`, derived from `R1R/r1r.py`):
  - Netmorph growths;
  - completion checks;
  - ModelSave of the grown model;
  - live GABA route check;
  - the stored w1 model, made by an offline patch of a copy (W = 1 where NT = GABA), reloaded and read back.
- **Login and storage:** John's saved login. Every output under `/var/lib/BrainGenix/NES/johnjose/`.
- **Model names:** `R1A4<round>-Hp<n>-grown-<stamp>` and `R1A4<round>-Hp<n>_w1-<stamp>`.
- **Stored-item metadata** (`a4_stack/bgx_meta.py`, p4's scheme):
  - batch `autoassoc-R1A4`;
  - sample = Netmorph seed;
  - tags `[john, autoassoc, stack-a4, compat]`;
  - parameters `{network, stamp, round, mode, stage, ...}`.
  - It is sent with Netmorph_Start and with the grown ModelSave, and read back with `Storage_GetMetadata`.
  - The w1 copy is not registered by NES. The runner tries `Storage_SetMetadata` on it and records the result.
- **Instance:** own NES + API (`R1A4/inst_r1a4.sh`, a copy of `R2/inst_r2.sh` with only `d=`, `P=` and `CPUS=` changed), on the ports and cores p4 assigns (`R1A4/ports.env`, written after the freeze; not a scientific parameter).
  - Avoid ports 8750+, cores 32–39 and p6's.
  - Leave rkoene's processes and other workers' instances alone.
- **Reference a3:** R1R arm B, `R1R/B/runs/r1r_B_20261220-101830.json`, models `R1RB-Hp{1,2,3}{-grown,_w1}-20261220-101830`, scores `R1R/B/score_B.json`.

## 3. Rounds (job `R1A4/run_r1a4.sh`)
1. **r1:** 3 growths at once on a fresh NES, as R1/R1R. This round gives the new baseline networks.
2. **r2:** the same again on a fresh NES process. This is the determinism repeat.
3. **Scoring:** r1 and r2 with `R1R/r1r_score.py` (frozen in R1R). It runs the tester 3 times per seed:
   - on the Netmorph folder;
   - on w1 with `--cell-types`;
   - on w1 with default types.

   All runs use profile ca3_verified and `--step1 STEP1_ASSUMPTIONS_v4.json`.
4. **`r1a4_compare.py det r1 r2`:** per seed, the result is "identical" only if all of the following hold:
   - all 8 Netmorph output files are equal with the labels masked (`\b1\d{14}\b`);
   - the grown-model pair tables are equal;
   - the receptor column digests are equal;
   - the cylinder positions and radii are equal.
5. **Only if r1 ≠ r2 on any seed:** s1 and s2, with one growth at a time, each round on a fresh NES. Then `det s1 s2` and `det r1 s1`.
6. **`r1a4_compare.py final`:** a3 against a4 r1 and r2.
   - Structure: Netmorph files, pair tables, counts, and radii (per cylinder when the cylinder positions are equal).
   - Volume-fraction grid sums.
   - Every tester step-1 value and verdict, every tester metric, and every profile comparison status.
   - Delays, cell types and metadata.

## 4. Predictions, R1A4 (before any a4 growth of these recipes)
What the radius can and cannot touch (M, tester code 0a70345c): segment radius is used only in the volume-fraction grids (`grids.py`: volume = π·((R0 + R1)/2)²·length per voxel). These grids are not reported as metrics, profile rows or step-1 gates. Lengths, reach, ball index, pile-up, counts, connection probabilities, synapses per pair and g_in don't read radius. The Netmorph folder is not affected by the NES conversion at all.

- **D-1 (E, 40 %):** a4 growth is deterministic: r1 = r2 on 3/3 seeds.
  - Against: a2 and a3 were nondeterministic for these recipes, on both stacks (R1R).
  - For: p4's smoke test repeated exactly, and Netmorph 2bba628 changed the growth code.
- **D-2 (E, 55 %, only if D-1 fails):** one growth at a time is deterministic (s1 = s2 on 3/3), which would make concurrency the cause.
- **C-1 (E, 25 %):** a4 r1's pair table is identical to a3's (R1RB), contacts and receptors per pair, on at least 1 seed.
  - **(E, 10 %)** on 3/3. This is John's hypothesis from p4's smoke test (380/380 pairs).
  - Compat removes the rule differences. It does not remove a3's own nondeterminism: no two H regrowths were ever pair-identical, even within one arbor family (R1R §9).
- **C-2 (E, 50 % per seed; expect 1–2 of 3):** a4 r1 is in the same arbor family as a3 (root nodes identical with the labels masked).
- **G-1 (E, 90 %):** on any seed where a4 and a3 have the same cylinder positions, every cylinder's radius ratio a4/a3 is 0.5 (min and max within 1e-6), for R0 and R1. **(E, 85 %)** On every seed, the median radius ratio is in 0.48–0.52 (a3 median about 0.81 µm, a4 about 0.40).
- **G-2 (E, 85 %):** compartments and cylinders are identical to a3 wherever the cylinder positions are equal. Otherwise they are within 3 %. Both stacks deduplicate neurites.
- **G-3 (E, 85 %):** where a4's network equals a3's, every tester value is identical to a3. This covers the step-1 gates, all 94 metrics and all 46 profile comparison statuses, for the Netmorph-folder, w1-typed and w1-default runs. The radius change moves no reported tester result.
- **G-4 (E, 80 %):** the volume-fraction grid sums (axon and dendrite, all and per type) are a4/a3 = 0.250 ± 0.001 on same-network seeds, and 0.22–0.28 otherwise.
- **G-5 (E, 85 %):** 0 verdict flips against a3 in any run. B-05 mean is in its band (84–140 nS) on 3/3, and A-01/03/05/06/08 PASS on 3/3.
- **G-6 (E, 90 %):** delays are 1.100 ms on every pathway. Cell types are read from the file (version 1) and agree with ours on 146/146.
- **G-7 (E, 75 %):** growth is faster. Each a4 growth in r1 takes ≤ 775 s wall, half of R1RB's 1469–1550 s (smoke: 3.7× faster).
- **M-1 (E, 85 %):** batch, sample and tags read back on the NetmorphOutput and the grown Model on 3/3 seeds, in r1 and r2. **(E, 50 %)** `Storage_SetMetadata` works on the unregistered w1 copy.
- **W-1 (E, 85 %):** the w1 copy loads by name on a4, and its readback is ok on 3/3 (GABA W = 1, AMPA and NMDA unchanged).

## 5. Decision and stop rules, R1A4
- **If r1 fails** (any seed: growth not done, w1 readback failed, or a verdict flips to FAIL): stop. R2A4 does not start, and I report to the hub.
- **If determinism fails** (D-1 miss): this does not block R2A4.
  - R2A4 uses r1's saved files, which are the baseline. r2, s1 and s2 are not baselines.
  - The sequential rounds run inside the same job.
- **If metadata fails:** reported, not blocking.
- **If the a4 instance or binaries don't match §2:** stop before growing.
- **Budget:**
  - r1 + r2 + scoring about 3 core-h (E), with NES on 8 cores;
  - s1 + s2 about 3 more core-h, only if D-1 fails;
  - R2A4 about 6 core-h (R2: 5.6).
  - If the total passes 15 core-h, I stop and report.

## 6. R2A4: R2 rerun on a4's r1 networks
- **Protocol:** identical to PREREG_R2 (frozen 21c9cda9), with the open choices fixed in DEVIATIONS R2-1 and the analysis fix R2-1b (spike-dict keys cast to int).
  - **Part A, Hp1:** 15 levels from 5 to 40 nS × 4 reps × 8 targets plus 24 blanks, GABA on and off.
  - **Part A, Hp2 and Hp3:** 15, 20 and 25 nS, GABA on.
  - **Part B, Hp1:** engram_j cluster with K = 30, 20 cues of 23 cells, GABA on and off.
  - **Spacing:** DYN-04 spacing from the pilots, with a stop if it exceeds 30 s.
  - **Settings:** abstracted functional, precise spike times, STDP off, Dt 0.1 ms, seed 0.
- **Targets, pools and the cluster are re-derived** by R2's own planner from the a4 networks, so the target cells and the cluster differ from R2's.
- **Scripts:** R2's `r2_plan.py`, `r2_sim.py`, `r2lib.py`, `r2_analyze.py`, `run_r2.sh` and `inst_r2.sh`, as they stand after p4's stack-a4-default commit, copied to `R2A4/`. Only these change:
  - the run file read by `nets()` (R1 run → a4 r1 run json);
  - the output folder;
  - the instance folder, ports and cores;
  - the frozen-hash file;
  - the a4 stack paths, pinned as in §2.

  The diff against R2 and the sha256 of the copies are committed before R2A4 runs.
- **Networks:** `R1A4r1-Hp{1,2,3}_w1-<stamp>` (Hp1 = H″1, and so on).
  - R2 used R1's Hp1 (old R1 run, a2). a3's Hp1 was already a different network (R1R §9), and a4's may be different again.
  - Differences from R2 therefore mix the network, the stack (a2 → a4: dedup, radius, STDP default unused since STDP is off) and the target draw.

**Predictions, R2A4 (E):**
- **R2-1 (75 %):** G_needed (Hp1, median G90, GABA on) is in 12.5–15.0 nS, the same step interval as R2. **(55 %)** It is within ±0.5 nS of 13.72. The reason for expecting this: G_needed is set by the targets' LIFC threshold and the cue's summed AMPA conductance; neither depends on radius.
- **R2-2 (75 %):** GABA on = off for G_needed (difference < 0.05 nS), because the GABA arrives after the target's first spike, as in R2.
- **R2-3 (70 %):** the G90 of Hp2 and Hp3 is ≤ 15 nS (≥ 90 % of trials fire at 15 nS on 7/8 or more targets).
- **R2-4 (90 %):** blank trials: no target fires, GABA on or off.
- **R2-5:**
  - **(65 %)** with GABA on, the median event end in part B is ≤ 11 ms;
  - **(70 %)** with GABA off, there is no reverberation (median event end ≤ 30 ms);
  - **(80 %)** the event ends earlier with GABA on than off.
- **R2-6 (75 %):** fewer uncued members fire with GABA on than off.
- **R2-7 (90 %):** the fatigue counter stays ≤ 150 in every simulation.

**R2A4 stop rules:** as R2, plus:
- R2A4 starts only after R1A4 r1 passes §5.
- It starts only after p4's stack-a4-default report has been read and the R2 scripts copied from it.

## 7. Report
- R1A4_RESULTS.md, which includes:
  - model names;
  - a table of a3 (R1RB) against a4 r1 and r2: B-05 mean and p10, A gates, delays, cylinders, radii, volume fraction;
  - the determinism result;
  - the R2A4 numbers;
  - the prediction score;
  - the cost (COST_LOG.csv) and DEVIATIONS.
- Local commits on autoassoc-prep-2026-12-15, no push.
