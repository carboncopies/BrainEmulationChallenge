# R1R results: rescore of R1 with the new realism tester (part 1), arm A regrow under John's account (part 1), arm B on the latest stack (part 2)

w3:p8, 2026-12-20. Task r1-regrow-johnjose. Prereg `../PREREG_R1R.md`, frozen and committed (599ea8ab) before any run. Deviations: `../DEVIATIONS.md` R1R-1. Part 2 (arm B, latest stack, job jmxw65uykvm) is §7–§11 below.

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

---

# Part 2: arm B (a3 stack), 2026-12-20, job jmxw65uykvm

**Summary (part 2).**
- **Arm B ran clean:** 3/3 growths, w1 readback ok, rc 0. The files are version 1, with exactly half the neurite cylinders of a same-network version 0 file, and the cell types are read from the file (146/146 agree).
- **0 verdict flips** in any column (old / rescore / A / B). Delays are 1.100 ms everywhere.
- **No stack effect on any score.** All 92 value changes (46 rescore→A, 46 A→B) are growth nondeterminism. Where B regrew the same network family as an earlier column, the only changes are A-08 synapses per pair, by 0.2–2.8 %. That matches same-stack drift within a family (0.5–1.2 %, A vs R1 on Hp1). The length gates are identical despite the halved cylinders.
- **New baseline networks** for R2 / O-1 / O-2 reruns: `R1RB-Hp{1,2,3}_w1-20261220-101830` (§10). B's Hp1 is a new network family; reruns on Hp1 change network as well as stack.

## 7. Setup and run checks, arm B (M)
- **Stack (a3):**
  - NES 8d24c16a33a3f6202b0c407fb36028efddfd5365 (`wt/nes-master-r1r`);
  - API 8c0cd092c0bd673612d559efafd7dbe07db20976 (`wt/api-master-r1r`);
  - PythonClient 55dd018d78e3a8553f75618fb449b5e171683636 (`wt/pyclient-main-r1r`);
  - tester BEC dd5b9179 (same as part 1);
  - NetmorphCMake pin 4797b7b, the same as arm A.
- **Instance:** own, on ports 8740–8744 and cores 48–55, with John's login. Frozen R1R scripts, run through `run_r1r_B.sh` (DEVIATIONS R1R-1). The instance was stopped at the end (NES 1350265 and API 1351194 terminated; ports 8740–8744 free).
- **Run:** 3/3 growths done (Hp3 10:43:00, Hp2 10:43:20, Hp1 10:44:21; about 1450–1550 s each). 146 neurons. Live GABA route and offline W = 1 patch as in R1; w1 reload readback ok on 3/3.

## 8. Table: old R1 / rescore / arm A / arm B (w1 typed run; Netmorph-folder values are the same wherever both exist; values to the tester's 4 significant figures, exact values in `compare.json`)
The full table is in `compare_table.md` (all sources: Netmorph folder, w1 typed, w1 default types) and `compare.json`. All verdicts are PASS, except A-09, which is REPORT (no band) in every column.

| seed | measure | old R1 | rescore | arm A | arm B |
|---|---|---|---|---|---|
| Hp1 | B-05 mean (p10), nS | 99.25 (33.9) | 99.25 (33.9) | 99.25 (33.9) | 99.60 (35.2) |
| Hp1 | A-01 interneuron proportion | 0.1233 | 0.1233 | 0.1233 | 0.1233 |
| Hp1 | A-03 axon length, interneuron (µm) | 54,260 | 54,260 | 54,260 | 53,626 |
| Hp1 | A-05 dendrite length, pyramidal (µm) | 11,600 | 11,600 | 11,600 | 11,680 |
| Hp1 | A-06 dendrite length, interneuron (µm) | 8,589 | 8,589 | 8,589 | 8,666 |
| Hp1 | A-08 synapses per pair, P→P / P→I | 1.722 / 1.964 | 1.722 / 1.964 | 1.731 / 1.988 | 1.955 / 2.085 |
| Hp1 | A-09 synapses per pair, I→P (REPORT) | 7.338 | 7.338 | 7.338 | 7.388 |
| Hp2 | B-05 mean (p10), nS | 98.20 (36.6) | 98.20 (36.6) | 101.1 (39.8) | 98.20 (36.6) |
| Hp2 | A-01 | 0.1233 | 0.1233 | 0.1233 | 0.1233 |
| Hp2 | A-03 | 52,150 | 52,150 | 52,650 | 52,150 |
| Hp2 | A-05 | 12,060 | 12,060 | 12,030 | 12,060 |
| Hp2 | A-06 | 8,988 | 8,988 | 8,430 | 8,988 |
| Hp2 | A-08 P→P / P→I | 1.826 / 2.773 | 1.826 / 2.773 | 1.998 / 1.970 | 1.849 / 2.695 |
| Hp2 | A-09 | 7.274 | 7.274 | 7.472 | 7.274 |
| Hp3 | B-05 mean (p10), nS | 99.45 (39.8) | 99.45 (39.8) | 94.17 (41.6) | 94.17 (41.6) |
| Hp3 | A-01 | 0.1233 | 0.1233 | 0.1233 | 0.1233 |
| Hp3 | A-03 | 50,400 | 50,400 | 49,840 | 49,840 |
| Hp3 | A-05 | 12,440 | 12,440 | 12,090 | 12,090 |
| Hp3 | A-06 | 8,692 | 8,692 | 8,616 | 8,616 |
| Hp3 | A-08 P→P / P→I | 1.765 / 2.846 | 1.765 / 2.846 | 1.638 / 2.495 | 1.642 / 2.480 |
| Hp3 | A-09 | 7.346 | 7.346 | 6.995 | 6.995 |
| all | delays min–max, all pathways (ms) | 1.100–1.100 | 1.100–1.100 | 1.100–1.100 | 1.100–1.100 |
| all | verdicts | all PASS | all PASS | all PASS | all PASS |

