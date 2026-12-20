# Stack a3: the default for every netmorph/NES script from 2026-12-20 (task stack-a3-default)

John, 2026-12-20: "get the latest stack on everything and do our experiments". Worker w3:p4. Nothing was pushed.

## 1. Shas (fetched 2026-12-20 09:18 PST; nothing newer on origin)

| Part | a3 (sha) | a2 (sha) | Where |
|---|---|---|---|
| BrainGenix-NES | origin/master **8d24c16a3** | ba758ff6a | `wt/nes-master-r1r/Binaries/BrainGenix-NES` (built by R1R arm B, w3:p8, `R1R/B/build_b.sh`, rc 0, 09:15) |
| BrainGenix-API | origin/master **8c0cd092c** (same as a2) | 8c0cd092c | `wt/api-master-r1r/Binaries/BrainGenix-API` (same R1R build, rc 0, 09:21) |
| PythonClient | origin/main **55dd018** | 8b3c6f8 | installed in `a3_stack/venv` from a `git archive` of 55dd018 (`a3_stack/src/pyclient-55dd018`) |
| Realism tester | BEC main **dd5b9179** (tester folder last changed by **fc5800cb**) | bec-autoassoc / bec-netmorph copies of main as of Dec 15 | `wt/bec-rt-main-a3` (new detached worktree, read only) |

**No build was started.** NES and API are p8's R1R arm-B builds of exactly these shas. I waited for that build to finish (`R1R/logs/build_b.log`, "done rc=0"), then symlinked its binaries.

The tester gets its own detached worktree at dd5b9179. It is not p8's `wt/bec-rt-main-r1r`, which is part of R1R's running job. Its tester folder is identical to p8's (tree dca7c72d in both).

## 2. What "default" means now

| Piece | File | Default |
|---|---|---|
| Environment | `a3_stack/env.sh` (shell scripts source it) | `BGX_PY` (a3 venv), `BGX_PYCLIENT` (55dd018), `BGX_NES_BIN` / `BGX_API_BIN` (a3 builds), `BGX_INST` / `BGX_API_PORT` (8750), `REALISM_TESTER_DIR` (dd5b9179). It also unsets the env login variables. Any value can be overridden before sourcing. |
| Instance | `a3_stack/inst_a3.sh` | A copy of `a2_stack/inst_a2.sh`. Ports **8750-8754**, cores **32-39**, NES.yaml as master ships it with only the port changed (`Output_BasePath: /var/lib/BrainGenix/NES`, so the files go into per-user folders). `make` refuses to run until both binaries exist. |
| Client helpers | `a3_stack/nes_lib.py` | A copy of `a2_stack/smoke/nes_lib.py`. The client comes from `BGX_PYCLIENT` (default 55dd018), and the login is the saved file only (johnjose); env login variables are removed. |
| Model files | `a3_stack/tools/model_file.py` (new), `a3_stack/tools/model_delays.py` | Read model files of version 0 and 1 (section 4). |
| Tester | `randal_reply_n/rt_dir.py` | The order is now: `REALISM_TESTER_DIR` → the repo's own tester → **`REALISM_TESTER_DIR` default in `a3_stack/env.sh`** → bec-netmorph. Python scripts that don't source env.sh therefore also get dd5b9179. The tester itself is unchanged. |

**Going back to a2** for a reproduction:
1. Set `BGX_PYCLIENT=/home/johnjose/BrainGenix/wt/pyclient-main-a2`, `BGX_NES_BIN` / `BGX_API_BIN` to the `wt/*-master-a2/Binaries`, and `REALISM_TESTER_DIR` to the old tester.
2. Start `a2_stack/inst_a2.sh`.

`model_file.py` reads both file versions, so no other change is needed.

## 3. Smoke test on a3 (as johnjose; instance on 8750, cores 32-39; stopped afterwards)

Run with `. a3_stack/env.sh; cd a3_stack/smoke; $BGX_PY -I smoke.py 8750 api|grow`. The comparison is in `smoke/compare_a2_a3.txt`.

**Login:** "Logging in as johnjose (from ~/.config/braingenix/credentials.json (default entry localhost:8720))". The password was not printed.

**API distances** (`AddNetmorphLIFCReceptor` with HillocDistance, Velocity and SynapticDelay), read from the saved model and from spike latency next to a stamped twin with the same delay:

| HillocDistance_um | Velocity_mps | SynapticDelay_ms | expected | a3 saved OnsetDelay | a3 latency | a2 latency (both a2 runs) |
|---|---|---|---|---|---|---|
| 100 | 1.0 | 1.0 | 1.1 | **1.1** | 1.16016 | 1.16016 |
| 1000 | 4.0 | 0 | 0.25 | **0.25** | 0.31014 | 0.31014 |
| 2000 | 0.5 | 0 | 4.0 | **4.0** | 4.06023 | 4.06023 |
| 0 | 4.0 | 0.25 | 0.25 | **0.25** | 0.31014 | 0.31014 |

