# RESULT_v2: Atlas #01 XOR retry X1 (PV-like fast-spiking interneurons)

**Verdict: nominal PASS on seed 3. FAIL on robustness (×1.2 and jitter). 1 of 3 seeds works.**

With interneurons edited to PV-like values (tau_m 5 ms, refractory 1 ms) through the NES Edit route, with no source change, the method gives a perfect XOR on seed 3. All 120 trials are correct, the null is wrong on 11 while firing correctly on 01 and 10, and the circuit holds at ×0.8 amplitude.

It fails at ×1.2 amplitude and under ±2 ms input jitter, both as preregistered. Seeds 1 and 2 still fail: their input→middle-layer wiring is too weak, which fast interneurons cannot fix.

All 11 preregistered predictions came true. The stand-in predicted all 12 seed × case outcomes for O, and also for N.

The preregistration (`PREREG_v2.md`) was written before any X1 simulation; v1's `../PREREG.md` is unchanged. Scorer: `../../c00_shared/fscore.py` (sha 1bf7afe93f4b) with `criteria.json` (27c799ad14c2). Deviations are in `DEVIATIONS_v2.md`.

## Criteria

| id | s1 | s2 | s3 | verdict |
|---|---|---|---|---|
| Edit check (C1i) | – | – | G*_int 14.9 → **10.8 nS** | PASS |
| G4g | FAIL (MExc, null) | FAIL (MExc, null) | **PASS** (min margin 0.855) | 1/3 |
| G1 TT | FAIL: 01 and 10 silent (D1) | FAIL: 01 and 10 silent (D2) | **PASS: 30/30 on all 4 cases (D3)** | s3 PASS; seed generality 1/3 |
| G3 NULL | PASS | PASS | PASS (N wrong on 11 in 30/30) | PASS |
| NULLPOS | FAIL (N never fires on 01/10: weak drive) | FAIL (same) | **PASS** (30/30 on 01 and 10) | s3 PASS |
| G2a ×0.8 (R1, s3) | | | PASS, 4 × 30/30 | PASS |
| G2b ×1.2 (R2, s3) | | | **FAIL**: 11 is 0/30 (01, 10, 00 at 30/30) | FAIL |
| G2c jitter ±2 ms (R3, s3) | | | **FAIL**: 11 is 4/30 (01, 10, 00 at 30/30) | FAIL |

**Overall (preregistered wording):** "Nominal PASS on s3 under XOR-C-03 + XOR-X1". This is not a full PASS, because G2b and G2c fail, and seed generality is 1/3.

## Mechanism (hidden units, NES; latency from input onset)

| run | interneurons | M cells | O | outcome on 11 |
|---|---|---|---|---|
| D3 (s3) | IA 1.79 ms; IB 1.68 / 2.07 / 2.11 ms | fire at 3.32 ms on their own case | 6.0 ms on 01 and 10 | M cells silent on 11 (vetoed); O silent |
| R1 (×0.8) | IA 1.95 ms; IB 1.80 ms | fire later, at 4.34 ms | 7.0 ms | veto easier |
| R2 (×1.2) | unchanged (drive pairs already at the weight ceiling: 24 pairs clipped) | fire earlier, at 2.87–2.93 ms | – | M cells fire before the GABA arrives, so 11 fails |
| R3 (jitter) | – | – | – | 11 correct in 3/3 trials with \|jB − jA\| < 0.25 ms, 1/5 at 0.25–0.5, 0/22 at ≥ 0.5 ms |

The fast interneurons buy about 0.8 ms (IB 2.45 ms in v1 → 1.68 ms). That is enough to open a veto window, but only a narrow one. Interneurons are not the only limit:
- the 1.1 ms synaptic delay and the 3 ms AMPA decay are fixed (XOR-X1-02);
- the vetoed M cells fire at 3.3 ms, set by the 1.3·G* rule.

So the window is about 0.25–0.5 ms of input asynchrony.

## Calibration C1i (s3, edited interneurons, 312 trials, 175 s)

