# PREREG_v2: Atlas #01 XOR, retry X1 (fast-spiking interneurons)

Written 2026-12-13, before any X1 simulation. The X1 work so far is all offline: the stand-in, and a selection that used a stand-in interneuron table. `../PREREG.md` (v1) is kept unchanged. Any later change goes in a dated addendum at the end of this file, written before the runs it covers, or in `DEVIATIONS_v2.md`.

## Decision and question

On 2026-12-13 John chose X1: retry XOR with PV-like fast-spiking interneurons. v1 failed because NES interneurons are copies of pyramidal cells, so the disynaptic veto arrives too late (`../RESULT.md`).

The question for X1: with interneuron membrane parameters set to PV-like values through the model API (no NES source change), does the v1 design method produce a working XOR, and how robust is it?

## Feasibility (step 1 of the brief, done)

`Simulation/Neuron/LIFC/Edit` changes rest, reset, threshold, R, C, refractory period and spike depolarization per neuron id at runtime, and recomputes tau_m and g_L. Code locations in `nes-std-build/Source/Core`:
- route: `Simulator/RPC/ModelRPCInterface.cpp:55`;
- handler: `Simulator/RPC/ModelRPCInterface.cpp:683–725`;
- apply: `Simulator/LIFCompartmental/LIFCNeuron.cpp:76–111`.

There is no route for receptor kinetics or the synaptic delay (XOR-X1-02). Parameters and sources are in `LIT_PV.md`; every citation there is unverified.

## Changes from v1 (all declared in `../step3/STEP1_ASSUMPTIONS_XOR_v2.json` as XOR-X1-01..05)

1. **Interneurons:** every Int-region cell is edited after ModelLoad to C 50 pF, R 100 MΩ (tau_m 5 ms) and refractory 1 ms (`int_params.json`).
2. **Drive pairs:** PyrIn→Int designed pairs at k = 1 instead of 1/1.2.
3. **Null window:** null trials use t_on − 3 ms, so N, which is one stage shallower, is scored 2–37 ms after its input.
4. **New gate NULLPOS:** N must respond on 01 and 10 (≥ 0.95).
5. **Unchanged from v1 (PREREG + Addendum A):**
   - roles and group selection rule;
   - vetoable/null k = min(1/1.2, 1.3·G*_pyr/s), relay k = 1, GABA k = 1;
   - G*_pyr = 14.9 nS (C1b), the C2 veto map and the G_veto rule (DEVIATIONS D5);
   - trial protocol: 4 cases × 30, order crc32('c01-order-s<k>'), onsets 20 + 1000·i, window 5–40 ms;
   - jitter: one draw per input group, uniform ±2 ms, crc32('c01-jit');
   - amplitude: every PyrIn-output designed pair × f, capped at G.

**Pinned files** (sha256, first 12 characters):

| file | sha |
|---|---|
| `../../c00_shared/fscore.py` | 1bf7afe93f4b |
| `criteria.json` (TT, NULL, NULLPOS, SEL) | 27c799ad14c2 |
| `design_x1.py` | 8952d00b7c84 |
| `calib1i.py` | 36b4a51e8d8e |
| `offline/standin_fs.py` | 090bb23b5d26 |
| `int_params.json` | b04b4a63cea1 |

## Offline evidence before this file (step 3 of the brief)

The selection used the stand-in interneuron table (`int_table_standin.json`, G*_int ≈ 9.8 nS NES-equivalent). Results are in `design/pre_s{1,2,3}.json`.

| seed | G4g | stand-in TT | why |
|---|---|---|---|
| s1 | FAIL (MExc, null) | FAIL: 01 and 10 silent | weak PyrIn→PyrMid; fast interneurons do not help |
| s2 | FAIL (MExc, null) | FAIL: 01 and 10 silent | PyrIn→PyrMid max 4.9 nS per pair |
| **s3** | **PASS** (min margin 0.855) | **PASS** in all 4 cases | see below |

