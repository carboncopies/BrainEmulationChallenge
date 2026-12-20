# PREREG R1R: regrow R1 under John's account, rescore with the new realism tester, and compare stacks

w3:p8, 2026-12-20, task r1-regrow-johnjose (John's request, plus the amendment: arm B uses the full latest stack). PROTOCOL v2.0.1, step 0. Written and frozen before any run in this task. **M** = measured, **E** = estimated.

## 1. Question
1. Does the new realism tester (BEC main) change any R1 score or verdict on the original R1 models?
2. Does the tester now read cell types from NES metadata, and do they agree with ours (Netmorph type column)?
3. Is R1 reproducible under John's account on the same stack (arm A)?
4. What changes on the full latest stack (arm B)?

## 2. Fixed inputs (M)
- **R1 originals (read only):** `Hp{1,2,3}_w1-20261215-161104` and `Hp{1,2,3}-grown-20261215-161104` in `/var/lib/BrainGenix/NES/Admonishing/Models/`. Netmorph outputs as in `R1/runs/r1_20261215-161104_fixed.json`. The model files are version 0. Randal back-filled `.metadata.json` files beside them on 2026-12-16, with an empty `user` section (no `cell_types`).
- **Old scores:** `R1/runs/score_20261215-161104.json`. Tester copy `wt/bec-autoassoc/src/components/realism_tester`, tree-identical to BEC 21b1b40d (before the format-v1 and metadata commits).
- **New tester:** worktree `wt/bec-rt-main-r1r` at BEC origin/main **dd5b9179795db515de275554aa8d2a59c618e12a**. Its tester folder is identical to fc5800cb (no diff in `src/components/realism_tester`). Not modified. Used through `REALISM_TESTER_DIR` for this task only.
- **Config:** R1's model text (`R1/models/Hp{1,2,3}.netmorph`; `r1r.py` asserts equality): H′ = H + `D_synmax.interneuron.pyramidal=0.40`, seeds 63121–63123, 3 growths at once on one NES, LIFC, abstracted functional, STDP off.
- **Arm A stack:**
  - NES ba758ff6a (`wt/nes-master-a2`, includes the delay fix);
  - API 8c0cd092c (`wt/api-master-a2`);
  - PythonClient 8b3c6f8 (`wt/pyclient-main-a2`);
  - Netmorph pin NetmorphCMake 4797b7b (v2026.11.0);
  - own instance on ports 8730–8734, cores 40–47.
- **Arm B stack** (new worktrees; the `*-a2` worktrees are left as they are):
  - NES origin/master **8d24c16a33a3f6202b0c407fb36028efddfd5365** (`wt/nes-master-r1r`);
  - API origin/master **8c0cd092c0bd673612d559efafd7dbe07db20976** (`wt/api-master-r1r`; same commit as arm A, built fresh);
  - PythonClient origin/main **55dd018d78e3a8553f75618fb449b5e171683636** (`wt/pyclient-main-r1r`);
  - same Netmorph pin 4797b7b;
  - own instance on ports 8740–8744, cores 48–55.
  - NES changes since ba758ff6a (26 commits): model file format v1; dendrite and axon compartments built once each; ModelSave keeps edited weights; stored-item metadata; STDP and LIFC parameter checks; SimulationUUID.
- **Login:** John's saved file (`~/.config/braingenix/credentials.json`), never printed. The scripts unset `BRAINGENIX_USER`/`PASSWORD`, and every saved model and Netmorph output must lie under `/var/lib/BrainGenix/NES/johnjose/` (asserted).
- **Weight-1 step:** as R1, for both arms. Live GABA route check, then the stored w1 model as an offline-patched copy (W = 1 where NT = GABA), reloaded and read back. Arm B could use ModelSave for edited weights, but the same route is kept so the arms compare.

## 3. Scoring (pinned scripts, sha256 in FROZEN_R1R.sha256)
- `R1R/r1r_score.py`: new tester, profile ca3_verified, `--step1 randal_dec6/STEP1_ASSUMPTIONS_v4.json`. Per seed:
  - (a) the Netmorph folder (as R1);
  - (b) the w1 model with `--cell-types <Netmorph folder>` (as R1);
  - (c) the w1 model with default cell types.
  - It also rebuilds, with the tester's own code, the cell types it picks by default and compares them cell by cell with ours. Delays per pathway come from the w1 file.
- `R1R/r1r_compare.py`: identity checks and the table. B-05 mean and p10 come from (b); A-01/03/05/06/08/09 from (a) and (b); delays from the w1 file. A **flip** is any status change for the same gate, metric and source between adjacent columns (old R1 → rescore → A → B).
- Helpers: `r1r_io.py` (reads model file versions 0 and 1 with the new io_nes), `nes_lib_r1r.py`, `r1r.py`, `run_r1r.sh`.

## 4. Predictions
Rescore of the originals (new tester):
- **R-1 (E, 85 %):** Netmorph-folder scores (a) identical to the old R1 values, within 1e-6 relative, on every gate. The tester changes touch NES input only.
- **R-2 (E, 80 %):** w1 typed scores (b) identical to old R1, all gates, values within 1e-6. **(E, 90 %)** no verdict flip anywhere in (a) or (b).
- **R-3 (M-based, 90 %):** default run (c) does *not* get types from metadata (the `user` section is empty). It falls back to the file, and version 0 gives types inferred from receptors (excitatory/inhibitory). **(E, 85 %)** the inferred types agree with ours on 146/146 cells (pyramidal ↔ excitatory, interneuron ↔ inhibitory).
- **R-4 (E, 60 %):** in (c), gates keyed to "pyramidal" and "interneuron" cannot be evaluated (n/a or NOT EVALUATED), because the profile's type names do not match the inferred ones.

Arm A (regrow, same stack, John's account):
- **A-1 (E, 90 %):** 3/3 growths complete; 146 neurons; w1 readback ok; files under johnjose.
- **A-2 (E, 80 %):** connectome identical to R1 on 3/3 seeds. This means the grown-model pair table is identical (per pre, post and transmitter: receptor count, summed G, delays, weights), the receptor columns are byte-identical, and the Netmorph `.synapses` file is identical. In particular, seed 63123 reproduces R1's new-stack Hp3 arbors, not the old-stack H3.
- **A-3 (E, 90 % given A-2):** every tester value and verdict identical to the rescore.

Arm B (full latest stack), run only if A-2 holds on 3/3 seeds:
- **B-1 (E, 80 %):** Netmorph output files identical to arm A (same Netmorph pin).
- **B-2 (E, 70 %):** pair table identical to arm A (one receptor per Netmorph synapse in both versions). Receptor count identical.
- **B-3 (E, 85 %):** model file version 1, with about half of arm A's neurite cylinders (ratio 0.45–0.55, E 70 %).
- **B-4 (E, 75 %):** the default run (c) takes cell types from the file ("Netmorph neuron type stored in the NES model file") and agrees with ours on 146/146. Axon/dendrite labels are read, not inferred.
- **B-5 (E, 85 %):** no verdict flip against arm A in (a) or (b). The (a) values are identical (Netmorph folder unchanged). The (b) values of length gates may move by under 2 % (labels read instead of inferred; E 60 %); B-05 and A-08/A-09 are unchanged.
- **D (E, 90 %):** delays 1.100 ms on every pathway in all columns.

## 5. Decision and stop rules
- Arm B runs only if arm A matches R1 (pair table and synapses file identical, 3/3 seeds; `r1r_compare.py gateA` exit 0). Otherwise stop after arm A and report where the first difference lies.
- Any growth that fails or leaves the johnjose folder: stop that arm and report. No retries without a DEVIATIONS entry.
- No tuning. Nothing in this task changes R1's D1 verdict unless a flip is found; a flip is reported to John, not acted on.

## 6. Budget (E)
- Arm A: 3 growths, about 25 min wall and 1.5 NES core-h (R1: 1331 s, 5120 NES cpu-s).
- Arm B: the same.
- Tester: 27 runs, about 0.5 core-h.
- Build of arm B's NES and API: about 10 min on cores 48–63.
- **Total about 4 core-h, 1.5 h wall.** Cores 40–47 (rescore and A) and 48–55 (B). Logged in COST_LOG.csv.
