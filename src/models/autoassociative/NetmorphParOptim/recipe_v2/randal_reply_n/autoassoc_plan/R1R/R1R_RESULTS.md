# R1R results, part 1: rescore of R1 with the new realism tester, and arm A (regrow under John's account)

w3:p8, 2026-12-20. Task r1-regrow-johnjose. Prereg `../PREREG_R1R.md`, frozen and committed (599ea8ab) before any run. Deviations: `../DEVIATIONS.md` R1R-1. Part 2 (arm B, latest stack) follows when job jmxw65uykvm ends.

**Summary.**
- **New tester:** it changes nothing on the original R1 models. All values are identical, there are 0 verdict flips, and R1's D1 GO stands.
- **Cell types:** the tester does not get them from metadata for these models. The back-filled metadata has no cell types, so it infers excitatory/inhibitory from receptors, which agree with ours on 146/146 cells.
- **Arm A** (same config, seeds and stack, under johnjose) does **not** reproduce R1's connectomes on any seed. The cause is run-to-run nondeterminism in Netmorph growth inside NES, not the account. The scores stay within seed spread with 0 verdict flips. Arm B was therefore started anyway (DEVIATIONS R1R-1).

## 1. Setup (M)
- **Tester:** new worktree `wt/bec-rt-main-r1r`, BEC main dd5b9179795d. Its tester folder is identical to fc5800cb (format v1 + SC files, cell types from NES metadata); unmodified. The old R1 scoring used `wt/bec-autoassoc`'s tester, tree-identical to BEC 21b1b40d.
- **Arm A stack:** NES ba758ff6a, API 8c0cd092c, PythonClient 8b3c6f8 (`wt/*-a2`); own instance on ports 8730–8734, cores 40–47.
- **Login:** John's saved login. Models and Netmorph outputs are under `/var/lib/BrainGenix/NES/johnjose/`: `R1RA-Hp{1,2,3}-grown-20261220-091714` and `R1RA-Hp{1,2,3}_w1-20261220-091714`.
- **Arm A run checks:** 3/3 growths done (1360–1400 s each); 146 neurons; GetConnectome ↔ file mapping equal; live GABA route gave weight 1 on all groups; w1 reload readback ok.
- **Stack pinning:** p4 made stack a3 the default mid-run (e36eccb5). It did not affect this job, because every step names its binaries, client and tester explicitly.

## 2. Table: old R1 / rescore (new tester) / arm A
Gate status and value, from the Netmorph-folder run (A gates) and the w1 typed run (B-05). The w1 typed values of A-01…A-09 are identical to the Netmorph-folder values in every column.

| seed | measure | old R1 | rescore (new tester) | arm A (regrow, johnjose) |
|---|---|---|---|---|
| Hp1 | B-05 mean (p10), nS | PASS 99.25 (33.9) | PASS 99.25 (33.9) | PASS 99.25 (33.9) |
| Hp1 | A-01 proportion interneuron | PASS 0.1233 | PASS 0.1233 | PASS 0.1233 |
| Hp1 | A-03 axon length, interneuron (µm) | PASS 54 260 | PASS 54 260 | PASS 54 260 |
| Hp1 | A-05 dendrite length, pyramidal | PASS 11 597 | PASS 11 597 | PASS 11 597 |
| Hp1 | A-06 dendrite length, interneuron | PASS 8 589 | PASS 8 589 | PASS 8 589 |
| Hp1 | A-08 synapses/pair P→P | PASS 1.722 | PASS 1.722 | PASS 1.731 |
| Hp1 | A-08 synapses/pair P→I | PASS 1.964 | PASS 1.964 | PASS 1.988 |
| Hp1 | A-09 synapses/pair I→P | REPORT 7.338 | REPORT 7.338 | REPORT 7.338 |
| Hp2 | B-05 mean (p10), nS | PASS 98.20 (36.6) | PASS 98.20 (36.6) | PASS 101.1 (39.8) |
| Hp2 | A-01 | PASS 0.1233 | PASS 0.1233 | PASS 0.1233 |
| Hp2 | A-03 | PASS 52 150 | PASS 52 150 | PASS 52 650 |
| Hp2 | A-05 | PASS 12 060 | PASS 12 060 | PASS 12 030 |
| Hp2 | A-06 | PASS 8 988 | PASS 8 988 | PASS 8 430 |
| Hp2 | A-08 P→P | PASS 1.826 | PASS 1.826 | PASS 1.998 |
| Hp2 | A-08 P→I | PASS 2.773 | PASS 2.773 | PASS 1.970 |
| Hp2 | A-09 | REPORT 7.274 | REPORT 7.274 | REPORT 7.472 |
| Hp3 | B-05 mean (p10), nS | PASS 99.45 (39.8) | PASS 99.45 (39.8) | PASS 94.17 (41.6) |
| Hp3 | A-01 | PASS 0.1233 | PASS 0.1233 | PASS 0.1233 |
| Hp3 | A-03 | PASS 50 400 | PASS 50 400 | PASS 49 840 |
| Hp3 | A-05 | PASS 12 440 | PASS 12 440 | PASS 12 090 |
| Hp3 | A-06 | PASS 8 692 | PASS 8 692 | PASS 8 616 |
| Hp3 | A-08 P→P | PASS 1.765 | PASS 1.765 | PASS 1.638 |
| Hp3 | A-08 P→I | PASS 2.846 | PASS 2.846 | PASS 2.495 |
| Hp3 | A-09 | REPORT 7.346 | REPORT 7.346 | REPORT 6.995 |
| all | delays, every pathway (ms) | 1.100–1.100 | 1.100–1.100 | 1.100–1.100 |
| all | tester verdicts | all A gates + B-05 PASS | same | same |

