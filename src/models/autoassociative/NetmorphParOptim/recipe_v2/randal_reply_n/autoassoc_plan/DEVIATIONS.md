# Autoassoc plan: decisions and deviations from the frozen PREREGs

Append-only. Each entry gives the date, who decided, what changed, and why.

## R1-0 (2026-12-15, John): run R1 now with D_IP 0.40, without waiting for Randal (option R1a)
- **Decision:** R1 grows H′ = H + Int→Pyr D_synmax 0.40 now. Randal has not yet confirmed that D_synmax may go above the old team maximum of 0.15. PREREG_R1 §0 leaves this decision to John.
- **Status label:** D_IP 0.40 (fallback 0.45) is **John's proposal, not approved**. Every result note says so.
- **Stated reason, for the profile (from `randal_dec15/LIT_RANDAL_DEC15.md` §2b and §3):**
  - Few converging interneurons: 14–17 per pyramid in the model, against 116–190 in tissue (Bezaire & Soltesz 2013, Table 23).
  - B-05 (84–140 nS, PV-basket perisomatic inhibition) can therefore only be reached with fewer, stronger sources. That means about 7 contacts per connected Int→Pyr pair, above the CA3 perisomatic 2–6 (Miles et al. 1996), but inside A-09's 2–12 (Buhl 1994; Bezaire & Soltesz 2013).
  - The share of pairs above 12 contacts (about 15–17 % predicted) is reported as the A-09 tail.
- **Recipe effect:** none beyond what PREREG_R1 specifies. The frozen PREREG is followed unchanged.

## R1-1 (2026-12-15, w3:p8): implementation details that PREREG_R1 left open; no change to the recipe or the scoring
- **Growth driver.**
  - H was grown by `gen_mt2_p1000.py` on the old stack, with the old PythonClient.
  - R1 sends Netmorph exactly the model text that H's generator sent for the same seed: `combo_h/grow/H<n>/design/sheets/effective/s0000.netmorph`. The one line `D_synmax.interneuron.pyramidal=0.15;` becomes `0.40;`.
  - The text is sent through the new PythonClient (8b3c6f8), with the same sim options as the generator: abstracted functional, precise spike times, STDP off, LIFC.
  - The three growths run at once on one NES instance (the generator used `-batchlimit 3` on one instance), not on 2 instances.
- **Completion check.** There is no generator `job.log` (no "Runs completed" line). The equivalent evidence is checked instead:
  - NetmorphStatus Done;
  - a non-empty `.synapses` file;
  - 146 neurons in both the connectome and the saved model;
  - the saved NES model present.
- **GABA weight 1** uses R0's results (`R0/runs/r0_20261215-115554.json`):
  - (i) the live route `BatchSetPrePostStrength(..., Neurotransmitter='GABA')` with Conductance = g_peak_sum works and leaves AMPA and NMDA unchanged. It is applied and read back.
  - (iii) `SaveModel` does **not** keep edited weights.
  - So the stored `H′n_w1` model is R0's workaround: an offline-patched copy of the saved grown model, with W = 1 on every GABA receptor. It is reloaded in NES and read back: all GABA groups at 1, AMPA and NMDA unchanged, g_peak unchanged.
  - The tester scores B-05 from that file.
