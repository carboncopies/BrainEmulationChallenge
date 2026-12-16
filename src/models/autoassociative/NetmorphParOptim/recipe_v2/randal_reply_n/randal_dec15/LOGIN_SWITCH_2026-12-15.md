# Login switch: John's own login on the new stack (task login-switch, 2026-12-15)

John completed steps 1–4 of REPORT.md §5. `~/.config/braingenix/credentials.json` exists (mode 600): one entry, `localhost:8720`, user johnjose, marked as default. The password was never printed or copied.

## 1. Smoke test with the saved login (no BRAINGENIX_USER/BRAINGENIX_PASSWORD set)

Instance `inst_a2.sh` (ports 8720–8724, NES on cores 32–39), started and then stopped again.

- **Login:** the client reports `Logging in as johnjose (from ~/.config/braingenix/credentials.json (entry for localhost:8720))`.
- **API distances:** `smoke.py 8720 api` gave the same result as with Admonishing. Saved OnsetDelay 1.1 / 0.25 / 4.0 / 0.25 ms (100 µm @ 1 m/s + 1 ms, 1000 µm @ 4, 2000 µm @ 0.5, 0 µm + 0.25). Spike latency equals that of the stamped twin each time.
  Model: **`/var/lib/BrainGenix/NES/johnjose/Models/a2smoke-api-20261215-232717`**
- **Small grow:** `smoke.py 8720 grow` (XOR reservoir). All 4,556 receptors have an OnsetDelay of 1.1 ms.
  Netmorph output: **`/var/lib/BrainGenix/NES/johnjose/NetmorphOutput/b85e907c-d1ab-41a2-bac7-6931a220f20f/`**
  Model: **`/var/lib/BrainGenix/NES/johnjose/Models/a2smoke-grow-20261215-232728`**
- Logs: `logs/smoke_api_johnjose.log`, `logs/smoke_grow_johnjose.log`. Results: `smoke/runs/api_20261215-232717.json`, `smoke/runs/grow_20261215-232728.json`.

## 2. Files switched

**Already on the saved login before today, unchanged:** `a2_stack/smoke/nes_lib.py`. Its `connect()` calls `NES.Client.Credentials.Fill` with PythonClient main 8b3c6f8. It is the login path for everything new-stack: R0 `r0.py`, R1 `r1.py`, ampa_unitary `run_au.py` and the smoke tests. All the remaining Admonishing logins in scope were in the shell wrappers, which exported the shared login as environment variables.

**Switched** with `tools/switch_login.py --apply` (`.admonishing.bak` kept next to each file):

| File | Change |
|---|---|
| `recipe_v2/randal_reply_n/autoassoc_plan/R0/run_r0.sh` | Removed the inline `BRAINGENIX_USER=Admonishing BRAINGENIX_PASSWORD=… ` prefix. Added a note that the scored R0 run (11:55) used Admonishing. |
| `randal_dec15/ampa_unitary/run_all.sh` | Removed `export BRAINGENIX_USER=Admonishing` and the `export BRAINGENIX_PASSWORD=$(sed … c09_ffi/nes_lib.py)` line, which read the shared password out of an atlas script. Replaced with a comment naming the saved login. ampa_unitary is finished, and its PREREG hash covers only PREREG.md, standin.py and prereg_predictions.json, so the hash check still passes. |
| `wt/bec-autoassoc/…/recipe_v2/randal_reply_n/randal_dec15/ampa_unitary/run_all.sh` | Same change; identical to the cos copy. |

**MANUAL fixes:** these three were shell `export`/inline-env logins, which the first version of the tool only listed for manual work. I added exact-match rules for them to `switch_login.py` instead of hand-editing three copies, so future switches handle them automatically. I also added two guards: the tool refuses `autoassoc_plan/R1/` (running), and the `NES` import check now applies only to `.py` files. After that, no MANUAL lines remained in the scope.

