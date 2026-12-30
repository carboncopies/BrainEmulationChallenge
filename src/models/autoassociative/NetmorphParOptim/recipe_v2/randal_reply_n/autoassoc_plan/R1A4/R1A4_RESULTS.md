# R1A4 results: R1 regrown on stack a4 (netmorph_compat=2026.11), determinism, R2A4

Prereg: `../PREREG_R1A4.md` (frozen before any run, sha256 f69e01d1…, commit 10be5027). Deviations: R1A4-1 (both determinism tests always run), R1A4-2 (R2A4 setup, budget overrun). Labels: M = measured or read from code, E = estimate or judgement.

## 1. Setup (M)
- **Stack a4:** NES eef6f1819 (Netmorph 2bba628), API 7f0133a44, PythonClient 1989c65, tester BEC 0a70345c. The job checked all three worktree shas and the frozen hashes before growing.
- **Login and instance:** John's login. Own instance on ports 8740–8744 and cores 48–55. Every round ran on a fresh NES.
- **Recipe:** R1's text with one line, `netmorph_compat=2026.11;`, inserted before `fibrediameter=true;`.
- **Job:** jmy9r51qccq, 22:26:30–23:57:24 PST (1.515 h). Log `logs/run_r1a4.log` ends `rc_r1 0 rc_r2 0 rc_det_conc 6 rc_det_seq 0 rc_final 0`.

| round | mode | wall | growth s (Hp1 / Hp2 / Hp3) |
|---|---|---|---|
| r1 | 3 growths at once | 12.4 min | 710 / 685 / 700 |
| r2 | 3 growths at once | 12.5 min | 712 / 661 / 712 |
| scoring r1 + r2 | | 3.2 min | |
| s1 | one growth at a time | 31.6 min | 667 / 582 / 605 |
| s2 | one growth at a time | 30.0 min | 625 / 587 / 550 |
| det + final | | 1.2 min | |

**Baseline models (r1, stamp 20261229-222644)**, stored under johnjose with batch `autoassoc-R1A4`:
- `R1A4r1-Hp1-grown-20261229-222644` and `R1A4r1-Hp1_w1-20261229-222644`;
- the same pair of names for Hp2 and Hp3.

R2A4 uses these. The r2, s1 and s2 models (`R1A4r2-…-20261229-223909`, `R1A4s1-…`, `R1A4s2-…`) are repeats, not baselines.

## 2. Determinism (M)
**Concurrent (3 seeds grown at once in one NES, twice: r1 against r2): not deterministic, 0/3 identical.**

| seed | pairs r1 / r2 | keys in only one round | same key, different values | cylinders r1 / r2 |
|---|---|---|---|---|
| Hp1 | 4764 / 4896 | 5585 | 2905 | 911 504 / 899 985 |
| Hp2 | 4800 / 4706 | 5628 | 3090 | 896 001 / 883 986 |
| Hp3 | 4835 / 4500 | 5921 | 2778 | 896 207 / 904 638 |

- The neurons, oblique and tuft files are identical. The root, bifurcation, continuation, growth-cone and synapse files differ on all three seeds, from line 1–3 on.

**Sequential (each seed grown alone, twice: s1 against s2): deterministic, 3/3 identical.** Yes, the sequential networks are identical:
- all 8 Netmorph output files are identical line for line, with the pointer labels masked (Hp1: 875 657 continuation lines and 23 484 synapse lines);
- the pair tables are identical: 4769 / 4921 / 4832 pairs, 0 keys in only one round, 0 keys with different values;
- the receptor digests are identical;
- the cylinders have the same positions and the same radii (911 451 / 892 050 / 896 207 cylinders).

**r1 against s1:** differs on 3/3. Hp1 differs in 75 keys, and 261 keys have different values. Hp3 has identical root nodes.

**Reading:** a4 Netmorph inside NES repeats when only one growth runs at a time. It does not repeat when 3 growths run at once in the same NES. So the nondeterminism that R1R found on a2/a3 comes from concurrency, at least on a4. Randal's fix (1cedafd) is enough for single growths.

**Consequence for baselines (E):** grow future baselines one at a time. r1 was grown concurrently, so no later run can reproduce r1 exactly. The s1 networks can be reproduced.