- **Delay report.** The tester on main has no per-pathway delay report yet (Randal, Dec 15, B.7: "will get"). R1 computes it offline from the saved model: per pathway and transmitter, n and min / median / max OnsetDelay.
- **Instance.** Own instance on ports 8730–8734, cores 40–47, shared Admonishing login (John's own login is not set up yet), default storage `/var/lib/BrainGenix/NES`.
- **Prediction 6 reference.** H was grown on the old stack (NES dee7ee406 with the line fix). A Pyr→Pyr difference from H on the same seed can therefore come from the stack as well as from arbor reshuffling.

## R1-2 (2026-12-16, w3:p8): type-code bug in r1.py's live readback; fixed from the saved models, no regrowth
- **Bug.** `r1.py` decoded `GetConnectome` ConnectionTypes as 0-based (0 AMPA, 1 GABA, 2 NMDA). They are 1-based (1 AMPA, 2 GABA, 3 NMDA), as R0's `r0.py` already used; the saved-model file field NT is 0-based.
- **Effect in run 161104.**
  - The live route `BatchSetPrePostStrength(..., 'GABA')` was sent the AMPA pairs. NES refused them (StatusCode 2) and nothing changed.
  - The readbacks were mislabelled, so `w1_readback.ok` came out False and `r1_score.py` skipped every seed ("growth or w1 step not complete").
  - Not affected: the growths, the saved grown models, and the offline-patched `H′n_w1` files (W = 1 on every NT == 1 receptor; checked in the files).
- **Fix.** `r1.py` now uses the 1-based codes. The new `r1_verify.py` reloads each saved grown model, applies the live GABA route and reads it back. It then reloads each `H′n_w1` model and reads it back. All 3 seeds pass:
  - GABA groups all at 1;
  - AMPA, NMDA and g_peak unchanged;
  - file-to-connectome mapping equal.
  - Result: `R1/runs/r1v_20261215-161104.json`.
- **Scoring.** `r1_score.py` was re-run on `runs/r1_20261215-161104_fixed.json`. The skipped score is kept as `runs/score_20261215-161104_FAILED-typecodes.json`.
- **Budget.** No regrowth. The 3 growths count against the seed budget, and both reruns remain.
- **Login.** All R1 runs used the shared Admonishing login. On 2026-12-17 `run_r1.sh` and `run_r1_finish.sh` were switched to John's saved login with `a2_stack/tools/switch_login.py --apply`.
  - The tool skips `/autoassoc_plan/R1/`, because R1 was running when the tool was written. So it was applied to copies, and the copies were installed. Backups: `*.admonishing.bak`.
  - Not yet run under the new login.

## R1-3 (2026-12-17, w3:p8): prediction 6 miss on seed 3 comes from the new stack's arbors, not from D_IP
- On seeds 63121 and 63122, H′ morphology (A-03, A-05, A-06) is identical to H on the old stack.
- On seed 63123 it differs (A-03 50398 vs 49840 µm; A-05 12441 vs 12087 µm).
- So Pyr→Pyr p (−13 %) and spp (+9 %) shift away from H3 on that seed. A D_IP change cannot alter arbors, and it leaves PP p within 1 % on the other two seeds.
- This is recorded as a miss of prediction 6 (±5 %). R1-1 had already named this as a possible stack effect.

## O1-1 (2026-12-17, w3:p8): O-1 implementation choices (plan §1.4, §2, §5)
- **CAP-03 per network.** E_max = 2.45 × that network's B-05 mean from the R1 tester: Hp1 243.2, Hp2 240.6, Hp3 243.7 nS. The plan's "about 240 nS" is the rounded value. [John's proposal, not approved]
- **E_i.** Summed AMPA g_peak × weight 1 over Pyr→Pyr input pairs, self-pairs excluded. NMDA is reported.
- **I_i.** Summed GABA g_peak × saved weight (1) from interneurons. Its mean equals the tester's B-05 (checked).
- **CAP-03b removes whole pairs.** Removing a pair removes all its AMPA and NMDA receptors.
  - Lists are in `O1/cap03b/<net>_draw<d>.json`.
  - Seed rule: `RandomState(crc32('cap03b-<net>-draw<d>-cell<i>'))`.
- **Balanced tester copies are tester-only.** The removed pairs' receptors are deleted from a temporary file copy, because io_nes counts W = 0 receptors as contacts. The copies were removed after scoring.
- **Balanced NES copies** (R0 route: W 0 and STDP 0 on every AMPA/NMDA receptor of a removed pair) are made from the lists before each load (`o1.nes_balanced_copy`). They are not stored. One copy per network was written, checked (all W 0, all STDP 0, every other receptor unchanged) and removed.

## R2-1 (2026-12-17, w3:p8): R2 implementation choices that PREREG_R2 leaves open; no change to levels, definitions or predictions
- **Part A pilot (DYN-04 s_max):** the first 20 trials at ≥ 30 nS in H′1's random trial order, GABA off (the larger events), 3 s apart.
- **Part B pilot:** the first 3 of the 20 cues, 20 s apart, GABA off and on. s_max is the larger of the two.
- **Stop guard:** the pipeline stops for review if either spacing comes out above 30 s.
- **H′2 and H′3** use H′1's part A spacing.
- **Part B cue size:** ceil(0.75 × 30) = 23 cells. Subsets come from `RandomState(crc32('r2b-cue-<k>'))`.
- **Part B weights:** NMDA stays as built (0.2). The prereg sets only the AMPA weights.
- **Part A "every other Pyr→Pyr pair at weight 0"** is applied network-wide, as written. calib_g zeroed only the pairs into targets. Pyr→Int AMPA stays as converted (0.2), so the cue recruits interneurons only through those pairs.
- **Parallel simulations.** The ≤ 60-trial simulations run up to 7 at a time on one instance (cores 40–47) instead of one after another.
  - Each simulation reloads the saved model, as the prereg states, so the results do not depend on order.
  - The fatigue replay still runs over each protocol in chunk order. Each simulation's own maximum is also reported.
- **Fatigue replay:** counter +1 per spike, forced cue spikes included (recorded or not), −1 per 1000 ms linearly, floor 0. Invalid if the counter reaches 300 at any spike.
- **Login:** John's saved login (`~/.config/braingenix/credentials.json`, default entry). The R1 weight-1 models are loaded by name from the Admonishing folder (NES `FindExisting`).
- **R2-1a (2026-12-17, w3:p8): restart after an import failure.** The first launch (job jmxraafubgy) stopped after the pilots: `python -I` drops the script folder from `sys.path`, so `r2_plan.py` could not import `r2lib`. Fix: the two scripts that use `r2lib` (`r2_plan.py`, `r2_analyze.py`) now add their own folder to `sys.path`. The three pilot outputs were complete and are reused, not rerun. The planner is deterministic (plan hash checked), so specs, spacing and results are unaffected. The first log is kept as `R2/logs/run_r2_try1_importfail.log`.
- **R2-1b (2026-12-17, w3:p8): part B analysis bug, fixed by reanalysis.** `r2_analyze.part_B` built its spike list with cell ids taken straight from the run JSON's keys, which are strings. It then tested membership against integer lists (members, pyramids, interneurons), so nothing matched: event end 0 ms, 0 uncued firing, 0 interneuron spikes. Fix: cast the ids to int (also in `load_runs`, where only counts were used, so part A was unaffected). `r2_analyze.py` was rerun on the same raw outputs; no simulation was rerun. The bugged first output is kept as `R2/results_r2_try1_keybug.json`. Part A was not affected: `part_A` already uses integer keys. Its GABA on = off result was checked against the raw spikes (identical first-spike latencies in all 352 paired fired trials; no interneuron spike before any target spike).

## O2-E1 (2026-12-18, John, J1): post-hoc exploratory rerun of O-2 at R2's measured G_needed
- **Decision:** rerun the O-2 capacity sweep offline at G 13.72 nS (R2, H′1) and 14.7 nS (sensitivity), in place of the assumed 19/16 nS. Labelled **E (post hoc)** per PROTOCOL v2; `PREREG_O2.md` is not edited and its scored verdict stands.
- **Result:** no arm reaches P ≥ 2 (max capacity 1); 15/20 arms hold P = 1 at 13.72 nS, 12/20 at 14.7 nS (11 at 16, 6 at 19); H-cap trims give no second memory. Details: `o2/RESULTS_O2_GNEEDED.md`, `o2/DEVIATIONS.md` item 6.

## STACK-a3 (2026-12-20, John; done by w3:p4): stack a2 → a3 for every netmorph/NES script from 2026-12-20
- **Decision (John):** "get the latest stack on everything and do our experiments".
- **The new default stack, a3:**
  - NES 8d24c16a3 and API 8c0cd092c (the R1R arm-B builds);
  - PythonClient 55dd018;
  - realism tester BEC main dd5b9179 (tester tree fc5800cb).
- **Set in:** `randal_dec15/a3_stack/env.sh` and `rt_dir.py`.
- **Details:** `randal_dec15/a3_stack/REPORT.md`.
- **Runs before 2026-12-20 used a2** (NES ba758ff6a, PythonClient 8b3c6f8, the tester copies of Dec 15): R0, R1, O-1, R2 and O-2. Their results stay as they are. Frozen PREREGs are not edited.
- **R1R is the exception:** it names its own stacks (arm A on a2, arm B on a3) and is not affected.
- **What changes for new runs, so that comparisons to a2 results are not mistaken for effects:**
  - Saved models are file version 1. Our runners now read both versions (`a3_stack/tools/model_file.py`), with identical results on a2 files.
  - Grown models no longer duplicate neurites: about half the compartments; neuron and receptor counts are unchanged in the smoke test.
  - STDP pairing defaults to "Nearest" (a2: "Legacy"). Pass `SetSTDP(True, _Mode="Legacy")` to compare with R0.
  - ModelSave keeps edited receptor weights. R1's offline GABA-weight patch may be unnecessary; not yet tested.
  - Smoke test: delays and latencies are identical to a2 (1.1 ms for all 4,556 grown receptors).
- **Not in master:** our NES branches windowed GetSpikeTimes and gnorm-lookback. No runner depends on them.
- **R1R-1 (2026-12-20, w3:p8): arm A failed the identity gate; arm B run anyway on the latest (a3) stack.**
  - **Gate result:** `r1r_compare.py gateA` exit 5 on 3/3 seeds. The pair tables and the Netmorph `.synapses` files differ from R1.
  - **Diagnosis:** offline, on the saved files; see `R1R/R1R_RESULTS.md` §3.
    - With the pointer-valued Netmorph labels masked, the soma positions are identical on all 3 seeds.
    - Hp1: identical topology, with last-digit coordinate differences amplified chaotically, up to 79–121 µm.
    - Hp2 and Hp3: whole-arbor divergence from the second root node on.
    - Arbors fall into families per seed: arm A's Hp3 shares the old-stack H3 family (grown under Admonishing on the old stack); R1's Hp2 shares the H2 family.
    - So the account or storage path does not explain it: Netmorph growth inside NES is not reproducible from the seed. This is run-to-run nondeterminism at floating-point level, amplified by growth; its source (concurrent growths in one NES, or pointer-ordered containers) is not isolated.
    - Harmless for the scores: 0 verdict flips. Every difference is within seed-to-seed spread.
  - **Decision (hub, for John's "latest stack for everything"; arm B is the new baseline):** PREREG_R1R §5 stop rule overridden. Arm B runs with the frozen scripts on the a3 stack, via the new wrapper `R1R/run_r1r_B.sh` (sha256 14409efcca961d3802d4457b4cd6cbd3e2d6db4b2631254dad8f02c38eecb804).
    - Stack: NES 8d24c16a3, API 8c0cd092c, PythonClient 55dd018, tester dd5b9179; ports 8740–8744, cores 48–55, John's login.
    - Predictions B-1 and B-2 (identity with arm A) can no longer be tested. They are scored as "not testable (nondeterministic growth)", and arm B is compared with arm A statistically. B-3, B-4, B-5 (verdicts only) and D stay as preregistered.
  - Prediction R-4 missed: the default-type run still evaluates the pyramidal/interneuron gates, because the profile maps excitatory/inhibitory onto them.
- **R1R-2 (2026-12-20, w3:p8): scoring of B-5's value sub-clause, and the label mask.**
  - **B-5 values:** B-5 assumed that arm B regrows arm A's network, so its value sub-clause ("lengths move < 2 %; B-05, A-08 and A-09 unchanged") is scored only on the seed where B and A share a network family (Hp3), not on all three. On Hp1 and Hp2, B is in a different family from A, so value comparisons there measure family switches, not the stack. The verdict clause (no flips) is scored on all seeds, as preregistered.
  - **Stack effect yardstick:** "stack effect vs nondeterminism" is not in the prereg; it was asked for afterwards by the hub. It is judged against the same-stack, same-family spread (A vs R1, Hp1). This is post hoc, with n = 1 yardstick pair.
  - **Label mask:** for the family comparison, the Netmorph label mask was widened from `\b14\d{13}\b` (R1R-1) to `\b1[34]\d{13}\b`, because the a3 run's addresses start with 139…. The R1R-1 conclusions are unchanged.

## O2-E2 (2026-12-30, index check): citation typo in RESULTS_O2.md; no result affected
- `o2/RESULTS_O2.md` line 3 cited PREREG_O2's sha as 2735328adc78, which is PREREG_R1's sha.
- Correct: 74592f83c69c. `PREREG_O2.sha` and `FROZEN_O2.sha256` already gave this value and match the file (sha256 recomputed 2026-12-30).
- Fixed in line 3, with an erratum line at the end of RESULTS_O2.md. Citation typo, no result affected.

## STACK-a4 (2026-12-30, John; done by w3:p4): stack a3 → a4 for every netmorph/NES script from 2026-12-30; our autoassoc recipes grow with Netmorph compat rules by default
- **Decision (John):** "lets test on new stack". The default is compat, for continuity; the new Netmorph defaults are used only when asked for explicitly.
- **The new default stack, a4** (no newer upstream commits at the fetch on 2026-12-30):
  - NES eef6f1819 (1.12.0), with Netmorph submodule 2bba628;
  - API 7f0133a44;
  - PythonClient 1989c65 (1.6.0);
  - realism tester BEC main 0a70345c.
  - Built by w3:p4 in `wt/nes-master-a4`, `wt/api-master-a4`, `wt/pyclient-main-a4`, `wt/bec-main-a4`. The a3 builds are kept (`wt/*-master-r1r`, `a3_stack/inst_a3.sh`).
- **Set in:**
  - `randal_dec15/a4_stack/env.sh` (with `BGX_NETMORPH_RULES=compat`), `rt_dir.py` (now reads a4's env.sh) and `bgx_meta.py` (metadata on unless BGX_STACK names another stack).
  - Runner defaults: R0, R1, R1-verify, R1-score, R2 and ampa_unitary point at a4_stack (nes_lib, tools, venv); the R1, R2 and ampa_unitary inst scripts point at the a4 binaries.
  - R0 and R1 pass their recipe text through `a4_stack/netmorph_rules.py`.
- **Details:** `randal_dec15/a4_stack/REPORT.md` (sections "Smoke growths" and "Default").
- **Runs before 2026-12-30 used a3 or a2.** Their results stay as they are, and frozen PREREGs are not edited. R1R names its own stacks and is not affected.
- **Netmorph rules (new):**
  - `compat` (the default) adds `netmorph_compat=2026.11;`. On the a3 smoke recipe this grows the identical network to a3 (380/380 pairs, three growths).
  - `BGX_NETMORPH_RULES=newdefaults` drops the compat line and also removes `neurite_diameter_model=rall`, so that path_distance diameters and fibre avoidance apply.
  - Keeping rall without compat is not offered: in the smoke test it gave +60% contacts from rall fibres up to 10 µm, under the surface rule.
  - `asis` leaves the text unchanged. It is used automatically when `BGX_STACK=a3`.
  - The recipe file R1 writes (`R1/models/*.netmorph`) is the text actually grown, compat line included.
- **What changes for new runs, so that comparisons with a3 results are not mistaken for effects:**
  - Cylinder radius is now half the Netmorph fibre diameter (NES conversion fix; it can't be turned off). Contacts and receptors are unchanged with compat, but realism-tester geometry measures (volume, density) change.
  - Netmorph growth is about 3.7× faster.
  - Stored items get metadata: batch, sample, tags `[john, autoassoc, stack-a4, compat|newdefaults]`.
  - Growth nondeterminism (R1R-1) is not shown to be fixed. The 35-cell smoke recipe was identical in 3 of 3 growths, but the 146-cell H recipes grown 3 at a time may still differ. Compare those statistically, as R1R arm B did.
- **Realism tester dd5b9179 → 0a70345c:** only adds `stored_item.py` (testing an item on an NES server), server install scripts and a test refactor; the scoring code (`rt/`) and the profiles are unchanged. Results on the a3 smoke Netmorph folder and on R1RB-Hp1_w1 are identical apart from run time and profile path. 39/39 unit tests pass.
- **Instance folders:** every R1, R2 and ampa_unitary `inst/` made before 2026-12-30 links the a2 binaries. `start` now refuses it with a message (mv inst inst_a2, then make). `P=` and `CPUS=` override the port and cores (default 8730 and 40–47).
- **R1A4-1 (2026-12-30, w3:p8): both determinism tests always run (hub, from p5's upstream audit).**
  - **Background:** Randal's partial determinism fix in Netmorph 1cedafd (attractors iterated in creation order) is in a4. His determinism.md says Netmorph inside NES is not checked, and R1R drifted with 3 concurrent growths in one NES.
  - **Change:** PREREG_R1A4 §3 step 5 ran the sequential rounds only if r1 ≠ r2. Now s1 and s2 (one growth at a time, each round on a fresh NES) always run after r1 and r2 (3 concurrent growths, each round on a fresh NES).
    - Comparisons: `det r1 r2` (concurrent twice), `det s1 s2` (each seed grown alone twice) and `det r1 s1`. Each masks the pointer labels and compares all 8 Netmorph files, the pair tables, the receptor digests and the cylinders.
  - **Scoring:** D-1 is unchanged. D-2 (55 %) was conditional on D-1 failing. It is now also reported when D-1 holds, but it scores only under its original condition. The sequential result is reported on its own line.
  - **Frozen file:** `run_r1a4.sh` sha256 4dd8d91c… → fde282ac… (`R1A4/FROZEN_R1A4.sha256`; the first freeze is kept as `FROZEN_R1A4_v1.sha256`). Nothing else changed, and no growth had run.
  - **Budget:** about 3 core-h more (E); the 15 core-h stop stays.
  - **Ports and cores** (p4, stack-a4-default, ba1ffee7): P=8740 (8740–8744), CPUS=48–55, in `R1A4/ports.env`.

## ND-0 (2026-12-30, John): new-defaults arm on stack a4, preregistered as PREREG_ND
- **Decision:** John chose to test on a4 (Randal's NES eef6f1819) and to run a new-defaults arm, separate from p8's compat reruns. Our R1 cell set (128 Pyr + 18 Int, seeds 63121–63123) is grown with Netmorph's 2026-12 defaults (surface D_synmax, path_distance, avoid_fibres) plus Randal's hexagonal wrap-around patch (BEC 0d675abf; `attraction_wraparound=In` set explicitly, since it is off by default).
- **Status label:** the arm's D_synmax scan (Int→Pyr 0.1–0.4; Pyr→Pyr 1.0/0.3/0.1 added because 1.0 may break A-08), selection rules, hub metrics and verdicts are **John's proposal, not approved**. Pyr→Int and Int→Int 0.2 follow Randal's recipe (f7018bd0); that is not his approval of this arm.
- **Recipe effect:** a new baseline; nothing here is compared as if it were the center-line networks. R1/R2/O-2 results are unchanged. Frozen: `ND/FROZEN_ND.sha256`.

## ND-1 (2026-12-30, w: newdefaults-arm): POSTHOC distinct-pattern capacity next to the frozen O-2 capacity
- **Found:** on the ND networks the frozen `o2lib.capacity` reaches 2–5 (grown untrimmed: 3/0/2 at 13.72 nS, 3/0/3 at 14.7). But every stored pattern in those runs is the same 64-cell set (union 64, pattern Jaccard 0.97–1.0). Recruitment from any cue seed runs away to the 64-cell cap. `elib.pair_distinct` passes it, because it requires engram overlap ≤ pattern overlap + 0.05 and not that the patterns differ. It never arose in O-2, whose maximum capacity was 1.
- **Handling:** the frozen §5 verdict is reported as scored ("yes (E)"). Next to it, a POSTHOC distinct capacity (greedy, pairwise pattern Jaccard < 0.5, the n_attr threshold) gives a maximum of 1 in all 180 jobs, so the key question reads "no". Prediction scores are given frozen (Brier 0.231) and, separately, with the POSTHOC reading (0.189). PREREG_ND and o2lib are unchanged. Label: John's proposal, not approved.
- **Consequence:** any later capacity claim needs a pattern-distinctness condition in its prereg.

## ND-2 (2026-12-30): selection used the repeat growth's values for IP 0.1 / PP 1.0
- `nd_select` keyed its rows by D, so the repeat growth (B-05 80.7 nS, Pyr→Pyr spp 10.22) replaced the primary one (89.2, 13.48) for IP 0.1 / PP 1.0. Neither choice changes: IP\* = 0.2 (109 nS, closest to 112) and PP 1.0 fails A-08 either way. Prediction 4a is scored on the primary growth (89.2 → ✘); the repeat's value is noted.
- Growth on NES with avoid_fibres is not repeatable: 10 growths of seed 63121 gave 8 distinct node sets. So the phase-1 arms differ in growth, not only in detection (§2.2's premise failed; P2 and P3 were scored ✘ as predicted at 40 %).

## R1A4-2 (2026-12-30, w3:p8): R2A4 setup, and the R1A4 budget overrun
- **Budget (§5):** R1A4 took 1.515 h wall (22:26:30–23:57:24 PST). The upper bound is 8 cores × wall = 12.1 core-h, against about 6 planned (3 for r1 + r2 + scoring, plus 3 from R1A4-1).
  - The sequential rounds cost more than expected: s1 31.6 min, s2 30.0 min, against 12.4 / 12.5 min for r1 / r2.
  - With R2A4 (R2 took 5.6 core-h) the projection is about 17.7 core-h, over the 15 core-h stop.
  - R2A4 runs because the hub asked for it after seeing the R1A4 result (follow-up of 2026-12-30). It is not a §5 decision of mine. The overrun is reported in the report and in COST_LOG.
- **R2A4 scripts** (PREREG_R1A4 §6): R2's six scripts at ba1ffee7 were copied to `R2A4/` under their own names. The diff against R2 (committed with the freeze) changes only these:
  - `r2lib.py` R1RUN → `R1A4/r1/runs/r1a4_r1_20261229-222644.json` (networks `R1A4r1-Hp{1,2,3}_w1-20261229-222644`);
  - `inst_r2.sh` folder → `R2A4/inst`, with `P=${P:?}` and `CPUS=${CPUS:?}`;
  - `run_r2.sh`:
    - folder → `R2A4`, ports and cores from `../R1A4/ports.env` (8740 / 48–55), frozen file → `R2A4/FROZEN_R2A4.sha256`;
    - the a4 stack is pinned (env.sh plus the three worktree sha checks of PREREG_R1A4 §2);
    - **one step added:** `r2_plan.py pilot` now runs inside the job. R2 ran it by hand before its job. The planner code is unchanged.
- **Dry check (before the freeze, output kept in scratch only):** the pilot planner on the a4 networks gives:
  - plan A hash c7278d3ef1f21a47: 20 eligible targets, targets [21, 39, 56, 58, 71, 78, 88, 117], 504 trials, 0 draw failures;
  - plan B hash ef3b158a710cde20: seed cell 58, K = 30.
  - The job re-derives both itself.

## R1A4-3 (2026-12-31, w3:p8): R2A4 scoring notes and a post-hoc timing check
- **R2-6 (PREREG_R1A4 §6, "fewer uncued members fire with GABA on"):** scored on the median share of uncued members firing, the statistic the analyzer reports and R2 used for P9. It is 43 % on and 43 % off, a tie, so it is scored a miss. The means (42.9 against 43.6 %) are reported next to it.
- **PREREG_R2 P1–P9:** the copied analyzer re-scores them unchanged. They are reported for comparison only. R2A4's frozen predictions are R2-1 to R2-7.
- **POSTHOC:** `R2A4/posthoc/onoff_timing.py` pairs every part A trial between the GABA on and off arms (target first-spike latency, interneuron spikes before the target). It ran on R2 and on R2A4 to explain why on − off = 0, and it changes no frozen result. It reproduces R2_RESULTS' validity figures for R2: 352 paired fired trials, latency difference 0.0 ms, 0 interneuron spikes before the target.
- **Budget:** R2A4 took 50.4 min wall (6.7 core-h upper bound; NES CPU time 5.8 core-h). R1A4 + R2A4 come to 18.8 core-h against PREREG_R1A4 §5's 15. R2A4 ran on the hub's instruction (R1A4-2).

## HCAP-0 (2026-12-30, John approved option (a)): distinct-pattern capacity rule and H-cap on ND, preregistered as PREREG_HCAP
- **Decision (John):** fix the O-2 capacity rule so a memory counts only if its stored pattern has Jaccard < 0.5 with every stored pattern (ND-1 threshold). Rerun the O-2 and ND sets as a regression check, and test H-cap offline on the ND networks at 13.72 and 14.7 nS.
- **Implementation:** `HCAP/hcaplib.py`; o2lib and elib are not edited. Rule D is the primary rule. Rule D2 (seed disjointness dropped) was added by me after the feasibility diagnosis and is secondary.
- **Labels:** cap arms and values, D2, verdict rules and predictions are **John's proposal, not approved**. Feasibility runs (6 seed-1 jobs) are disclosed in PREREG_HCAP §6. Frozen: `HCAP/FROZEN_HCAP.sha256`, PREREG sha 4b2d115c9f9b.

## HCAP-1 (2026-12-30, hub asked for a diagnosis): run restarted with one BLAS thread per worker
- **Problem:** job jmyaa9u9ag0 completed 26 of 732 jobs in 3,144 s, about 24 h for the full run against an estimate of 50–70 min. Cause, measured:
  - numpy's OpenBLAS (scipy-openblas 0.3.28) starts 8 threads per process inside the 8-core taskset;
  - 8 Pool workers × 8 threads = 64 spinning threads on cores 56–63;
  - every thread of a worker had burned 500–600 CPU-seconds;
  - nothing else ran on 56–63, and the H-cap jobs were already ordered first.
  - The smoke runs used a single process, which is why they took 21–42 s per job.
- **Change:** the job was stopped (own PIDs; exit 143; 26 results in memory only, discarded). It was relaunched with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` in the job command.
- **Unchanged:** no frozen file (FROZEN_HCAP.sha256 still checks), the arms, the job order (hcap, then reg_nd, then reg_o2), 8 workers, cores 56–63.
- **Effect on results:** none expected. The same code and seeds run; only the BLAS thread count changes. The first attempt's log is kept as `HCAP/logs/run_hcap_attempt1.log`.

## SEQ-1 (2026-12-30, w3:p8): sequential growth made the standard (John approved option (c)); repeatability check
- **Decision (John, via the hub):** one Netmorph growth at a time per NES instance is the default. Concurrent growth is opt-in only, through `--concurrent-growth` or `BGX_GROWTH_ORDER=concurrent`. It logs a NONDETERMINISTIC warning and adds the metadata tag `nondeterministic` and `parameters.growth_order`. Basis: R1A4 concurrent 0/3 identical, sequential 3/3.
- **Code:**
  - New: `randal_dec15/a4_stack/growth_order.py`, with a per-port lock and an offline self-check.
  - Changed: `bgx_meta.py` writes `growth_order` only when a launcher used `growth_order.choose()`, so other launchers' metadata is unchanged.
  - Converted to the default: `R1/r1.py` (it grew 3 at once; the original R1 run of Dec 15 was concurrent). `R0/r0.py`, `a4_stack/smoke/grow.py` and `smoke/default_check.py` each make one growth; they now take the per-port lock.
  - **Not edited:** the frozen launchers `R1R/r1r.py`, `R1A4/r1a4.py` and `ND/nd_grow.py`. Their sha files would no longer match. `r1a4.py` already requires an explicit order. `rt_dir.py` has no growth code.
- **Repeatability check (`SEQ/`, not preregistered: a tooling check, not an experiment):** `run_seq.sh` grew `R1A4/s1/models/Hp1.netmorph` twice in a row on one fresh NES (ports 8740–8744, cores 48–55), as job jmyaa5ux7o3.
  - Copy 1 = copy 2 = R1A4 s1 Hp1 (4769 pairs, 23483 receptors, all Netmorph files identical with labels masked). rc 0, `all_identical` True.
  - Output: `SEQ/runs/seq_Hp1_20261230-071914_compare.json`.
- **First attempt failed (job jmyaa4qete5, about 15 s, nothing grown):** `run_seq.sh`'s sha loop used `set --`, which replaced the script's arguments, so `seq_repeat.py` got a commit hash as the copy count. Also, `seq_compare.py` crashed when it had no run file.
  - Fixed: the arguments are saved first, the sha loop uses `read -r`, and the compare step skips cleanly (exit 0) when there is no run file.
  - Logs are in `SEQ/logs/failed_argv/`.
- **Metadata label error in the kept run:** `seq_repeat.py` took the first `randomseed=` of the recipe (20240628, line 393) as `sample`. Netmorph uses the last one, 63121 (line 520). The two saved SEQ models therefore carry `sample` 20240628 in their metadata.
  - The growth itself was unaffected: the recipe text is unchanged and its output is identical to R1A4 s1.
  - Fixed for future runs (the last assignment is used). The two stored items were not rewritten.

## HCAP-2 (2026-12-30): analysis notes, no change to the frozen rules
- `analyze_hcap.py` was written after the run, as PREREG_HCAP §9 says. It applies §5 and §7 only.
- Scoring convention: a prediction at p = 0.5 counts as "predicted yes" (only P5 is affected; outcome ✘). Brier 0.125 does not depend on this.
- POSTHOC, reported only: the job-by-job comparison of the regression with the frozen O-2 and ND runs, the count of single jobs with capacity ≥ 2, and the rejection-reason totals.
