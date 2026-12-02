# Short-term synaptic depression (STD) in a local NES copy

Date: 2026-11-25.
- Preregistration: `PREREGISTRATION_std.md` (written before any simulation).
- Deviations: `DEVIATIONS.md` (S1–S3; none changes data or criteria).
- Patch: `nes-std-local.diff`.
- Tables: `results_tables.md`; per-run scores: `results.json`.

## Bottom line
1. **STD works and is optional.**
   - OFF is bit-identical: the MR !268 V0 replay gives 512/512 spikes with Δt 0. The stored P2 BASE run gives 247/247 identical spikes. STD on with U = 0 is also identical.
   - A single presynaptic cell at 20 Hz with U 0.4 / τ_rec 300 ms depresses exactly as the formula says: EPSP ratios within 2.3% for spikes 2–10, probes within 0.7%.
2. **On the compliant designs (BASE = stored E16.5 + boost, CASC), STD changes nothing that matters**, at all 18 grid points.
   - 75% completion stays 6/6 (BASE) and 5/6 (CASC). 50% stays 0/6.
   - Events already end in about 7–9 ms OFF, and still do.
   - Reason: each member fires about once per event and events are 9 s apart. Every first spike is undepressed (x ≈ 1), so STD has nothing to act on. Spike times shift by at most 0.95 ms, and 0–3 cells change spike count.
3. **On E20 (ρ 20.4, which completes from 50% but reverberates about 330 ms OFF), STD supplies the missing termination.**
   - U 0.2: still reverberates (about 200–240 ms).
   - U 0.4: 75% and 50% complete-and-end in 5–6/6 (one or two events overrun at τ 200/800).
   - U 0.6: every completing event ends by 23 ms, with 75% 6/6, 50% 5–6/6, no non-member spikes, and single-cell and unrelated cues silent.

   **It still does not PASS:** one 25% cue recruits one cell (boosted cell 28, a single spike, ends at 6 ms). This is identical OFF and ON; STD cannot change it, because a first spike at rest is undepressed (lean_proof condition (b): STD does not move the recruitment window). **E20 is also outside the input cap** (5 members above 49.5 nS, max 68.2 nS), so it is not a compliant design either way.
4. **So: STD + a ρ≈20 design is the first NES configuration with a 50% window that ends fast.** The remaining gaps are weight-design problems: one recruit at 25%, and the input cap. They are not STD problems. U matters; τ_rec 200–800 ms hardly does. This agrees with the reduced model (`nc_study/res_M1.json`: E20 + STD passes for U ≥ 0.4; BASE/CASC never reach 50%).

## The code (branch `nes-std-local`, local only)
- **Git:** worktree `/home/johnjose/BrainGenix/wt/nes-std-local`, commit 9613ef5df on top of `nes-receptor-strength` @0ce673cf3 (MR !268). The repo has no remote; the reviewed branches nes-receptor-strength / MR !268 and NetmorphCMake MR !7 were not touched.
- **Build:** `/home/johnjose/BrainGenix/wt/nes-std-build`, a full copy of `wt/nes-linefix`. That is the build used for the experiments: receptor-strength patch + NetMorph line-379 fix. I chose it because the git branch alone lacks the line-379 fix in its NetMorph submodule.
  - The 8 changed files were copied in and are identical to the commit (`cmp`).
  - Build: `make -j16`, rc 0, 4 min.
  - `wt/nes-linefix` and its binary were not changed.
- **Model:**
  - per presynaptic LIFC neuron: resource x (starts at 1);
  - at each spike: the release factor x is stored with the spike, then x <- x(1-U); between spikes x recovers toward 1 with τ_rec (applied lazily at the next spike);
  - conductance = the old kernel sum with each spike's kernel multiplied by its release factor, so the effective weight is w·x_k. The per-pair cap `min(g_peak_sum, ...)` is unchanged.
  - Memory: 2 floats per neuron plus 1 float per spike.

