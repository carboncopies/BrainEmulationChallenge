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
