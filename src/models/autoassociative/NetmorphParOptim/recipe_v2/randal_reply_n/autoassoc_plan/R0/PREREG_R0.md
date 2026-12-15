# PREREG R0: new-stack smoke test for the autoassoc plan (written before any R0 run)

Written 2026-12-15, before the first R0 run. Plan: `../AUTOASSOC_PLAN_2026-12-15.md` §5 R0, approved by John on 2026-12-15. PROTOCOL v2.0.1 step 0.

**Stack:** NES master ba758ff6a, API master 8c0cd092c, PythonClient main 8b3c6f8 (task tmxp2pwmfbg).
**Instance:** `randal_dec15/a2_stack/inst_a2.sh`, ports 8720–8724, NES pinned to cores 32–39 (8 cores; 48–55 belong to job #08). Default storage `/var/lib/BrainGenix/NES`. Shared Admonishing login (John switches later). The instance is stopped by an EXIT trap. Ports 8730+ are not used (another worker's AMPA check runs there).
**Model:** Randal's small XOR reservoir (`nesvbp-xor-res-sep-targets`, 35 cells, AMPA, NMDA and GABA receptors), grown fresh, LIFC.
**Script:** `r0.py`. Every check is judged from readback (GetConnectome and the saved model file), not from return codes.

## Checks, pass rules and predictions (from the NES master source)

| # | Check | PASS rule | Prediction |
|---|---|---|---|
| i | Per-pair or per-type GABA weight route that leaves NMDA alone, with readback | `BatchSetPrePostStrength(..., Neurotransmitter='GABA')` with Conductance = that pair's GABA g_peak_sum. GetConnectome must then show weight 1.000 (±1e-4) for **all** GABA groups, and every AMPA and NMDA group unchanged (±1e-4). Control: legacy `SetPrePostStrength` without NT on one excitatory pair zeroes that pair's NMDA (this documents the trap). | **PASS** (route from MR !268, in master as 0ce673cf3) |
| ii | Per-pair STDP block, or a prune route through the API | (a) There is a route that turns STDP off for one pair or receptor: **no** route (source: `SetSTDP` is global; grown receptors take their STDP method from the conversion). (b) Prune: per-type `SetPrePostStrength(pre, post, 0, 'AMPA')`, then STDP on with 10 pre→post pairings (pre at t, post at t+5 ms). The pruned pair's AMPA weight must stay 0. | **FAIL**: (a) no route; (b) the weight revives, because `STDP_Update` potentiates from 0 with a clamp to [0,1]. Prune holds only with STDP off. |
| iii | SaveModel keeps changed weights after a reload | After (i), `ModelSave`, then `ModelLoad` in a new simulation: GetConnectome GABA weights equal 1.000 (±1e-4). | **FAIL**: they come back as 0.2. Master's saver writes the base structs and does not include John's `fix/modelsave-edited-weights`. |
| iv | Grown delay reads back at about 1.1 ms | OnsetDelay_ms of every receptor in the saved grown model is in [1.099, 1.101]. | **PASS** (1.1 on all; A2 smoke had 4556/4556) |
| v | Conversion weight: still 0.2, or now a parameter? | Report as found: the W field of the saved grown model and the GetConnectome weights right after growth, plus the source line. | **Still 0.2, hard-coded** (`NetmorphManagerThread.cpp:510 R.Weight = 0.2;`); no Netmorph modelfile parameter |

**Workarounds measured where a check fails:**
- (iii): re-apply the batch after every load (time the call), and an offline patch of the W field in a copy of the saved model, then load it and read back.
- (ii): offline patch of the saved model for the pruned pair (W = 0 and STDP_Method = 0/NONE on its receptors), load, repeat the pairings, and the weight must stay 0. Also give the cost.

**Budget and stop rule:** 1 growth plus at most 3 loads/sims, about 0.5 h wall, below 1 core-h. Stop after 2 failed attempts at the growth and report BLOCKED.
**Cost log:** one row in `../COST_LOG.csv` (PROTOCOL cost-log format; the file is created by R0).