| file | change |
|---|---|
| `Structs/Simulation.h` | `STD` (false), `STD_U` (0.4), `STD_TauRec_ms` (300), `STD_ReceptorMask` (1 = AMPA; bit 1<<type) |
| `LIFCompartmental/LIFCNeuron.h/.cpp` | per-neuron `STD_x`, `STD_t_last_ms`, `STD_Release` (aligned with `TAct_ms`; padded with 1.0 if STD is switched on after spikes); update in `spike()` only when `Sim.STD` |
| `Structs/Receptor.h/.cpp` | `g_norm_released(...)`: `g_norm` with per-spike factors (same history cut-off) |
| `Structs/Neuron.cpp` | `LIFCReceptorData::Update_Conductance`: if STD is on and the receptor type is in the mask, use `g_norm_released`; otherwise the old lines run unchanged |
| `RPC/SimulationRPCInterface.h/.cpp` | route `Simulation/SetSTD` |

**Setting it (per simulation, before RunFor):**
```json
{"Simulation/SetSTD": {"SimulationID": 0, "DoSTD": true, "U": 0.4, "TauRec_ms": 300.0, "Receptors": ["AMPA"]}}
```
- `U`, `TauRec_ms` and `Receptors` are optional: they keep the current values (defaults 0.4, 300, `["AMPA"]`). Add `"NMDA"` or `"GABA"` to depress those too.
- Invalid values (U outside [0,1], τ ≤ 0, NaN, unknown type) change nothing and return status 2.
- The response echoes the settings, and the NES log gets a line.

**Client:** the Python client checks its route list against the server, so it needs `'Simulation/SetSTD'` added to `_KNOWN_ROUTES`. My scripts do this at runtime (DEVIATIONS S1). A real merge needs that one-line client change plus a `SetSTD(...)` helper.

**NetMorph:** no change is needed. STD is a simulator setting sent over RPC; nothing travels through the model file. ModelSave does not store it, so set it on every new simulation.

## Tests

**1. OFF unchanged** (`verify_off.jsonl`):

| test | reference | result |
|---|---|---|
| V0 replay, no SetSTD | `gaba_vm/raw_V0_api_x1_c1.5.json` (pre-patch) | 512/512, Δt 0, identical |
| V0 replay, STD on, U 0 | same | 512/512, Δt 0, identical |
| P2 BASE s66666, no SetSTD | `math_tests/rawP2_P2_BASE_s66666.json` | 247/247, identical |

**2. Single cell** (`sc_run.py`, `sc_summary.txt`, `runs/sc_*.json`, Vm in `runs/sc_*_vm.npz`):
- Setup: pre cell 15 of s66666, with its 3 strongest pyramidal targets (65, 64, 28) set to AMPA 3.0 nS and NMDA 0. 10 spikes at 20 Hz, then probes 0.5, 1 and 3 s after the burst. Only cell 15 spiked.

| spike | 1 | 2 | 3 | 4 | 5 | 10 | probe +0.5 s | +1 s | +3 s |
|---|---|---|---|---|---|---|---|---|---|
| OFF EPSP / first | 1 | 0.989 | 0.989 | 0.989 | 0.989 | 0.989 | 1.000 | 1.001 | 1.000 |
| ON measured | 1 | 0.662 | 0.494 | 0.408 | 0.365 | 0.321 | 0.853 | 0.912 | 1.000 |
| ON predicted x_n | 1 | 0.661 | 0.489 | 0.402 | 0.358 | 0.314 | 0.847 | 0.907 | 0.999 |

First EPSP 5.10 mV in both runs.

**3. Assembly grid:** s66666 A17, M2025 cue set (6 × 75%, 6 × 50%, 6 × 25%, 4 single, 4 unrelated, 1 full), 9 s spacing, r 1.0, GABA x1, STD on AMPA. The runner is `math_tests/p2_run.py`, unchanged, through `std_run.py`. "ce" = complete AND no pyramidal spike 100–450 ms.