**Seed 3 in detail:**
- **Groups:** A = {26, 28, 29, 31, 32}, B = {25, 27, 30, 33, 34}, IA = {20}, IB = {16, 17, 19}, MA = {10, 13}, MB = {8}, O = 4, N = 6.
- **Interneuron spike latency (stand-in):** IA 1.98 ms; IB 1.86 / 2.27 / 2.32 ms. M cells fire at 3.72 ms when not vetoed; O fires at 6.6–6.7 ms on 01 and 10.
- **Robustness (stand-in, `offline/robust_standin.py`):**
  - ×0.8: PASS.
  - ×1.2: **11 fails**, because M fires earlier than the veto.
  - Jitter: 11 survives only for |jB − jA| ≤ 0.25 ms, so G2c is predicted to **fail**.
- **Margin:** the fast interneurons are ≤ 2 ms, but by only 0.02–0.14 ms. The case-11 slack in input timing is 0.25–0.5 ms.

## Runs (budget ≤ 10 NES sims; planned 7)

All runs go in one script (`run_x1.sh`). Our own instance (`../inst_x.sh`, API 8600 / NES 8602, cores 56–63, nice 10) starts in that script and is stopped by `trap ... EXIT`. Only one sim runs at a time. Randal's processes are not touched.

| # | sim | content |
|---|---|---|
| 1 | **C1i** | edited interneurons, summed-volley calibration as C1b on c01x-s3. Output: NES G*_int and the latency table (`int_table.json`). Edit check: G*_int must move by > 1 nS from 14.9, otherwise **stop** (Edit not effective) |
| – | re-selection (offline) | `design_x1.py select` on all 3 seeds with the NES table (the rule is unchanged). The re-selected design is the one run, and its stand-in prediction is the one scored |
| 2–4 | **D3, D1, D2** | design + null, 120 trials each |
| 5–7 | **R1 ×0.8, R2 ×1.2, R3 jitter ±2 ms, on s3**, only if D3 passes TT | otherwise not run (v1 feedback F8) |

## Criteria and verdict

| id | rule | scope |
|---|---|---|
| G4g | group pathway gate, as v1 Addendum A, with G*_int from C1i | each seed |
| G1 TT | ≥ 0.95 per case | s3 primary; s1 and s2 secondary |
| G3 NULL + NULLPOS | null wrong in ≥ 1 case **and** correct on 01 and 10 | each D run |
| G2a / G2b / G2c | TT under ×0.8, ×1.2, jitter | s3 |
| R1–R3 | hidden units, fatigue, order effects | report |

Overall X1 verdicts:

- **"PASS on s3 under XOR-C-03 + XOR-X1"** needs G4g, G1, G3 and NULLPOS on s3, plus G2a, G2b and G2c.
- **"Nominal PASS on s3"** is reported when G4g, G1, G3 and NULLPOS pass on s3 but any G2 fails.
- **Seed generality** is reported as n of 3 seeds passing G1. It is not rounded up.

## Predictions

| id | prediction | p |
|---|---|---|
| Q1 | C1i G*_int in 8–12 nS | 0.75 |
| Q2 | NES interneuron latency at 32 nS ≤ 2.0 ms | 0.65 |
| Q3 | after re-selection, G4g passes on s3 and fails on s1 and s2 | 0.80 |
| Q4 | D3 passes TT | 0.60 |
| Q5 | D1 and D2 fail TT (01/10 silent) | 0.90 |
| Q6 | NULL and NULLPOS both pass on D3 | 0.75 |
| Q7 | G2a ×0.8 passes | 0.55 |
| Q8 | G2b ×1.2 fails (case 11) | 0.60 |
| Q9 | G2c jitter fails (case 11) | 0.90 |
| Q10 | the stand-in predicts ≥ 10 of 12 D-run seed × case outcomes for O | 0.75 |
| Q11 | ≤ 8 sims and the job finishes in < 45 min wall | 0.80 |

## Stop rules

- C1i Edit check fails: stop, and report blocked.
- The 5 h usage passes 90 % (not visible to the agent).
- Load stays above 60 for 15 min before a launch.
- At most one addendum round; at most 10 sims.