The stamped twins give the same latencies. **a3 is identical to a2.** Model: `/var/lib/BrainGenix/NES/johnjose/Models/a3smoke-api-20261220-092933` (file version 1).

**One small growth** (Randal's XOR reservoir, `smoke/nesvbp-xor-res-sep-targets`, Seed 0, LIFC):

| | a2 (Dec 15, two runs) | **a3** |
|---|---|---|
| Netmorph wall time | 235.7 s / 228.7 s | 231.3 s |
| Receptors | 4,556 | 4,556 |
| OnsetDelay_ms | 1.1 for all | **1.1 for all 4,556** |
| AMPA / GABA / NMDA receptors | 1,399 / 2,139 / 1,018 | 1,399 / 2,139 / 1,018 |
| Model file version | 0 | **1** (`NESM` header) |
| Compartments | 506,713 | **253,374** |
| Neurons with dendrite list length = axon list length | 35/35 (the neurite duplication) | **0/35**: duplication fixed (NES 59d5b5d76). Axon 78,879 + dendrite 174,460 compartments |
| Output | `/var/lib/BrainGenix/NES/{Admonishing,johnjose}/…` | `/var/lib/BrainGenix/NES/johnjose/NetmorphOutput/68287684-…/` and `…/johnjose/Models/a3smoke-grow-20261220-092942` |

**The a3 tester reads the a3 grown model:**
- It loads file version 1, with cell types taken from "Netmorph neuron type stored in the NES model file (version 1)".
- 35 cells, 3,538 contacts.
- Output: `smoke/tester_a3smoke_grow/`.

## 4. Upstream changes that break our scripts, and the fixes (in our scripts, not upstream)

**Breaks: model file format version 1** (NES 08c9a3217, Docs/SaveModel.md). Version 1 has a different header and three new sections at the end.
- The file now starts with a 24-byte header (`NESM`, version, header size), not the 4-byte neuron class. The counts and all later sections move by 20 bytes.
- The three new sections at the end break the old "neuron table ends at EOF" search. That search is `io_nes._neuron_flats`, which is now only a version-0 fallback in the tester.
- Our runners had the version-0 layout inline: `read(76)`, `b[4:76]`, `off = 76 + …`, then `_neuron_flats`. On an a3 model they would compute wrong offsets, or fail with "neuron flat table not found".

**Fix:** `a3_stack/tools/model_file.py`, with `layout(path)` giving the counts, receptor offset and version, and `neurons(path, h, off)`. The latter uses the tester's `_records` and falls back to `_neuron_flats` for version 0. The inline block was replaced in:
- `R0/r0.py`;
- `R1/r1.py`, `R1/r1_verify.py` and `R1/r1_score.py`;
- `R2/r2lib.py`.

`a3_stack/tools/model_delays.py` and `smoke/smoke.py` use the helper too.

**Regression check on a2 data:**
- On R1's saved model `Hp1_w1-20261215-161104` (version 0), `model_file` gives the same counts, the same receptor offset and the same 146 neuron records as the old inline code.
- `r2lib.structure()` (types, pyramidal/interneuron lists, every per-pair AMPA, GABA and NMDA conductance) gives byte-identical JSON from the old file (old tester) and the new file (a3 tester).

**Changed to a3 by default** (the client path, tester path, python and binaries). These were not broken, only pinned to a2:
- **Python runners:**
  - `R0/r0.py`, `R1/r1.py`, `R1/r1_verify.py` and `R2/r2_sim.py`;
  - `ampa_unitary/run_au.py`.

  These import `nes_lib` from `a3_stack` instead of `a2_stack/smoke`.
- **Tester path:** `R1/r1_score.py` and `R2/r2lib.py` take the tester from `rt_dir` (dd5b9179), not `wt/bec-autoassoc`. `r1_score` uses `BGX_PY`.
- **Shell scripts:**
  - `R1/run_r1.sh`, `R1/run_r1_finish.sh`, `R2/run_r2.sh` and `ampa_unitary/run_all.sh` use `PY=${BGX_PY:-a3 venv}`.
  - `R1/inst_r1.sh`, `R2/inst_r2.sh` and `ampa_unitary/inst_au.sh` use `NB` / `AB` from `BGX_NES_BIN` / `BGX_API_BIN`, defaulting to the a3 builds.
  - **Note:** their existing `inst/` folders still hold a2 symlinks (remake to switch). Their ports 8730-8734 are in use by R1R today.

All edited files compile (`py_compile`, `bash -n`). Originals as of before this change are in git (`bec-autoassoc`, commits before this one).

**Not breaking, but they change behaviour on a3 (decisions, not fixes):**
- **STDP pairing** (NES ad5b4d17d, client `SetSTDP(_DoSTDP, _Mode="")`):
  - "Nearest" is now the NES default. It pairs both spike orders using the presynaptic arrival time, and activity while STDP is off is never paired.
  - On a2 it was the old "Legacy" mode, which updates only at postsynaptic spikes.
  - Only `R0/r0.py` (finished) turns STDP on. R1, R2 and ampa_unitary keep it off.
  - **Any new run with STDP on gets Nearest unless it passes `_Mode="Legacy"`. To compare with R0, pass Legacy.** Not changed in any script.
- **ModelSave keeps edited LIFC receptor weights** (NES 1f2f2b3cf). R0 (iii) found that a2's SaveModel did not. That is why R1 patches the saved model offline to set GABA weight 1.
  - On a3, `BatchSetPrePostStrength` + `ModelSave` may be enough.
  - **Not tested here.** The offline patch in `r1.py` still works on version-1 files, since it uses the same receptor offset.
- **The neurite duplication is fixed** (NES 59d5b5d76). Grown models have about half the compartments, so compartment IDs differ from a2 models of the same seed. Neuron, receptor and contact counts are unchanged in the smoke test.
- **New LIFC validation** (NES 93fce04a6, d197f26ba). NES now refuses:
  - a fatigue cap or the ADP resource model without a recovery time;
  - AHP/ADP kernel rise or decay times ≤ 0, or rise equal to decay;
  - an adaptive-threshold recovery time ≤ 0 while that threshold changes per spike;
  - `NetmorphLIFCReceptor` with Velocity_mps ≤ 0.

  `nes_lib.Builder`'s values and R2's (FatigueThreshold 300, recovery 1000 ms) pass. The API smoke test built neurons and receptors through it without errors.
- **Client additions** (backward compatible):
  - `Simulation.SimulationUUID`;
  - `ModelSave(..., metadata=)`;
  - `Netmorph_Start/RunAndWait(..., metadata=, cell_types_from_regions=)`;
  - `Netmorph_Start` now returns `.get()` defaults instead of raising.

  NES adds stored-item metadata and Storage routes. `GetSpikeTimes` is unchanged: no change in `SimulationRPCInterface.cpp` touches spike times, and the smoke test reads `tSpike_ms` as before.

## 5. Our pushed NES fix branches are not in master; nothing of ours depends on them

| Branch on origin | Head | In master 8d24c16a3? |
|---|---|---|
| `feature/windowed-getspiketimes` (`SinceTime_ms`, `NeuronIDs` in GetSpikeTimes) | 5d91103a1 | no |
| `perf/gnorm-lookback` (g_norm lookback cap, about 2.4× faster RunFor, not bit-identical) | 54f0a65fb | no |
| `mr/windowed-getspiketimes`, `mr/gnorm-lookback` (rebased MR versions) | 3a1b087d7, 722198e1d | no |

**No runner depends on them:**
- No script outside `randal_dec15/mr_e/tests_mr.py` (the branch test harness) passes a window or neuron list to `GetSpikeTimes`. R2 and ampa_unitary call `GetSpikeTimes()` with no arguments.
- The "gnorm" hits in the Atlas c07/c10 files are their offline stand-in formulas, not NES calls.
- R0, R1 and R2 ran on plain master ba758ff6a, so a3 loses no speed they had.
- **What is missing on a3:** long closed-loop runs that poll spike times will still get the whole history on every call, and long RunFor calls do not get the g_norm speed-up.

## 6. Files

- `a3_stack/`: `env.sh`, `inst_a3.sh`, `nes_lib.py`, `tools/model_file.py`, `tools/model_delays.py`, `smoke/smoke.py`, `smoke/runs/{api,grow}_2026122*.json`, `smoke/compare_a2_a3.txt`, `smoke/tester_a3smoke_grow/`, `venv_requirements.txt` (BEC venv freeze; plus PythonClient 55dd018 with `--no-deps`), `logs/`.
- **Not committed:**
  - `venv/` and `src/pyclient-55dd018/` (upstream code at a known sha);
  - `inst/` (symlinks and logs).
- **Smoke outputs** (small; delete if not wanted): `/var/lib/BrainGenix/NES/johnjose/Models/a3smoke-api-20261220-092933`, `…/a3smoke-grow-20261220-092942`, `…/NetmorphOutput/68287684-3897-4b52-978c-03d5af32e112/`.
