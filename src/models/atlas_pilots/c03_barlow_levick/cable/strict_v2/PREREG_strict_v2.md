# Atlas #03 strict cable build, v2: preregistration (task tmxkv2c03cable)

Frozen 2026-12-12, before any scored v2 sim. v1 (`../strict/PREREG_strict.md`, `../RESULT_strict.md`) is untouched. John approved this v2 as the next step proposed in RESULT_strict §6.

## 1. What changes from v1, and what does not

**Changes (only these):**
- **C3 → C3v2.**
  - v1 used a one-number predictor (Δ passive time to peak at the shunt site).
  - v2 uses a two-edge predictor derived from the cable model. The fast and slow veto edges are predicted separately (§2).
  - v2 tests two new held-out geometries, HD and HL, with excitation ≤ 50 nS (§3).
- **K4 → K4v2.** C3v2 passes, and Dx2 moves at least one veto edge by ≥ 2 ms (the Dx2 clause is unchanged).
- **Build set.** The v1 builds without Dheld and Lheld, plus HD and HL. Dheld and Lheld are no longer held out: their dev seed-0 runs served as calibration points (`runs/dev_v2_runs.json`).

**Unchanged:**
- The cell, solver, noise, trials, Δt grid, veto rule and LIF: `../strict/protocol_strict.py` (fb33904e7c0e) and `../strict_sim.py` (7fe735a0dd37).
- The renorm rule for gE: `P.renorm_gE`, matching the passive A-only soma peak.
- Every other gate: C1a–e, C4a–b, C5a–c, C6, K1–K3, K5–K7, with the same thresholds and the same pooled/per-seed rules as v1.
  - The Vm-only items (C6, K1–K3, K5, K7) are deterministic, so v1's `../strict/runs/cable_items.json` (8489d91f8578) is reused unchanged.
- **Seeds 1–3**, as John's instruction specified. My RESULT_strict §6 proposed seeds 4–6; the user's instruction takes precedence.
  - BLc on seeds 1–3 is therefore already known from v1 (edges +5 / −12).
  - HD and HL have never been run with any noise seed.
  - The other builds rerun with identical code and seeds, so they are expected to reproduce v1 exactly (prediction V5).

## 2. Two-edge predictor (`predictor.py`, `det_sim.py`)

**Deterministic run of the same cable:**
- E is at T0, and the shunt at T0 + Δt on a 0.25 ms grid from −40 to +20.
- No jitter and no Poisson noise. The somatic noise is replaced by its mean conductance, 0.0859 nS with E 0. The cell starts from its tonic steady state.
- The soma Vm trace is recorded over the scoring window, 15–105 ms.

**Readout (escape noise):**
- Expected spikes: Λ(Δt) = ρ0 · Σ exp((V(t) − Vth) / σ) · dt.
- Predicted P(fire) = 1 − e^(−Λ).
- The predicted veto is P(fire) ≤ 0.10, the same rate bound as the scored veto rule.
- The edges are the ends of the contiguous run that contains the minimum of Λ.
- Predicted shift = predicted edge(geometry) − predicted edge(BLc). BLc's predicted edges are +6.5 / −12.75.

**Parameters, fixed on dev seed 0 only:**
- σ = 0.957 mV is not fitted. It is the soma Vm standard deviation produced by the scored noise model alone, from 200 noise-only trials with dev noise seed 0 (`PR.noise_sigma(0)`).
- log ρ0 = −3.25 is the one fitted constant. It is chosen on a 0.25 grid to best match BLc's dev seed-0 edges (+4 / −14). Ties are broken by the smallest dev-intervention error. The scan is `dev_calib2.py`, output `runs/dev_calib2.json`.

**Why v1's predictor failed:** a thin, peak-renormalised dendrite broadens the EPSP. The firing that the noise produces then depends on how long V stays near threshold, not only on the peak or its timing.
- Two alternatives were tried and rejected on dev before this one:
  - Δttp, v1's predictor;
  - a passive peak-threshold readout (`dev_calib.py`, `runs/dev_calib.json`). It got the slow-edge sign wrong for Dcal and Dheld at every θ.

## 3. G1–G3

**G1: every criterion checked offline on dev seed 0 before freezing.**
- **C3v2 rule** (each edge within predicted ± 2 ms, and |observed shift| ≥ 2 ms on the edge with the larger predicted shift). It was applied to all 5 dev interventions, shifts against dev BLc (+4 / −14). It passes on all 5:

  | dev geometry | gE nS | pred fast / slow | obs fast / slow (seed 0) | max error |
  |---|---|---|---|---|
  | Dcal d 0.7 | 20.8 | +0.5 / +3.25 | +2 / +3 | 1.5 |
  | Lcal L 750 | 12.3 | +1.5 / +2.5 | +3 / +3 | 1.5 |
  | Dx2 d 2.0 (no renorm) | 5 | −2.25 / +6.5 | −1 / +8 | 1.5 |
  | Dheld d 0.6 | 128 | +1.25 / +7.5 | +3 / +9 | 1.75 |
  | Lheld L 900 | 42.5 | +3.0 / +5.5 | +3 / +4 | 1.5 |

  The worst dev error is 1.75 ms against a 2 ms tolerance, so the margin is thin; it is stated here, not hidden.