**Checked, no change needed:**
- `recipe_v2` libraries imported by the autoassoc tooling: engram_j, design_i, faster_path/B_hybrid, and the realism tester (on main, in `wt/bec-autoassoc/src/components/realism_tester`). None of them logs in. `faster_path/B_hybrid/val.py` names `…/linefix-instance/out/Admonishing/NetmorphOutput` as an offline data path (old-stack growths that exist only there), not a login.
- `a2_stack/tools/classify_logins.py` and `switch_login.py` mention Admonishing only as a search pattern.
- In `wt/bec-autoassoc`, the upstream models' `vbpcommon.py` / `nes_loop.py` `SetLogin` fall back to Admonishing only when no saved login exists. With John's file present, a client that has `Credentials` uses it automatically. Note: `wt/bec-autoassoc/PythonClient` is not initialized (an empty submodule), so those models need `wt/pyclient-main-a2` on their path.

## 3. End-to-end check on the new stack

`autoassoc_plan/R0/run_r0.sh`, run with no login in the environment (log `R0/logs/run_r0_login_switch.log`). It starts its own instance, grows the XOR net, runs the 5 R0 checks and the workarounds, then stops the instance through its trap.

- rc 0, 279 s. Client: `Logging in as johnjose`.
- All output under johnjose: NetmorphOutput `88508a66-10a4-40af-8580-a517541bca9b/` and Models `r0-grown-20261215-233324`, `r0-w1-20261215-233324`, `r0-patched-20261215-233324`. The patched copy was written by the script into johnjose's Models folder and loaded from there.
- Results identical to the scored R0 run: (i) PASS, (ii) FAIL, (iii) FAIL, (iv) PASS, (v) conversion weight 0.2. The workarounds pass. Results file: `R0/runs/r0_20261215-233324.json`. (`r0.py` prints "v CHANGED: [0.20000000298…]" because it compares a float32 value to 0.2; the value is still the hard-coded 0.2, as R0_SMOKE.md states.)

**Cross-user loads work.** NES `LoadModel` looks first in the caller's folder, then in every user's folder under `/var/lib/BrainGenix/NES` (`Util/StoragePaths.cpp FindExisting`). So johnjose can load models saved under Admonishing by name, for example R1's grown H′ models for R2. A model of the same name under johnjose takes precedence.

## 4. What still uses Admonishing, and why

- **`autoassoc_plan/R1/run_r1.sh` and `run_r1_finish.sh` (new stack). Not touched: R1 is running** (`run_r1_finish.sh` started at 23:29 and is scoring, task autoassoc-R1, w3:p8). Its models and Netmorph output are under `/var/lib/BrainGenix/NES/Admonishing/`. Switch them once R1 has finished: `switch_login.py --apply` handles both files after the R1 entry is removed from `PROTECT`. R2 can load R1's models under johnjose (see above).
- **Old stack (Admonishing must stay).** The old API binary (`wt/linefix-instance/api`) reads only `Source/Core/Config/users.json` from the repository and does not know johnjose. Every script that starts or targets an old-stack instance therefore has to keep the shared login. From `john_login_files.txt` (156 files):
  - atlas circuits c01–c12 `nes_lib.py` / `run_nes.py` (13 files, plus copies in `wt/bec-atlas` and `wt/bec-autoassoc/src/models/atlas_pilots/c02,c03`). c08 and c12 are also excluded by instruction.
  - `recipe_v2/**` simulation scripts (`dyn*.py`, `run_sim.py`, `unit_ref.py`, `nesfarm*.py`), `recipe/recipelib.py`, `fable_loop/**`, `randal_next_week/probe/nes_lib.py`, and the delay probe `atlas_pilots/nes_probes/netmorph_delay_units/nes_lib.py` (its v/1000 workaround is wrong on the new stack anyway).
  - `cos/netmorph_work/bec/src/**` (45), `wt/bec-netmorph/src/models/**` (30), `wt/bec-dpend` / `bec-pong` (5): `BG_API_Setup(user='Admonishing'…)` and `quickstart('Admonishing',…)` wrappers on old PythonClient copies without `Credentials`.
  - `wt/nes-std-build` and `wt/nes-linefix` `Benchmarking/Renderer` (14): old NES builds' own benchmark scripts.
- **Upstream code, not John's:** `wt/bec-autoassoc` `Challenge/SubmissionConverter/*`, `src/components/pyBrainGenixClient/SimpleTest.py` and `src/models/e0_bs/prototyping/*` (Randal and Thomas). A change there would be an MR, not a local edit.

When an old-stack script moves to the new stack, run `switch_login.py` on it (dry run first) and point its instance at `inst_a2.sh`-style default storage.
