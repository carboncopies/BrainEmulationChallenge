# c03 Barlow–Levick detector (point-neuron surrogate): scorecard (PROTOCOL step 9)

- **Scorer:** `../c00_shared/fscore_curve.py` (sha256 prefix 131b086d6bc8) on `fscore.py` (1bf7afe93f4b), with `criteria.json` (cdcbb109353c), `design.json` (6d0dbff18c8e) and `protocol.py` (607cabc9c523). All hashes were re-checked after the runs and match the pins in PREREG_design.md.
- **Window and scope:** one fixed window [15, 105] ms; 3 seeds; 90 trials per Δt when pooled.
- **Where the numbers are:**
  - pooled: `runs/score_pooled/score.{json,md}`;
  - per seed: `runs/score_s{1,2,3}/`;
  - speed regimes: `runs/speed.json`;
  - Vm: `analysis/vm_nes.json`;
  - raw data: `runs/full_s{1,2,3}/`.
- **To rerun:** `python3 ../c00_shared/fscore_curve.py runs/pairs.json - criteria.json OUT`.
- **Order:**

  | file or event | time |
  |---|---|
  | PREREG.md | 15:22:03Z |
  | criteria.json | 15:31:28Z |
  | PREREG_design.md and DEVIATIONS.md | 15:35:45Z |
  | first sim output (smoke) | 15:36:42Z |
  | full runs | 15:37–16:30Z |

## Preregistered gates: builds V, V12, ARR, E0, Vh

| # | criterion | pooled value | pooled verdict | per seed s1 / s2 / s3 |
|---|---|---|---|---|
| C1a | R_pref ≥ 0.5; mean pref ≥ 0.8·rA | 1.90; 1.86 vs 1.87 | PASS | PASS ×3 |
| C1b | r ≤ 0.10·R_pref on Δt ∈ [−10, −7] | rel 0 / 0.02 / **0.11** / **0.19** | **FAIL** | FAIL ×3 (−7: 0.24 / 0.13 / 0.19) |
| C1c | rate ≤ 0.10 on [−10, −7] | 0 / 0.03 / **0.20** / **0.29** | **FAIL** | FAIL ×3 |
| C1d | DSI(±8) ≥ 0.8 | 0.804 | PASS | 0.836 / **0.767** / 0.810 |
| C1e | rB, blank ≤ 0.05 | 0, 0 | PASS | PASS ×3 |
| C1f | (b)–(d) per seed | see C1b, C1c and C1d | **FAIL** | |
| C3 band | V12: r ≤ 0.10·R_pref and rate ≤ 0.10 on [−14, −11] | rel 0.17 and rate 0.31 at −11; rate 0.13 at −12 | **FAIL** | FAIL ×3 |
| C3 moved | V12: rel(−8) ≥ 0.5 | 0.84 | PASS | 0.80 / 0.78 / 0.88 |
| C4a | arr_null ≤ 0.10·arr_pref | 0.29 / 3.74 = 0.077 | PASS | 0.080 / 0.036 / **0.115** |
| C4b | arr_null_int ≥ 0.8·ARR(A) | 1.93 vs 1.86 (1.04) | PASS | PASS ×3 |
| C4c (report) | arr_pref / ARR(A); arr_pref_int / ARR(A) | 2.02; 0.99 | report | |
| C5a | E0 fails C1b (rel ≥ 0.8) | rel 0.95–0.99; E0 null/rA 1.01 | PASS (E0 fails as required) | PASS ×3 |
| C5b | Vh fails C1c | rates 0.43–0.62 | PASS (Vh fails as required) | PASS ×3 |
| C5b (report) | does Vh still meet C1b? | rel 0.22–0.40, so no | report | |
| C5c | the same scorer gives V PASS on C1b–d and E0, Vh FAIL | V itself fails C1b and C1c | **FAIL** (V half) | |

**Preregistered verdict: FAIL.** The failing criteria are C1b, C1c, C1f, the C3 band and C5c's V half. Every failure is at the fast edge of the band: Δt −8 and −7 for V, and −12 and −11 for V12. The interior of each band is fully vetoed (rate 0 at −10 and from −14 to −13). The pre-registered "Overall" requires C1, C3, C4(a, b) and C5(a–c), so the surrogate does not pass as preregistered.

C4a has no per-seed rule in PREREG (only C1f is per-seed), so the pooled PASS stands. Seed 3, at 0.115, is reported here.

## Deviation D1 gates: veto-centred builds Vc, V12c, ARRc (fixed before any sim)

| # | criterion | pooled | verdict | per seed |
|---|---|---|---|---|
| D1 C1a | Vc pref unvetoed | 1.88 vs 1.86 | PASS | PASS ×3 |
| D1 C1b | Vc band rel | 0 / 0 / 0 / 0 | PASS | PASS ×3 |
| D1 C1c | Vc band rate | 0 / 0 / 0 / 0 | PASS | PASS ×3 |
| D1 C1d | Vc DSI(±8) | 1.00 | PASS | 1.00 ×3 |
| D1 C1e | Vc rB, blank | 0, 0 | PASS | PASS ×3 |
| D1 C3 band | V12c on [−14, −11] | rel 0, rate 0 | PASS | PASS ×3 |
| D1 C3 moved | V12c rel(−8) ≥ 0.5 | **0.26** | **FAIL** | 0.20 / 0.25 / 0.29 |
| D1 C4a | ARRc null/pref | 0 / 3.78 = 0 | PASS | 0 ×3 |
| D1 C4b | ARRc null_int / A | 1.82 / 1.88 = 0.97 | PASS | PASS ×3 |