**Model file facts (w1 models, M):**

| seed | file version (flags) | cylinders R1 / A / B | B ÷ same-family partner | receptors R1 / A / B | neurons |
|---|---|---|---|---|---|
| Hp1 | v0 / v0 / v1 (grouped) | 1,822,902 / 1,822,902 / 913,261 | – (new family; ÷ A = 0.501) | 23,567 / 23,619 / 23,553 | 146 |
| Hp2 | v0 / v0 / v1 (grouped) | 1,784,100 / 1,834,872 / 892,050 | ÷ R1 = **0.5000** exactly | 24,842 / 24,311 / 24,885 | 146 |
| Hp3 | v0 / v0 / v1 (grouped) | 1,830,316 / 1,792,414 / 896,207 | ÷ A = **0.5000** exactly | 23,767 / 22,891 / 22,895 | 146 |

Compartments = cylinders + 146 somata in every file. The neurite dedup in NES master halves the compartments exactly, and the tester's length gates come out identical: v0 files are read in "duplicated" geometry mode with axon/dendrite inferred, v1 files in "labelled" mode with axon/dendrite read from the compartment lists. A-03/A-05/A-06 agree to the printed digit within a family.

## 9. Which of the 92 value changes are stack effects? (M; yardstick = A-vs-R1 spread)
**Network families (M):** I compared the Netmorph outputs with the pointer labels masked (`\b1[34]\d{13}\b`; the labels are memory addresses).
- **Hp1:** R1 = A (root nodes identical). **B is a third family**, different from the 2nd root node on.
- **Hp2:** **B = R1** (root nodes identical; 13,570/16,854 bifurcation lines identical; drift from line 4424 on). A is another family.
- **Hp3:** **B = A** (root nodes identical; 16,783/16,932 bifurcation lines identical; drift from line 4334 on). R1 is another family.

So every seed has at least two families, and which one a growth lands in is not set by the stack: each stack produced both.

**Classification of the w1 typed values** (13 per seed; mean and p10 counted separately):

| comparison | stack | changed | largest change | class |
|---|---|---|---|---|
| A vs R1, Hp1 (same family) | same (ba758ff6a) | 2/13, A-08 only | +1.2 % (A-08 P→I) | within-family drift: the **yardstick** |
| B vs R1, Hp2 (same family) | a2 → a3 | 2/13, A-08 only | −2.8 % (A-08 P→I) | within-family drift |
| B vs A, Hp3 (same family) | a2 → a3 | 2/13, A-08 only | −0.6 % (A-08 P→I) | within-family drift |
| A vs R1, Hp2 / Hp3 (family switch) | same | 12/13 each | −29 % (A-08 P→I, Hp2) | family switch |
| B vs A, Hp1 / Hp2 (family switch) | a2 → a3 | 12/13 each | +37 % (A-08 P→I, Hp2) | family switch |

(The A-09 p10 moves of ±50–100 % in family switches are integer steps, 1 ↔ 2 synapses.)

