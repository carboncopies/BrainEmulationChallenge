# Atlas #03 Barlow–Levick, strict cable build v2: RESULT (task tmxkv2c03cable)

**Verdict: PASS, scored literally against `strict_v2/PREREG_strict_v2.md`. All 19 gates pass.**

**Hash check:**
- PREREG_strict_v2.md: 3e8d81e44365, matching the stored `.sha`.
- The 16 frozen files in PREREG §6 all match.
- The PREREG was written at 11:03 local time, before the first held-out sim at 11:04 (`runs/HD_s1.json`). The job ran from start to end at 19:07:28Z, exit 0.

**Deviations:** none. v1 (`strict/`, `RESULT_strict.md`) is untouched.

**Read with §3:** the PASS is literal, but HL passes at the margin. Only HD clearly separates the cable from a stamped delay.

## 1. Verdict per criterion (pooled over seeds 1–3 unless stated)

| id | value | threshold | verdict |
|---|---|---|---|
| C1a | R_pref 1.40; pref mean 1.12 vs 0.8 rA 1.07 | ≥ 0.5; ≥ 0.8 rA | PASS |
| C1b | max r/R_pref on [−11, +1] 0.024; per seed 0.045 / 0.023 / 0.049 | ≤ 0.10 | PASS (all seeds) |
| C1c | max rate on band 0.033; per seed ≤ 0.067 | ≤ 0.10 | PASS (all seeds) |
| C1d | DSI(±8) 1.00; per seed 1.00 / 1.00 / 1.00 | ≥ 0.8 | PASS (all seeds) |
| C1e | rB 0, blank 0 | ≤ 0.05 | PASS |
| C2 | BLc veto [−12, +5]; HD [−8, +6]; HL [−10, +6] | report | — |
| **C3v2** | see §2 | each edge within pred ± 2 ms; \|shift\| ≥ 2 ms on the larger-pred edge | **PASS** (HD and HL) |
| C4a | arr_null / arr_pref 0.018 | ≤ 0.10 | PASS |
| C4b | arr_null_int / rA 0.96 | ≥ 0.8 | PASS |
| C5a | E0 band mean 1.34 vs rA 1.33 | ≥ 0.8 rA | PASS |
| C5b | Vh max band rate 0.84 | > 0.10 | PASS |
| C5c | scorer gives BLc PASS, Vh FAIL (DSI 0.17), E0 no veto | — | PASS |
| C6 | BLc vs Dx2: Δlatency −1.04 ms, Δrise −2.11 ms, Δamplitude +22 % | ≥ 1 ms, ≥ 0.5 ms, ≥ 5 % | PASS |
| K1 | latency and time to peak strictly increase with distance; AMPA tip − soma 9.03 ms | [3, 10] | PASS |
| K2 | soma peak strictly decreasing; local/soma at tip 5.28 | ≥ 5 | PASS (margin 0.28) |
| K3 | tip/soma rise 2.53 | ≥ 2 | PASS |
| **K4v2** | C3v2 passes; Dx2 slow edge +5 ms (fast −2) | C3v2 and ≥ 2 ms | **PASS** |
| K5 | Rm / Ri / Cm fit error ≤ 0.06 %, all 3 starts | ≤ 5 % | PASS |
| K6 | n_veto LOCon 18 vs LOCdist 3; band max rate 0.033 vs 0.37 | ≥ +5; ≤ 0.10; > 0.10 | PASS |
| K7 | 28 sites; null branch peak 41.1 vs soma 4.9 mV | branch > soma | PASS |

- **Reproducibility (V5):** every build shared with v1 gave an identical pooled table, so C1, C4, C5, K6 and Dx2 equal the v1 values exactly.
- **Vm-only items:** C6, K1–K3, K5 and K7 reuse v1's deterministic `cable_items.json`; its hash was checked.
- **Per-seed note, not gated:** C1a is pooled by rule. Seed 3 alone misses its second clause (1.11 vs 1.15), exactly as in v1.
- **BLh (Atlas-literal wiring, report only):** veto [−34, −10], DSI 0.78. Unchanged from v1.

## 2. Held-out geometries: predicted vs observed edge shifts (relative to BLc pooled edges +5 / −12)

| held out | gE | edge | predicted (two-edge) | observed pooled | per seed (s1 / s2 / s3) | error | v1 one-number predictor (error) |
|---|---|---|---|---|---|---|---|
| **HD** d 0.65 µm | 41.2 nS | fast | **+1.0** | **+1** | +2 / +1 / +1 | 0.0 | +3.7 (2.7: would fail) |
| | | slow | **+4.75** | **+4** | +4 / +5 / +5 | −0.75 | +3.7 (0.3) |
| **HL** L 825 µm | 19.5 nS | fast | **+2.0** | **+1** | +2 / +2 / +1 | −1.0 | +2.75 (1.75) |
| | | slow | **+3.75** | **+2** | 0 / 0 / +5 | −1.75 | +2.75 (0.75) |

