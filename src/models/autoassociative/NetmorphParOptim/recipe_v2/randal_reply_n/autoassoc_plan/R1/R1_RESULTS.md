# R1 results (PREREG_R1.md, frozen 21c9cda9): H′ = H + D_IP 0.40, seeds 63121–63123

**D1 verdict: GO.** B-05 is in band (84–140 nS) on 3/3 seeds and all A gates pass. Next steps: O-1 and R2. No 0.45 fallback.

D_IP 0.40 is **John's proposal, not approved** (DEVIATIONS R1-0).

**Run conditions:**
- New stack (NES ba758ff6a), own instance on ports 8730–8734, cores 40–47.
- Shared Admonishing login, default storage.
- Tester on main (`e9ac3221`): static gates from the Netmorph output; B-05 from the weight-1 model.

| | Hp1 (63121) | Hp2 (63122) | Hp3 (63123) | band / prediction |
|---|---|---|---|---|
| **B-05 mean, nS** (tester, w1) | **99.2** | **98.2** | **99.4** | 84–140; scan 99.8 / 98.7 / 94.8 ±10 % |
| B-05 p10 / median / min, nS | 33.9 / 86.0 / 13.6 | 36.6 / 90.0 / 13.6 | 39.8 / 88.4 / 20.0 | p10 28–48 |
| pyramids with B-05 ≥ 84 nS | 52 % | 55 % | 52 % | (E) |
| A-01 interneuron share | 0.123 PASS | 0.123 PASS | 0.123 PASS | 0.07–0.125 |
| A-03 int axon, µm | 54260 PASS | 52153 PASS | 50398 PASS | 21000–59000 |
| A-05 pyr dendrite, µm | 11597 PASS | 12059 PASS | 12441 PASS | 9300–15800 |
| A-06 int dendrite, µm | 8589 PASS | 8988 PASS | 8692 PASS | 7000–11000 |
| A-08 spp P→P / P→I | 1.72 / 1.96 PASS | 1.83 / 2.77 PASS | 1.76 / 2.85 PASS | 0.75–2.5 / 0.75–3.75 |
| A-09 Int→Pyr contacts per pair, mean | 7.34 | 7.27 | 7.35 | 6.5–8.0 |
| A-09 median / p90 / max | 6 / 15 / 33 | 6 / 15 / 39 | 6 / 15 / 43 | REPORT |
| **A-09 tail: share of pairs >12** | **16.5 %** | **16.6 %** | **17.0 %** | 10–22 % |
| Int→Pyr p | 0.939 | 0.938 | 0.940 | 0.92–0.96 |
| Pyr→Pyr p (H on old stack) | 0.118 (0.117) | 0.137 (0.136) | 0.122 (**0.141**) | ±5 % of H |
| Pyr→Pyr spp (H) | 1.72 (1.71) | 1.83 (1.81) | 1.76 (**1.61**) | ±5 % of H |
| Exc load at w1, nS: median / p99 / max | 4.9 / 250 / 361 | 5.4 / 318 / 450 | 5.9 / 352 / 552 | REPORT |
| cells > 240 nS AMPA at w1 | 2 | 4 | 2 | REPORT |
| Delays (min = max), all pathways and transmitters | 1.1 ms | 1.1 ms | 1.1 ms | 1.0 + 100 µm / 1 m/s |

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | 3 growths without a rerun | **HIT.** Growth wall 22 min. |
| 2 | B-05 mean 84–140 on 3/3, each within ±10 % of the scan | **HIT.** Largest deviation +4.9 % (Hp3). |
| 3 | B-05 p10 28–48 | **HIT** (33.9–39.8). |
| 4 | Int→Pyr p 0.92–0.96; A-09 mean 6.5–8.0; share >12 10–22 % | **HIT.** |
| 5 | A-01, A-03, A-05, A-06, A-08 pass on 3/3 | **HIT.** |
| 6 | Pyr→Pyr p and spp within ±5 % of H | **MISS on Hp3** (p −13 %, spp +9 %); Hp1 and Hp2 within 1 %. |
| 7 | Wall ≤ 1 h | **HIT.** 22 min growth plus 2 min scoring. Excludes the 2-min type-code fix (DEVIATIONS R1-2). |

**Why prediction 6 missed on Hp3:** seed 63123 grows different arbors on the new stack (A-03 and A-05 differ from H3). Seeds 63121 and 63122 are identical. D_IP cannot change arbors (DEVIATIONS R1-3).

## What to watch (no gate here)
- B-05 is met on the mean, but about half the pyramids sit below 84 nS (p10 34–40, min 14–20). Per-cell inhibition is uneven, as the scan predicted.
- At weight 1, a few pyramids carry 360–550 nS of AMPA; 2–4 cells per seed are above 240 nS. This is relevant to the AMPA weight choice (ampa-unitary-I: weight 0.2 matches the 0.66 mV unitary EPSP).
- There is no gate at weight 1.

## Files
- **NES models**, under `/var/lib/BrainGenix/NES/Admonishing/Models/`:
  - `Hp{1,2,3}-grown-20261215-161104`: as grown, weight 0.2.
  - `Hp{1,2,3}_w1-20261215-161104`: GABA weight 1, offline patch, reload verified.
- **Netmorph output**, under `/var/lib/BrainGenix/NES/Admonishing/NetmorphOutput/`:
  - Hp1: `750b036e-16fa-44ef-88be-2930f30baa63`
  - Hp2: `653306c6-2156-4595-8355-6fb72f829829`
  - Hp3: `6699edaf-e9f6-489e-97a8-4eadd77b9b54`
- **Run records:** `runs/r1_20261215-161104.json` (growth), `runs/r1v_20261215-161104.json` (verify), `runs/score_20261215-161104.json` (scores).
- **Tester output:** `tester/Hp*_{netmorph,w1}/`.