- **G\*_int:** 10.8 nS (stand-in predicted 9.8).
- **Latency vs drive:** 3.37 ms at 11 nS, 2.58 at 15, 2.14 at 21, 1.98 at 25, 1.83 at 31, 1.70 at 39, 1.59 at 49, 1.50 at 61.
- **Fatigue:** 2 interneurons reached the NES fatigue limit during C1i (X-D1), because fast cells fire about 2 spikes per strong volley. D and R runs reached ≤ 63.

## Predictions

| id | prediction | p | outcome |
|---|---|---|---|
| Q1 | G*_int 8–12 nS | 0.75 | TRUE (10.8) |
| Q2 | interneuron latency at 32 nS ≤ 2.0 ms | 0.65 | TRUE (1.80–1.83) |
| Q3 | G4g: s3 pass, s1 and s2 fail | 0.80 | TRUE |
| Q4 | D3 TT pass | 0.60 | TRUE |
| Q5 | D1 and D2 fail (01/10 silent) | 0.90 | TRUE |
| Q6 | NULL and NULLPOS pass on D3 | 0.75 | TRUE |
| Q7 | ×0.8 passes | 0.55 | TRUE |
| Q8 | ×1.2 fails on 11 | 0.60 | TRUE |
| Q9 | jitter fails on 11 | 0.90 | TRUE |
| Q10 | stand-in ≥ 10/12 for O | 0.75 | TRUE (12/12; N also 12/12) |
| Q11 | ≤ 8 sims, job < 45 min | 0.80 | TRUE (7 sims, 27 min) |

## Cost (rows in `../COST_LOG.csv`, job ids x01x1_*)

| item | amount |
|---|---|
| NES sims | 7 (C1i, D1–D3, R1–R3) of the ~10 budgeted |
| Simulator wall | about 0.17 h |
| Run job wall | 27 min, instance trap-stopped at the end |
| Offline selection | 2 rounds × 3 seeds, about 0.9 core-h |
| Agent working time | about 1.5 h |
| 5 h usage % | n/a (not visible to the agent) |

## What X1 adds to PROTOCOL feedback (beyond `../PROTOCOL_FEEDBACK_c01.md`)

1. F1 (neuron-model feasibility check) is confirmed. Setting the interneurons to PV-like values turned an infeasible circuit into a working one, as the offline check predicted. The Edit route makes it a parameter step, not a code change.
2. **Robustness needs its own timing budget.** Even with PV-like interneurons, the feedforward veto in NES tolerates only about 0.25–0.5 ms of input asynchrony and fails at +20 % input strength. The limits are:
   - the fixed 1.1 ms synaptic delay;
   - the fixed 3 ms AMPA decay;
   - the 1.3·G* drive rule for the vetoed cells.
   Making SPEC_01's ±2 ms jitter pass would need either receptor kinetics that NES cannot set (a source change), or a different mechanism (e.g. slower excitatory path, coincidence-based AND unit), not just faster interneurons.
3. **The fatigue limit interacts with fast interneurons.** FatigueThreshold 300 with 1 s recovery is not PV-like. Calibrations with many strong trials should check fatigue per cell.
4. **Null windows should be relative to the null's own inputs.** Here they were relative to the nominal onset, which is why NULLPOS failed under jitter (X-D3). fscore would need per-trial windows to do this; that would be a change to the shared scorer, so it is not done here.
5. **Seed generality is limited by growth, not by neuron parameters.** 2 of 3 seeds fail because PyrIn→PyrMid grows weak. This needs config-space work (F3/F11), not weights.

## Files

- **Plans and records:** `PREREG_v2.md`, `DEVIATIONS_v2.md`, `LIT_PV.md` (citations unverified)
- **Parameters:** `int_params.json`, `int_table.json` (NES), `int_table_standin.json`
- **Scripts:** `design_x1.py`, `calib1i.py`, `run_x1.sh`, `offline/{standin_fs,robust_standin,int_table_standin}.py`
- **Designs:** `design/{pre_,}s{1,2,3}.json`
- **Runs:** `runs/{C1i,D1,D2,D3,R1,R2,R3}/`, with `score/score.{json,md}` per D/R run
- **Step 3:** `../step3/profile_xor.json` (v1 kept as `profile_xor_v1.json`), `../step3/STEP1_ASSUMPTIONS_XOR_v2.json`