- **HD is the informative test.** The two-edge predictor said the window would mostly lose its slow side and barely move its fast side. That is what happened: observed asymmetry slow − fast = 3 ms, predicted 3.75.
  - v1's one-number predictor would have failed HD on the fast edge.
  - A zero-shift (stamped-delay) model would fail too: slow edge +4 against 0 ± 2.
  - Summed |error| on HD: two-edge 0.75 ms against one-number 3.0 ms (V6).
- **HL passes, but at the margin:**
  - The slow edge shifted exactly 2 ms, the minimum, with an error of 1.75 against a 2 ms tolerance.
  - Per seed, the slow shift was 0, 0 and +5. The pooled edge is noisy, because the veto set on seeds 1–2 ends at a ragged boundary.
  - The zero-shift null would also sit inside the tolerance on HL. So HL is consistent with the cable but does not rule out a stamped delay (V7 MISS).

**Predictions (PREREG §5): 8 of 9 hit.**

| id | prediction | outcome |
|---|---|---|
| V1 | HL passes | HIT |
| V2 | HD passes | HIT |
| V3 | C3v2 passes (35 %) | HIT |
| V4 | HD asymmetry ≥ 2 ms | HIT, 3 ms |
| V5 | non-held-out gates reproduce v1 | HIT, identical |
| V6 | two-edge beats one-number on HD | HIT |
| V7 | zero null fails on both HD and HL | **MISS**: passes on HL |
| V8 | overall PASS (33 %) | HIT |
| V9 | cost < 15 CPU-min | HIT, 4.0 CPU-min |

## 3. Caveats

1. **The 50 nS cap limits how far the test can reach.**
   - With excitation ≤ 50 nS, no geometry gives a predicted shift of 4 ms or more on both edges (`runs/select_heldout.json`). The largest reachable single-edge shift was +4.75 ms, against a veto window 18 ms wide.
   - So the held-out tests move the veto edges by 1–5 ms, close to the 1 ms trial jitter and the ±2 ms tolerance.
   - HD still needs 41 nS of excitation at one site, 8× BLc's 5 nS. That is plausible only as many clustered contacts, not one synapse.
2. **Distance from a stamped-delay model:**
   - The evidence against a stamped delay rests on HD's slow edge (+4 ms observed, pred +4.75, null 0, so 2 ms beyond the null's tolerance) and on HD's asymmetric reshaping of the window.
   - Also cable-only: C6, Dx2 (K4v2), K6 location and the Vm items K1–K3, K5 and K7. They pass as in v1, and a point-neuron surrogate cannot pass C6, K1–K3 or K7 by construction.
   - HL alone would not separate the two.
3. **Calibration:**
   - The predictor has one fitted constant (log ρ0, on dev BLc). σ comes from the noise model.
   - The dev-check margin was 0.25 ms (worst error 1.75 against 2). The held-out errors (0 / 0.75 / 1.0 / 1.75) fall in that range, so the predictor's accuracy is about ±2 ms, no better.
4. **Seeds 1–3** were reused as instructed, so BLc's reference edges were known from v1. HD and HL were never run before the freeze.
5. **Model limits (as in v1):**
   - one unbranched passive cable plus a LIF soma;
   - no active dendrites;
   - somatic noise only;
   - gE renormalised by passive peak.

## 4. What this settles for #03

- The Atlas row "delay embodied in dendritic morphology" is now **buildable and scored PASS in a strict cable model**:
  - the delay comes only from cable propagation, with shunting inhibition on the path;
  - a held-out geometry was predicted edge by edge before it was run;
  - all 7 cable-only criteria are computed.
- **Two limits on the scope of the claim:**
  - The literal Atlas wiring (distal inhibition travelling inward, BLh) remains only marginally viable (DSI 0.78, knife-edge gE). The PASS is for the on-path shunt wiring.
  - NES still cannot run this cell. The hybrid route is in RESULT_strict.md §5.
- **Inhibition strength (from RESULT_strict §4):** 10 nS on the path ≈ 12–13 B-09 contacts ≈ 9 % of the B-05 per-cell budget.

## 5. Suggested follow-up (not run)

A stronger held-out test without raising the cap would use the I-site position instead of the diameter. Moving the shunt along the path changes which flank of the EPSP it meets, which might give larger predicted edge shifts at gE 5 nS. This is unchecked: screen it with the predictor first, then write a v3 preregistration.

## 6. Cost rows (appended to `../COST_LOG.csv`, circuit 03s, steps 14–16)

- Dev: about 3 CPU-min, covering the Dheld/Lheld seed-0 runs, two calibration scans, the held-out screen and make_design.
- Scored job: 30 runs, 240 s CPU, 19:03–19:07Z.
- Report: analysis only.