**D1 verdict: FAIL, on C3 "moved" only.** The held-out delay does move the veto: its fast edge goes from −5 to −10 (C2 below). But the veto set is about 10 ms wide, so a 4 ms shift still leaves Δt = −8 partly vetoed (r 0.49 of 1.9).

## C2 speed regimes (reported; `runs/speed.json`)

| build | veto set (r ≤ 0.10·R_pref) | width | high-speed failure starts | low-speed failure in grid |
|---|---|---|---|---|
| V | [−18, −9] | 10 ms | −8 (r 0.20), −7 (0.37), −6 (0.79) | −19, −20 (0.26, 0.33) |
| V12 | [−20, −12] | 9 ms (cut by the grid) | −11 (0.33), −10 (0.90) | none (beyond −20) |
| Vc | [−14, −5] | 10 ms | −4 (0.42), −3 (0.80) | −15 … −20 (0.21 → 0.82) |
| V12c | [−19, −10] | 10 ms | −9 (0.23), −8 (0.49) | −20 (0.31) |

All four veto sets are contiguous. Both failure regimes the Atlas proposal asks for are present:
- **High speed:** the inhibition arrives after A's spike.
- **Low speed:** the 10 ms GABA decays before A arrives.

## C6 Vm signature (report; `analysis/vm_nes.json`; noise off; 10 B-only flashes per build)

| build | stamped dI | IPSP amplitude | 10–90 % rise | latency after B |
|---|---|---|---|---|
| V | 6 ms | −2.2359 mV | 2.1 ms | 9.36 ms |
| V12 | 10 ms | −2.2359 mV | 2.1 ms | 13.36 ms |
| Vc | 3 ms | −2.2360 mV | 2.1 ms | 6.36 ms |
| V12c | 7 ms | −2.2359 mV | 2.1 ms | 10.36 ms |
| Vh | 6 ms (G 15 nS) | −1.1149 mV | 2.5 ms | 9.36 ms |
| E0 | none | 0 | none | none |

- V12 − V = 4.00 ms; amplitude and rise are identical to 4 decimals.
- This is the point-neuron signature: delay without low-pass filtering or attenuation. It is what the Atlas says the falsifier shows. A passive cable would give a longer rise and a smaller IPSP for the more distant (later) input.

## Predictions (PREREG_design.md): 12 of 12 hit

| # | prediction | observed | |
|---|---|---|---|
| P1 | V fails C1b and C1c at the fast edge; rel(−7) ≈ 0.20; rate(−8/−7) ≈ 0.19 / 0.30 | 0.19; 0.20 / 0.29 | HIT |
| P2 | DSI ≈ 0.81 pooled PASS; fails ≥ 1 seed (s2) | 0.804; s2 0.767 | HIT |
| P3 | V12 band fails at −11 (rate ≈ 0.30); moved ≈ 0.83 | 0.31; 0.84 | HIT |
| P4 | C4a ≈ 0.08 pooled PASS, s3 FAIL; C4b ≈ 1.0 | 0.077, s3 0.115; 1.04 | HIT |
| P5 | E0 fails C1b; Vh fails C1c (0.4–0.65) and C1b (0.2–0.4) | 0.95–0.99; 0.43–0.62; 0.22–0.40 | HIT |
| P6 | Vc passes C1; V12c band passes; V12c moved ≈ 0.26 FAIL | as stated; 0.257 | HIT |
| P7 | ARRc C4a ≈ 0, C4b ≈ 0.97 | 0, 0.97 | HIT |
| P8 | edges ±1: V [−18, −8], Vc [−14, −5], V12 [−20, −12], V12c [−19, −10]; contiguous; low-speed failure for V, Vc | V [−18, −9], others exact; yes; yes | HIT |
| P9 | IPSP −2.24 mV, rise 2.1 ms, latency 9.4 / 13.4 / 6.4 / 10.4 | −2.236, 2.1, 9.36 / 13.36 / 6.36 / 10.36 | HIT |
| P10 | NES vs stand-in agreement ≥ 95 % per seed | 98.2 / 98.3 / 98.3 % | HIT |
| P11 | wall time ≤ 20 min per seed | 17.6 / 16.8 / 17.6 min | HIT |
| P12 | prereg FAIL (C1b, C1c, C3 band); D1 FAIL on C3 moved only | as stated | HIT |

Beyond P1–P12, every one of the 30 criteria has the same verdict on NES as in the stand-in prediction, pooled and on each seed (120 of 120).

## Cost and housekeeping
- **Sims:** 5 of the 10-sim cap: smoke, Vm and 3 full seeds; no recalibration.
- **Wall time:** 1.63 h logged. NES CPU totals 1.75 core-h: 0.10 offline, 1.63 in NES and 0.02 for analysis.
- **Instance:** `run_all.sh` stopped my NES instance (pid 2909670) and API (pid 2910304) by trap at 16:30:15Z; ports 8660–8664 were checked free afterwards. Unlike c02, no idle core-hours were lost.
- Randal's NES and API were not touched.

## Hand-off
- The surrogate is the Atlas falsifier by construction (C6). Its verdicts say nothing about the strict #03, which stays **NOT TESTED / BLOCKED**.
- See RESULT.md §4 for the cable-only criteria (the input for the ask to Randal).