**Post-hoc, a3 (R1RB) against a4 (exploratory; `posthoc_a3_vs_rounds.json`):** no a4 round reproduces a3's pair table on any seed. R1RB itself was grown 3 at a time.
- **Hp2 and Hp3, in s1 (and Hp3 in r1):** the same arbor family as a3.
  - root nodes identical, and the same node count in every Netmorph file;
  - 78–79 % of cylinder positions shared;
  - every cylinder's radius is exactly 0.5 × a3's at the same index;
  - Hp3 r1's total volume is exactly 0.25 × a3's.
- **Hp1:** a different family in every round; 8 % of positions shared.

## 3. R1 table: a3 (R1RB) against a4 r1 and r2 (M, w1 typed run)
The full table, all step-1 rows for 3 runs per seed, is in `compare_r1a4_table.md`; the data is in `compare_r1a4.json`.

| seed | measure | a3 R1RB | a4 r1 | a4 r2 |
|---|---|---|---|---|
| Hp1 | B-05 mean (p10), nS | PASS 99.60 (35.2) | PASS 99.27 (34.8) | PASS 103.1 (34.2) |
| Hp1 | A-08 syn/pair P→P / P→I | PASS 1.955 / 2.085 | PASS 1.740 / 1.998 | PASS 1.634 / 2.283 |
| Hp1 | B-02 conn. prob. P→P | 0.1002 | 0.1151 | 0.1200 |
| Hp1 | pairs; cylinders; median radius µm | 4569; 913 261; 0.807 | 4764; 911 504; 0.402 | 4896; 899 985; 0.402 |
| Hp2 | B-05 mean (p10), nS | PASS 98.20 (36.6) | PASS 99.22 (37.1) | PASS 97.54 (41.4) |
| Hp2 | A-08 syn/pair P→P / P→I | PASS 1.849 / 2.695 | PASS 1.766 / 2.976 | PASS 1.821 / 1.924 |
| Hp2 | B-02 conn. prob. P→P | 0.1357 | 0.1321 | 0.1326 |
| Hp2 | pairs; cylinders; median radius µm | 4938; 892 050; 0.808 | 4800; 896 001; 0.404 | 4706; 883 986; 0.402 |
| Hp3 | B-05 mean (p10), nS | PASS 94.17 (41.6) | PASS 94.17 (41.6) | PASS 93.41 (44.8) |
| Hp3 | A-08 syn/pair P→P / P→I | PASS 1.642 / 2.480 | PASS 1.637 / 2.447 | PASS 1.681 / 2.281 |
| Hp3 | B-02 conn. prob. P→P | 0.1380 | 0.1408 | 0.1200 |
| Hp3 | pairs; cylinders; median radius µm | 4792; 896 207; 0.805 | 4835; 896 207; 0.403 | 4500; 904 638; 0.405 |

A-01, A-03, A-05 and A-06 pass on every seed in every column.

**Totals across 3 runs × 3 seeds × 2 rounds:**
- **Verdict flips: 0.**
- **Value changes: 1058** (r1 467, r2 591). These are step-1 values and reported fields that differ from a3.
- **Metric changes:** typically 450–508 of the 644–676 numeric metrics per run. Hp3 r1, the same family as a3, has fewer: 194 (w1) and 208 (Netmorph folder).
- **Delays:** 1.100 ms on every pathway in all columns.
- **Cell types:** read from the file (version 1); they agree on 146/146.

**The 21 profile status changes (M):** these are profile comparison rows (pass/flag), not step-1 verdicts.
- They are 7 distinct changes, each seen in all 3 runs (Netmorph folder, w1 typed, w1 default): 7 × 3 = 21.
- Hp1 has none, and Hp3 r1 has none.

| seed | round | profile row | a3 → a4 |
|---|---|---|---|
| Hp2 | r1 | conn_prob pyramidal→pyramidal | flag → pass |
| Hp2 | r1 | conn_prob interneuron→interneuron | pass → flag |
| Hp2 | r2 | conn_prob pyramidal→pyramidal | flag → pass |
| Hp2 | r2 | conn_prob pyramidal→interneuron | flag → pass |
| Hp2 | r2 | conn_prob interneuron→interneuron | pass → flag |
| Hp3 | r2 | conn_prob pyramidal→pyramidal | flag → pass |
| Hp3 | r2 | syn_per_pair interneuron→interneuron | pass → flag |

