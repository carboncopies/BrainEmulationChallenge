# R0: new-stack smoke test, scored against PREREG_R0 (2026-12-15)

**Run:** job jmxp4fvei9n (w3:p5), 2026-12-15 11:55-11:59 PST, exit 0.
- Scored afterwards by w3:p4 from the stored outputs. No new NES run was needed: no check was ambiguous.
- **Stack:** NES master ba758ff6a, API master 8c0cd092c, PythonClient 8b3c6f8. Own instance `inst_a2.sh` on ports 8720-8724, NES on cores 32-39, stopped by its EXIT trap. Shared Admonishing login.
- **Prereg:** `PREREG_R0.md`, sha256 9ea1bdc78446, committed 077aeee2 before the run and unchanged since.
- **Results:** `runs/r0_20261215-115554.json`. **Log:** `logs/run_r0.log`. **Script:** `r0.py`. The runner `run_r0.sh` holds the shared password and is not committed.
- **Model:** Randal's XOR reservoir, grown fresh: 35 cells; 4,556 receptors in 579 (pre, post, type) groups; AMPA 1,399, GABA 2,139, NMDA 1,018.
- **Method:** every verdict comes from readback (GetConnectome and the saved model file). The file-to-connectome mapping was exact (579/579 keys, 0 unmapped) for both the grown and the patched model.

## Scorecard

| # | check | prediction | result | verdict | prediction |
|---|---|---|---|---|---|
| i | GABA weight per type, NMDA left alone | PASS | all 104 GABA groups at w = 1.000; every AMPA/NMDA group unchanged | **PASS** | hit |
| ii | per-pair STDP block, or a prune route | FAIL (no route; pruned pair revives) | no per-pair route; pruned AMPA 0 → 0.096 after 10 pairings | **FAIL** | hit |
| iii | SaveModel keeps edited weights | FAIL (back to 0.2) | saved file W = 0.2 on all 4,556; after reload GABA = 0.2 | **FAIL** | hit |
| iv | grown delay ≈ 1.1 ms | PASS | OnsetDelay 1.1 ms on 4,556/4,556 (all three types) | **PASS** | hit |
| v | conversion weight | still 0.2, hard-coded | W = 0.2 on all 4,556 in the file and all 579 groups after growth | **still 0.2** (report) | hit |

All 5 predictions hit.

## Evidence per check

**(i) PASS.** The route is `Simulation/BatchSetPrePostStrength` with `Neurotransmitter="GABA"` and Conductance = that pair's GABA g_peak_sum, which gives weight 1. One batch for 104 pairs took 0.01 s.
- GetConnectome afterwards: GABA min = max = 1.0 over 104 groups. AMPA (276) and NMDA (199) were unchanged.
- **Per-type AMPA on pair 0→3:** AMPA set to 0.4; its NMDA stayed 0.19999997 → 0.19999997.
- **Control, legacy call without NT on pair 0→1:** NMDA 0.2 → **0.0**. This documents the trap: always pass `Neurotransmitter`.

**(ii) FAIL.**
- (a) No route turns STDP off for one pair or receptor:
  - `Simulation/SetSTDP` sets one global flag (`Sim->STDP = DoSTDP`, SimulationRPCInterface.cpp:573-591);
  - each receptor's `STDP_Method` is fixed at conversion (file: AMPA 1 = Hebbian on all 1,399; GABA and NMDA 0 = none) and no route edits it.
- (b) The API "prune", `SetPrePostStrength(5, 7, 0, 'AMPA')`, gives w = 0.0. Then 10 pairings (pre at t, post at t+5 ms, 50 ms apart) with STDP on gave:
  - **pruned pair 0.0 → 0.0960**;
  - control pair 8→7: 0.2 → 0.2960.
  - The increase is the same (+0.0960) on both pairs. `STDP_Update` (Neuron.cpp:162-188) adds a weight-independent dw and clamps to [0, 1], so a zero weight is potentiated like any other.

**(iii) FAIL.** After (i), `ModelSave` (0.37 s) wrote GABA W = 0.2 on all 2,139 GABA receptors, and AMPA/NMDA W = 0.2 too. After `ModelLoad` in a new simulation (1.0 s), GetConnectome shows GABA 0.2 on all 104 groups.
- The saver writes the receptors' build-time weight, not edited ones. Master does not have the `fix/modelsave-edited-weights` change.
- Not tested, but inferred from the same code path: STDP-learned weights are also not saved. An encode → save → recall sequence loses the learned weights.

**(iv) PASS.** OnsetDelay_ms = 1.1 (float32 1.10000002) on all 4,556 receptors (AMPA, GABA and NMDA). The delay-units fix (73e61cfa8) is in this master.