- **Post-freeze note, unscored:** on v1's scored seeds 1–3 (already public), Dheld was +1 / +7 against this predictor's +1.25 / +7.5. Lheld was +3 / +4 against +3.0 / +5.5. I list this as supporting context, not as calibration: those data were seen before this predictor was built.
- **All other gates:** identical to v1, and checked on dev in v1 (`../strict/dev_check*.json`).
- **The scorer:** dry-run for code paths only, on stand-in files (v1 runs renamed). The output was discarded, and no HD or HL sim existed.

**G2: held-out rule.**
- HD and HL were chosen from the predictor alone (`select_heldout.py`, `runs/select_heldout.json`). Screening used a fast interpolated renorm; the frozen gE values come from `P.renorm_gE`.
- **Rule, fixed before the screen ran:** two families, diameter-only (L 600) and length (d 1, with sites scaled in proportion; combined length+diameter allowed). In each family, a candidate must have:
  - renorm gE ≤ 50 nS;
  - predicted P(fire | A alone) ≥ 0.95;
  - not be a dev geometry.

  Take the candidate with the largest predicted |shift|.
- **Screen results:**
  - L 975 (132 nS) and L 1050 (no solution) were excluded by the cap.
  - L 975 + d 1.5 ties with L 825 on the largest shift, but has pA 0.89.
  - Shortening or thickening never predicts more than 2 ms.

| held out | geometry | gE (nS) | pred fast | pred slow | v1 one-number predictor (report) |
|---|---|---|---|---|---|
| **HD** | L 600, d 0.65, xE 550, xI 250 | 41.21 | **+1.0** | **+4.75** | +3.70 (both edges) |
| **HL** | L 825, d 1, xE 756.25, xI 343.75 | 19.46 | **+2.0** | **+3.75** | +2.75 (both edges) |

- HD is deliberately asymmetric. The two-edge predictor and v1's one-number predictor disagree on its fast edge (+1.0 vs +3.7). That is exactly where v1 failed.
- **Limit, stated before scoring:** with gE ≤ 50 nS, no geometry gives a predicted shift ≥ 4 ms on both edges. The zero-shift (stamped-delay) null is excluded only through the ≥ 2 ms minimum on the larger edge. Whether the null would pass the tolerance is reported for each held-out.

**G3: pooled vs per seed.**
- C3v2 and K4v2 are pooled over seeds 1–3, with per-seed shifts reported.
- C1b, C1c and C1d must pass pooled and on each seed. Everything else is pooled, as in v1.

## 4. Criteria (scorer `score_v2.py`)

| id | criterion | pooled / per seed |
|---|---|---|
| C1a–e, C4a–b, C5a–c, C6, K1–K3, K5–K7 | as v1 PREREG_strict §4 (same thresholds) | as v1 |
| **C3v2** | For HD and HL: observed fast shift within pred_fast ± 2 ms, observed slow shift within pred_slow ± 2 ms, and \|observed shift\| ≥ 2 ms on the edge with the larger \|pred\|. Shifts are measured against BLc's pooled edges on the same seeds | pooled (per seed reported) |
| **K4v2** | C3v2 passes, and Dx2 moves ≥ 1 veto edge by ≥ 2 ms | pooled |

**Overall v2:** PASS if every gate above passes. Reports: the zero-shift null for each held-out; the v1 one-number predictor's error on HD and HL; BLh as in v1.

## 5. Predictions

| # | prediction | conf. |
|---|---|---|
| V1 | C3v2 passes for HL | 65 % |
| V2 | C3v2 passes for HD | 50 % |
| V3 | C3v2 passes (both) | 35 % |
| V4 | HD is asymmetric: observed slow shift − fast shift ≥ 2 ms | 75 % |
| V5 | every non-held-out gate value reproduces v1 exactly (deterministic seeds) | 95 % |
| V6 | on HD, the two-edge predictor has a smaller summed \|error\| than v1's one-number predictor | 70 % |
| V7 | the zero-shift null would fail on both HD and HL | 75 % |
| V8 | overall v2 PASS | 33 % |
| V9 | scored job < 15 CPU-min | 90 % |

## 6. Frozen files (sha256, first 12)

| file | hash |
|---|---|
| design_v2.json | 2c3153e04329 |
| criteria_v2.json | 67120809ab7e |
| det_sim.py | c79ede1a7578 |
| predictor.py | b02e5d44747b |
| make_design_v2.py | 8202f28e2edf |
| run_v2.py | d4a0bbff225d |
| score_v2.py | 8989eab43765 |
| run_all_v2.sh | 27e621ee1bd3 |
| select_heldout.py | 431205fea368 |
| dev_calib2.py | a13bd152e801 |
| runs/dev_calib2.json | 2ce6fa02d691 |
| runs/select_heldout.json | d715256d7589 |
| runs/dev_v2_runs.json | 56ba297305dc |
| ../strict/protocol_strict.py | fb33904e7c0e |
| ../strict_sim.py | 7fe735a0dd37 |
| ../strict/runs/cable_items.json | 8489d91f8578 |