- 4 distinct changes go flag → pass and 3 go pass → flag.
- All are connection-probability or synapses-per-pair rows near a profile edge. They move with the regrowth draw, as R1R's 92 value changes did, not with the radius.

**Radius (M):**
- The median radius is halved on every seed: a4/a3 = 0.498–0.503.
- The volume-fraction grid sums are exactly 0.250 a4/a3 on Hp3 r1, which is the same arbor family.
- On the different networks they range from 0.13 to 0.81. A few very large axon cylinders dominate the axon sums: the largest radius is 139 µm on a3 Hp1, 203 µm on r1 Hp1 and 35 µm on r2 Hp1.

**Other checks (M):**
- **Metadata:** batch, sample and tags read back on the NetmorphOutput and the grown Model on 3/3 seeds in both rounds. `Storage_SetMetadata` worked on all 6 w1 copies.
- **w1 copies:** load by name, and the readback is ok on 3/3 (GABA W = 1; AMPA and NMDA unchanged; 0 unmapped keys).

## 4. Prediction score (PREREG_R1A4 §4)
**Convention:** hit = the stated event happened (as in R1R). For low-odds predictions, "miss" means the outcome I rated more likely happened.

| id | prediction (stated odds) | result | score |
|---|---|---|---|
| D-1 | r1 = r2 on 3/3 (40 %) | 0/3 identical | miss (rated unlikely) |
| D-2 | s1 = s2 on 3/3 if D-1 fails (55 %) | 3/3 identical | hit |
| C-1 | pair table = a3 on ≥1 seed (25 %); on 3/3 (10 %) | 0/3 | miss / miss (both rated unlikely) |
| C-2 | same family as a3 (roots), 1–2 of 3 expected | 1/3 (Hp3) | hit |
| G-1a | radius ratio 0.5 per cylinder where positions equal (90 %) | no seed had equal positions | not scored |
| G-1b | median ratio 0.48–0.52 on every seed (85 %) | 0.498–0.503 | hit |
| G-2 | compartments within 3 % where positions differ (85 %) | within 1.5 % | hit |
| G-3 | tester values identical where network equals a3 (85 %) | no equal network | not scored |
| G-4 | volfrac ratio 0.250 ± 0.001 same network, 0.22–0.28 otherwise (80 %) | 0.13–0.81 on Hp1, 0.285 on Hp3 r2 | miss |
| G-5 | 0 flips; B-05 in band; A gates pass (85 %) | yes | hit |
| G-6 | delays 1.1 ms; types 146/146 (90 %) | yes | hit |
| G-7 | each r1 growth ≤ 775 s (75 %) | 685–710 s | hit |
| M-1 | metadata reads back on 3/3 (85 %); SetMetadata on w1 (50 %) | yes; yes | hit / hit |
| W-1 | w1 loads, readback ok (85 %) | 3/3 | hit |

**Score: 10 hit, 4 miss, 2 not scored.**
- Of the 4 misses, 3 were predictions I rated unlikely: D-1 and both parts of C-1.
- The real miss is G-4. I did not expect a few huge cylinders to dominate the axon volume sums on a different network.
- Brier score over the 13 binary predictions: 0.12.

**Post-hoc, for G-1a and G-3:** Hp3 r1 shares a3's arbor family. Its volume sums are exactly 0.250, and every index-aligned radius ratio is 0.5 on Hp2/Hp3 s1. Its tester values still differ, because the synapses differ.

## 5. R2A4
R2A4 is the R2 rerun on the a4 r1 networks, under PREREG_R1A4 §6.
- The scripts were frozen and committed before the run (bf61fd28; diff in `../R2A4/DIFF_vs_R2.txt`).
- Job jmy9vobje40 started at 00:33 PST on ports 8740–8744 and cores 48–55.
- Planner:
  - plan A: hash c7278d3ef1f21a47, 20 eligible targets, targets [21, 39, 56, 58, 71, 78, 88, 117];
  - plan B: seed cell 58, K = 30.
- **Results (`../R2A4/R2A4_RESULTS.md`):**
  - G_needed is 13.72 nS with GABA on and off, the same as R2.
  - Part B event end is 9.3 ms with GABA on and 16.7 ms off (R2: 8.9 / 16.4).
  - R2A4's own predictions: 9 hit, 1 miss.