- **Verdict flips:** 0, across old → rescore → A, in the Netmorph-folder, w1 typed and w1 default-type runs.
- **Value changes:** 46 in total, all between the rescore and arm A (Hp1 6, Hp2 20, Hp3 20). None is between old R1 and the rescore. So every change comes from the regrown networks, none from the new tester. The largest moves: Hp2 A-08 P→I −29 % (2.77 → 1.97), Hp2 A-08 P→P +9 %, Hp2 A-06 −6 %, Hp3 A-08 P→I −12 %, Hp3 B-05 −5 % (99.45 → 94.17). All stay inside their bands; seed-to-seed spread in R1 was of the same size.
- Full table with all sources: `R1R/compare_table.md`; data `R1R/compare.json`. Scores: `R1R/rescore/score_rescore.json`, `R1R/A/score_A.json`.

## 3. Why the identity gate failed (exit 5)
**Gate rule (prereg §5):** the grown-model pair table and the Netmorph `.synapses` file must both be identical to R1's, on 3/3 seeds. **Both checks fail on all three seeds, not only 63123.**

| seed | pairs R1 → A | pair keys in only one | same-key pairs with different values | receptors R1 → A | neurite cylinders R1 → A |
|---|---|---|---|---|---|
| Hp1 | 6600 → 6608 | 1642 | 1110 | 23 567 → 23 619 | 1 822 902 → 1 822 902 |
| Hp2 | 7026 → 6363 | 5647 | 3114 | 24 842 → 24 311 | 1 784 100 → 1 834 872 |
| Hp3 | 6476 → 6859 | 6365 | 2723 | 23 767 → 22 891 | 1 830 316 → 1 792 414 |

The Netmorph files were compared with their labels masked. The labels are memory addresses (140069… in R1, 140527… in arm A), so they differ on every run.
- **Soma positions** (`.neurons`): identical on 3/3 seeds. The seed fixes the cell placement.
- **Hp1:** root nodes identical, and every bifurcation and growth-cone line is present in the same order (0 structural differences). The coordinates first differ in the last printed digit (for example 19.280142 vs 19.280141). That drift is amplified along the growth: median 0, 99th percentile 26 µm (bifurcations) and 52 µm (growth cones), maximum 79 / 121 µm, with 7 % and 20 % of nodes moved more than 0.01 µm. The result is 52 more receptors and 8 more pairs.
- **Hp2, Hp3:** different from the second root node on (0 % of lines shared); a different arbor altogether.
- **Families:** comparing with the old-stack H growths (combo_h, Admonishing, old NES):
  - Hp3: arm A shares root nodes with old-stack H3, while R1's Hp3 is another family. This is the "Hp3 grew different arbors" seen in R1 (R1-3 / prediction 6).
  - Hp2: R1 shares the H2 family, while arm A is another.
  - Hp1: all three are one family, differing at rounding level.
- **Verdict:** this is genuine run-to-run nondeterminism of Netmorph growth inside NES. It acts at floating-point level and is amplified by growth, sometimes enough to send the arbor down another path. It is **not** the account or storage path: the old stack under Admonishing and the new stack under johnjose can give the same family, and the same stack can give different ones. The source (3 concurrent growths in one NES process, or pointer-ordered containers given pointer labels) is not isolated here. A sequential single-growth repeat would separate the two.
- **Consequence:** a seed does not pin a network. R1, arm A and arm B networks are independent draws from the same recipe, and reproducibility must rest on the saved model and Netmorph files. All draws pass every gate. For the stop rule, see DEVIATIONS R1R-1.

## 4. Cell types and the new tester
- **Original R1 models:** version 0 files. Randal back-filled `.metadata.json` files on 2026-12-16, but their `user` section is empty. The new tester reports "the NES metadata sets no cell_types". With `--cell-types` it uses ours; without, it infers from outgoing receptors: excitatory 128 / inhibitory 18, matching our pyramidal 128 / interneuron 18 on **146/146** cells (Hp1–3, and arm A too).
- **Default-type runs:** they evaluate the same gates with the same verdicts, because the profile maps excitatory/inhibitory onto pyramidal/interneuron (prediction R-4 missed).
- **Metadata path:** to get types from metadata, a model would need `user.cell_types` (PythonClient 1.5.0 `metadata=` or `cell_types_from_regions=True`), or a version 1 file, which stores the Netmorph type per cell. That is the arm B check.

## 5. Predictions (part 1)

| # | prediction | result | verdict |
|---|---|---|---|
| R-1 | Netmorph-folder scores identical to old R1 | identical, all gates | hit |
| R-2 | w1 typed scores identical; no flip | identical; 0 flips | hit / hit |
| R-3 | no types from metadata; inferred types agree 146/146 | metadata sets none; 146/146 | hit / hit |
| R-4 | pyramidal/interneuron gates not evaluable in the default run | evaluated, same verdicts | miss |
| A-1 | 3/3 growths complete, w1 ok, files under johnjose | yes | hit |
| A-2 | connectome identical to R1, 3/3 | differs on 3/3 | miss |
| A-3 | tester identical to rescore (given A-2) | not applicable (A-2 failed); 0 flips | – |
| D | delays 1.100 ms everywhere | yes, old / rescore / A | hit (so far) |

## 6. Cost (M unless marked)
- **Job jmxw3vxohux:** 1732 s wall (rescore 137 s, arm A growth 1448 s, arm A scoring 138 s). NES CPU 5437 s plus API 161 s, about 1.56 core-h; tester about 0.08 core-h.
- **Arm B build (E):** NES 6 min and API 3 min, `-j 16` on cores 48–63, at most about 2.4 core-h.
- Logged in COST_LOG.csv.
