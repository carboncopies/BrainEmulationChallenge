# c02 design values and predictions (step 7 → step 8), fixed before the first NES sim

Written 2026-12-12 ~08:40Z, after the offline design (`offline/`) and before any NES run. Complements `PREREG.md` (criteria, written 07:55Z). Departures from PREREG.md made at design time are listed in `DEVIATIONS.md` (D1–D4) and are all before the first sim.

## Design values (from the stand-in `offline/standin.py`, NES master rules copied; scans `nscan.py`, `gscan.py`, `dscan.py`, `nscan_lin.py`)
| item | value | why |
|---|---|---|
| detector cell | LIFC as pong_handwired except **R = 25 MΩ (g_L 40 nS), C 100 pF → τm 2.5 ms** | with τm 10 ms (pong cell) the coincidence window jumps from ±1.5 to ±6 ms between G 7 and 8 nS (knife edge) and noise widens it past Δt = 0; τm 2.5 ms gives null side ≤ 2 % of peak (D1) |
| Vreset, ResetMethod | −55 mV, Onset (as pong) | Vreset −70 halves the count but gives no better null-side margin |
| arm conductance G (R, L, S, R12) | **13.75 nS** AMPA, weight 1, rise 0.5 / decay 3 ms | noise-free firing edge for two arms arriving together is 13.25 nS; single-arm EPSP 11.8 mV (needs 20); single arm fires only from 27 nS |
| linear null G_N (N, N2) | **28 nS** | most linear of 28–40 nS in `nscan_lin.py`; single arm fires ~1.9 spikes per trial |
| delays | undelayed arm 1 ms; delayed arm 1 + 8 ms (R, N, N2-A), 1 + 12 ms (R12) | PREREG |
| background noise per detector cell | 4 forced Poisson sources × 100 Hz, 3 ms dead time, AMPA 2 nS each, delay 1 ms; independent per cell | blank count ≈ 0; stronger noise (100 Hz × 1.5 nS at τm 5) makes single arms nonzero but broadens tuning past the 10 % bar |
| dt | **0.1 ms** (RunFor Dt) | the stand-in uses 0.1 ms; 1 ms steps would quantise the 1 ms Δt grid. If NES rejects or is too slow at 0.1 ms, the smoke run decides (logged) |
| fatigue | FatigueThreshold 0 | PREREG |

## Network in NES (one network per seed, all builds side by side)
Inputs: 2 arm neurons (A, B) + 4 noise sources per detector cell. Detector cells: R, L, S, N, N2a, N2b, R12 = 7. Total 2 + 7 + 28 = 37 neurons, 7 × (2 or 1) arm receptors + 28 noise receptors. Inputs driven only by SetSpecificAPTimes; the noise spike times come from the same generator as the stand-in (seeded).

## Smoke run (sim 1) acceptance, before the full runs
50 trials of seed 1 (first 50 of the shuffled list) plus a 5-trial probe of each build at Δt = +8 and 0 and single arms. Accept if: input spikes arrive at the requested times (± dt); NES spike counts per (build, trial) agree with the stand-in run on the **same** noise and jitter in ≥ 90 % of trials, and the R peak condition fires. Otherwise one recalibration (G only), logged, +1 sim.

## Numeric predictions (stand-in on the same protocol, 3 seeds pooled; scored by `../c00_shared/fscore_curve.py` with `criteria.json`)
| id | prediction for NES | confidence |
|---|---|---|
| Q1 | R peak at Δt = +7 or +8, peak count 1.4–1.9 spikes per trial | 75 % |
| Q2 | R null side (Δt ≤ 0) ≤ 3 % of peak (stand-in 0.7 %) | 75 % |
| Q3 | C1 passes on all 3 seeds separately | 80 % |
| Q4 | rA, rB, blank ≤ 0.02 spikes per trial, so the linear prediction for R is ≈ 0 and C2a passes trivially (stated, not a strong test) | 85 % |
| Q5 | R12 peak at Δt = +11 to +13 | 75 % |
| Q6 | S peak at Δt ∈ [−1, +1], R_S(±2) ≥ 0.6 of peak | 80 % |
| Q7 | N (preregistered one-cell linear null) FAILS C4b (sublinear by ≥ 0.4 near Δt = +8, and/or > 0.25 elsewhere) → the overall PREREG verdict is FAIL on C4b | 70 % |
| Q8 | N2 (two-channel sum) passes the linear check |X| ≤ 0.25 and fails C2a | 85 % |
| Q9 | L mirror peak at −8, DSI ≥ 0.95 at ±8 | 80 % |
| Q10 | NES wall time per full run (1,350 trials, 162 s simulated, dt 0.1 ms) under 15 min | 50 % |

Overall prediction: C1, C2, C3(b), C4(a) PASS; C4(b) FAIL with the preregistered N; C4(b) PASS with N2 (deviation build). C4(c) discrimination: R PASS and S, N2 FAIL on C1/C2.