**(v) Still 0.2.** W = 0.2 on all 4,556 receptors in the saved grown model, and on all 579 groups right after growth (float32 spread 0.19999954-0.20000014).
- The source line is `NetmorphManagerThread.cpp:510 R.Weight = 0.2;` and no modelfile parameter reaches it.
- The stored JSON labels this "CHANGED: [0.20000000298]". That is a float32 comparison artifact in `r0.py:112` (`wv == {0.2}`). The value is 0.2 as predicted.

## Workarounds measured for the FAILs, and their cost

**(iii) SaveModel drops edited weights.**
1. **Re-apply after every load:** one `BatchSetPrePostStrength` (104 GABA pairs) took **0.01 s** and gave all GABA w = 1 after reload. It must be repeated after every `ModelLoad`. It is free at this size and scales with the pair count; the A2 batch call is a single request.
2. **Offline patch of a saved-model copy:** W = 1 on all 2,139 GABA receptors, then load. Cost:
   - **0.52 s patch** (59 MB file);
   - plus the load (1.0 s);
   - plus one extra 59 MB model in storage.

   Readback: GABA 1.0 on all 104 groups, everything else unchanged. This patch is declared as a model-file edit, and it must be redone after every `ModelSave` of that network.

**(ii) No STDP block, and the API prune is reversible.**
1. **Offline patch of a saved-model copy (measured, works):** W = 0 and `STDP_Method` = 0 (NONE) on the pruned pair's receptors (pair 5→7 has 1 AMPA receptor record; the patch was applied to a copy of the grown model).
   - After load, the pruned pair is 0.0. After the same 10 pairings it is **still 0.0**; the control still goes 0.2 → 0.296, so STDP was active.
   - Cost: **0.52 s** patch (the same pass as the GABA patch) + 1.0 s load + one model copy.
   - Because of (iii), the patch is lost on any later `ModelSave`, and it has to be reapplied to every saved model before loading.
2. **Not measured; options only:**
   - **Re-zero through the API after each STDP period:** 0.01 s per batch. But the pair conducts with w > 0 inside the period, about +0.0096 per pre-before-post pairing at these STDP settings, so it is not a block.
   - **Global STDP off:** the prune holds, but no learning anywhere. It is usable only for recall phases.

## What the (ii) failure means for CAP-03b (prune vs weight 0)

- **Is there an API prune route? No.**
  - The NES master routes that change connectivity are `SetPrePostStrength`, `BatchSetPrePostStrength` and `SetAllStrength`. They set a weight, which can be 0, per (pre, post, type) group; that is a weight-0 "soft prune".
  - `DeleteResidentByID` deletes a whole simulation.
  - No route removes a receptor or synapse, and none sets `STDP_Method` per receptor.
- **So the plan's preferred route (§CAP-03b: "prune through the API, if the new master has a route") is not available.** Weight 0 through the API is not enough while STDP is on: the plan's own line 151 is now measured (0 → 0.096 in 10 pairings).
- **The usable route is the plan's fallback, done offline on a saved-model copy.** R0 measured one form of it: W = 0 plus STDP_Method = NONE on the removed pairs, which holds under STDP. The plan's literal fallback, deleting the receptor records, was **not** tested. Deleting records would change the file's record counts and layout; what else that requires was not checked. Zeroing in place keeps the layout and was verified 579/579. I recommend the in-place form unless the per-group `g_norm` scan cost matters (with 35 cells it does not).
- **Constraint from (iii):** a model-file patch does not survive `ModelSave`, and learned weights don't either. So CAP-03b must be applied as the last step before every load. Encoding results must be carried by our own readback (GetConnectome → file patch), not by `ModelSave`, until the NES saver keeps weights.
- **Longer term:** two possible NES MRs:
  - a per-receptor or per-pair STDP-method route, or a true prune route;
  - the `fix/modelsave-edited-weights` saver change.

  Either would remove the offline step (Randal Dec 15, A2: propose as MRs against current NES).

## Output paths

- **Netmorph output:** `/var/lib/BrainGenix/NES/Admonishing/NetmorphOutput/90f23f3c-9137-43f7-bcaa-bcc4ae837106/`
- **Grown model:** `/var/lib/BrainGenix/NES/Admonishing/Models/r0-grown-20261215-115554` (59 MB)
- **After (i), saved:** `/var/lib/BrainGenix/NES/Admonishing/Models/r0-w1-20261215-115554` (shows the (iii) loss)
- **Patched copy** (GABA W 1, pair 5→7 W 0 + STDP none): `/var/lib/BrainGenix/NES/Admonishing/Models/r0-patched-20261215-115554`

## Cost

1 growth (227 s), 3 simulations (grown plus 2 loads), 248 s wall, NES CPU 518 s + API 3 s = **0.145 core-h**. This is within the budget of 0.5 h wall and < 1 core-h. There is a row in `../COST_LOG.csv`.