**Result:**
- **A→B, 46 changes:**
  - Hp1, 20: family switch;
  - Hp2, 20: family switch (B returns to R1's family);
  - Hp3, 6: within-family drift, A-08 only, counted once in each of the three sources.
- **Rescore→A, 46 changes:** all growth nondeterminism (part 1, §3).
- **Stack effects on the scores: none detectable.** Same-family cross-stack changes are 0.2–2.8 %, only in A-08, and of the same kind and size as same-stack drift (0.5–1.2 %).
  - Hp2's −2.8 % is above the single same-stack yardstick value. With one yardstick pair this is not evidence of a stack effect (E).
  - The A-08 drift comes from the synapse step: within a family the `.synapses` files diverge from line about 8,400 (A vs R1, Hp1) to 15,900 (B vs R1, Hp2) on.
- **Stack effects present, but only in the file:** format v1; exactly half the cylinders; cell types and axon/dendrite labels stored and read; receptors grouped (flags 1). Receptor counts stay one per Netmorph synapse (Netmorph `.synapses` lines − 1 header = receptors, on all six A/B files).

## 10. New baseline networks for R2 / O-1 / O-2 reruns (M)
In `/var/lib/BrainGenix/NES/johnjose/Models/`, each with a `.metadata.json` beside it:

| seed | simulation model (GABA W = 1) | grown model (as saved by NES) | Netmorph output |
|---|---|---|---|
| Hp1 (seed of R1 Hp1) | `R1RB-Hp1_w1-20261220-101830` | `R1RB-Hp1-grown-20261220-101830` | `NetmorphOutput/c1f0788d-e79b-4445-8e51-8f1c247826c7/` |
| Hp2 | `R1RB-Hp2_w1-20261220-101830` | `R1RB-Hp2-grown-20261220-101830` | `NetmorphOutput/7eac1030-cf65-40fe-89da-9ef6e643b29f/` |
| Hp3 | `R1RB-Hp3_w1-20261220-101830` | `R1RB-Hp3-grown-20261220-101830` | `NetmorphOutput/bfc3f665-67cf-4c1b-9361-2221a93967d9/` |

Notes for the reruns:
- **Use the saved files, not the seeds.** A regrow will not reproduce them.
- **Hp1 is a new network** (not R1's Hp1), so changes in R2/O-1 on Hp1 mix network and stack. Hp2 is R1's network family, and Hp3 is arm A's.
- **Format:** the files are version 1. Read them with `a3_stack/tools/model_file.py` or the dd5b9179 tester.
- **STDP:** the default is now Nearest; pass Legacy to compare with R0.
- **Weights:** the w1 models were made with R1's offline weight patch. ModelSave now keeps edited weights; I did not test that here.

## 11. Predictions, all (PREREG_R1R §4)

| # | prediction | result (M) | verdict |
|---|---|---|---|
| R-1 | Netmorph-folder scores identical to old R1 | identical | hit |
| R-2 | w1 typed identical; no flip | identical; 0 flips | hit |
| R-3 | no types from metadata; inferred types agree 146/146 | none in metadata; 146/146 | hit |
| R-4 | pyramidal/interneuron gates not evaluable in the default run | evaluated (profile maps exc/inh) | miss |
| A-1 | 3/3 growths, w1 ok, files under johnjose | yes | hit |
| A-2 | connectome identical to R1, 3/3 | differs on 3/3 | miss |
| A-3 | tester identical given A-2 | condition failed | not scored |
| B-1 | Netmorph files identical to A | growth nondeterministic | not testable (R1R-1) |
| B-2 | pair table identical to A | growth nondeterministic | not testable (R1R-1) |
| B-3 | v1 file, cylinders ÷ A in 0.45–0.55 | v1; 0.501 / 0.486 / 0.500 (0.5000 within a family) | hit |
| B-4 | default types read from the file, 146/146; labels read | yes; "read from compartment lists" | hit |
| B-5 | no verdict flip vs A | 0 flips | hit |
| B-5 (values) | lengths move < 2 %; B-05, A-08 and A-09 unchanged (checked on the same-family pair, Hp3) | lengths, B-05 and A-09 identical; A-08 −0.6 / +0.2 % | lengths hit; A-08 miss (drift) |
| D | delays 1.100 ms everywhere | yes, all four columns | hit |

**Score:** 8 hits (R-1, R-2, R-3, A-1, B-3, B-4, B-5, D), 2 misses (R-4, A-2), 3 not scored (A-3, B-1, B-2). The B-5 value sub-clause is split.

## 12. Cost, arm B (M unless marked)
- **Job jmxw65uykvm:** 1697 s wall (start → end, all; growth and save 1608 s; scoring and compare 89 s). NES CPU 5665 s plus API 165 s, 1.62 core-h; tester about 0.08 core-h (E).
- **Arm B build:** about 2.4 core-h at most (E), listed in part 1 and not in either row.
- **R1R total:** about 3.3 core-h measured, plus the build (E 2.4). Prereg budget about 4 core-h.
- Logged in COST_LOG.csv.