| design | U | τ_rec 200 | τ_rec 500 | τ_rec 800 |
|---|---|---|---|---|
| BASE (OFF: 75% 6/6, 50% 0/6, last ≤ 8.7 ms) | 0.2 / 0.4 / 0.6 | same as OFF | same as OFF | same as OFF |
| CASC (OFF: 5/6, 0/6, last ≤ 11.6 ms) | 0.2 / 0.4 / 0.6 | same as OFF (last ≤ 9.3) | same | same |
| E20 (OFF: 75% ce 0/6, 50% ce 0/6, events about 330 ms, 13/27 non-member events) | 0.2 | 0/6, 0/6, ~240 ms | 0/6, 0/6, ~206 ms | 0/6, 0/6, ~196 ms |
| | 0.4 | 75% ce 5/6, 50% ce 5/6, median 64 ms, 2 overrun | **6/6, 6/6, ≤ 99 ms** | 5/6, 6/6, 1 overrun |
| | 0.6 | **6/6, 6/6, ≤ 20 ms, 0 non-member** | 6/6, 5/6, ≤ 21 ms | 6/6, 5/6, ≤ 23 ms |

- In every E20 run, 25% recruits 1/6 (cell 28, one spike), so no PASS. Single-cell recruits 0/4 and unrelated 0/4 everywhere.
- E20 at U ≥ 0.4 with τ_rec 500 and at U 0.6 meets every criterion except that one 25% recruit.
- Non-member spikes: none at U 0.6; 13/27 events have them at U ≤ 0.4.

### Predictions, scored

| # | prediction | outcome |
|---|---|---|
| P1 | OFF replay V0 512/512; BASE identical; U 0 identical | right, right, right |
| P2 | ON ratios within ±10%; 1 s probe ≥ 0.9; OFF flat within ±5% | right (2.3%), right (0.912), right (0.989) |
| P3 | BASE/CASC: 75% = OFF; 50% 0/6; ends ≤ 100 ms; silence kept | right on all four, all 18 points |
| P4 | PASS for BASE/CASC at some point (5%) | did not happen |
| P5 | E20: all ends ≤ 100 ms at U ≥ 0.4 / at U 0.2; 75% ≥ 5/6 and 50% ≥ 3/6 at U ≥ 0.4; 25% silent; PASS ≥ 1 | partly (U 0.6 and U 0.4/τ500 yes; 0.4/200 and 0.4/800 overran); U 0.2 no, as expected; yes; yes; **no** (1/6, as OFF); **no** |
| P6 | U matters more than τ_rec | right |
| P7 | no compliant design passes | right |

## Resources
- **Instances:** 2 own instances (k0 API 8400 / NES 8402, k1 8410 / 8412), at most 3 sims each. Our NES CPU was about 8–9 cores; peak NES RSS was 5.3 GB, so no restart was needed.
- **Runs:** 32 simulations (27 grid + 3 replays + 2 single-cell). Each P2 sim took 22–26 min wall. The grid took 2 h.
- **Cleanup:** all 32 simulations were deleted (32 "deleted … StatusCode 0" lines) and both instances are stopped.
- **Not touched:** main NES 3156209 / API 1972355 and shared 2768884/2769516 were not used and are still running.

## Next steps (for John's decision; not run)
1. Lower cell 28's input from the cue in E20, or re-run the C3 design for ρ about 20 under the 49.5 nS input cap. Then E20 + STD (U about 0.5, τ about 300–500) could be tested for a compliant PASS. About 2–4 sims.
2. Held-out cue sets (the PASS candidates were seen on one cue set, 6 per class), and s77777.
3. Depress NMDA too (`"Receptors": ["AMPA", "NMDA"]`). Undepressed NMDA is a likely reason U 0.4 still overruns.
4. Verify CA3 U / τ_rec values. Literature (`nc_study/lit_nc.md`): only the recovery timescale is verified (Debanne 1996, < ~5 s); U values are unverified.

## Files

| file | purpose |
|---|---|
| `std_run.py` | wrapper: redirects outputs, adds the route, sends SetSTD after every SetSTDP |
| `sc_run.py` | single-cell test |
| `grid_queue.py` | 27-sim queue (≤ 3 per instance, RSS restart rule) |
| `analyze_std.py` | scoring |
| `compare_spikes.py` | exact spike comparison |
| `make_inst.sh`, `inst.sh` | instances |
| `logs/`, `queue.log`, `queue_aborted.log` | logs |
| `runs/` | raw JSON per run |
