# c03 design values and predictions (stage 2), fixed before the first NES sim

- **Written:** 2026-12-12 15:36Z, after the offline step 7 and before any NES sim.
- **Pinned files (sha256 prefix):**
  - `design.json` 6d0dbff18c8e;
  - `protocol.py` 607cabc9c523;
  - `criteria.json` cdcbb109353c;
  - `../c00_shared/fscore_curve.py` 131b086d6bc8 (the c03 stats `rate_each_le`, `count_each_le`, `ratio_le` and `dsi_cond` were added; earlier stats are unchanged);
  - `fscore.py` 1bf7afe93f4b (untouched).
- **Deviation:** D1 (veto-centred builds) is in `DEVIATIONS.md`. It was written at the same time as this file, before any sim.

## Design values (`design.json`; stand-in `offline/standin.py` copies the NES master rules, extended to GABA and own reversal per receptor)

| value | chosen | how (scan) |
|---|---|---|
| cell | c02 detector cell, R 25 MΩ, C 100 pF (τm 2.5 ms) | inherited, unchanged |
| G_E (A → output, AMPA, onset 1 ms) | 28 nS | `scan1.py`: one spike from 27 nS (noise-free), bursts from 33 nS. With noise, A-only gives 1.8 spikes. |
| G_IN (arm → IN, AMPA, onset 1 ms) | 30 nS | 1 spike on every flash, latency 2.96 ms after the arm spike |
| E_GABA | −75 mV | `scan2.py` (−70/−75/−80): the veto depends little on E_GABA at G_I ≥ 40. −75 keeps a visible somatic IPSP for C6. |
| G_I (IN → output, GABA rise 0.5 / decay 10 ms) | 40 nS | `scan2/3`: band suppression saturates from about 40 nS |
| G_mod (Vh) | 15 nS | PREREG rule (null-band rate about 0.5): stand-in rates 0.43–0.62 on [−10, −7] |
| dI8 (V, Vh, ARR) | 6.0 ms | D_eff = 2.96 + 6.0 − 1 = 7.96 ms (PREREG definition) |
| dI12 (V12) | 10.0 ms | D_eff 11.96 ms |
| dIc (Vc, ARRc; D1) | 3.0 ms | D1 rule: the largest stamped delay (1 ms steps) with stand-in max rate ≤ 0.05 on [−10, −7] (`scan4.py`) |
| dI12c (V12c; D1, held out) | 7.0 ms | dIc + 4 |
| noise | 4 × 100 Hz × 2 nS per output cell, 3 ms dead time | as c02 |

**Network per seed:**
- 55 neurons: 3 arms, 2 interneurons, 10 output cells, 40 noise sources.
- Receptors: 2 IN drives, 10 AMPA excitations, 9 GABA and 40 noise.
- Trials: 1,500 per seed, 180 s simulated at dt 0.1 ms.

## Smoke sim acceptance (sim 1, seed 1, first 60 trials)
- At least 90 % per-(build, trial) count agreement with `offline/pred` seed 1.
- IN_B and IN_C fire exactly one spike per flash of their arm.
- If either fails: one recalibration, logged as a deviation (+1 sim).

## Predictions (stand-in on the full protocol, 3 seeds pooled, scored with `criteria.json`; files in `offline/pred/`)

| # | prediction | conf. |
|---|---|---|
| P1 | **V fails C1(b) and C1(c) at the fast edge of the band.** Pooled rel(−7) ≈ 0.20, rate(−8) ≈ 0.19 and rate(−7) ≈ 0.30. C1(a) and C1(e) pass. | 75 % |
| P2 | V DSI(±8) ≈ 0.81: passes pooled. Fails on at least one seed (stand-in seed 2). | 55 % |
| P3 | V12 fails its band at −11 (rate ≈ 0.30); C3 "moved" passes (rel(−8) ≈ 0.83) | 75 % |
| P4 | ARR: C4(a) null/pref ≈ 0.08, passes pooled (fails on stand-in seed 3); C4(b) arr_null_int / A ≈ 1.0, passes | 55 % (a), 85 % (b) |
| P5 | E0 fails C1(b) (rel ≈ 0.97). Vh fails C1(c) (rates 0.4–0.65) and also C1(b) (rel 0.2–0.4). Discrimination C5(c) holds. | 85 % |
| P6 | **D1: Vc passes all of C1** (band rates ≈ 0, DSI ≈ 1.0); V12c passes its band; **V12c fails "moved"** (rel(−8) ≈ 0.26) | 75 % |
| P7 | D1: ARRc passes C4(a) (ratio ≈ 0) and C4(b) (≈ 0.97) | 80 % |
| P8 | Speed edges (veto set, ±1 ms): V [−18, −8]; Vc [−14, −5]; V12 [−20, −12]; V12c [−19, −10]. Every set is contiguous. Low-speed failure appears inside the grid for V and Vc. | 60 % |
| P9 | C6 Vm (noise off): IPSP amplitude −2.24 mV, the same for V, V12, Vc and V12c within 5 %; 10–90 % rise 2.1 ms, the same within 0.1 ms; latency 9.4 / 13.4 / 6.4 / 10.4 ms, so V12 − V = 4.0 ± 0.1 ms. That is the point-neuron signature. | 85 % |
| P10 | NES vs stand-in count agreement ≥ 95 % per seed | 80 % |
| P11 | NES wall time per full seed ≤ 20 min | 60 % |
| P12 | **Overall: preregistered verdict FAIL** (C1b, C1c, C3 band). **D1 verdict FAIL on C3 "moved" only.** | 70 % |

**What P12 would mean:**
- With input jitter σ = 1 ms, a GABA decay of 10 ms and a 4 ms delay shift, two preregistered requirements cannot both hold:
  - a robust veto across the preregistered band, which includes Δt = −7;
  - a held-out veto that clears Δt = −8.
- The veto's fast edge has a transition width of about 3 ms, and the veto band is about 10 ms wide.
- This is a criteria-feasibility finding. It is for the protocol feedback; it is not a reason to retune after seeing NES data.

## Sims
| sim | what |
|---|---|
| 1 | smoke |
| 2 | Vm (C6) |
| 3–5 | full seeds 1–3 |

The cap is 10, and a recalibration would be +1. `run_all.sh` starts and stops the instance itself (`trap … EXIT`).
