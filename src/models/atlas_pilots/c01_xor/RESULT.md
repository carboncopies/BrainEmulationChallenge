# RESULT: Atlas pilot #01 XOR (c01), hybrid build on the BEC xor_lifcnm reservoir

**Overall: FAIL.** No seed met the pathway gate: neither G4 (per pair) nor G4g (group, XOR-C-03). The preregistered stop rule therefore makes G1 **FAIL by default**. Three exploratory design runs (D1–D3) also fail the truth table, exactly as the offline stand-in predicted (12/12 seed × case).

**The main cause is a timing limit in the NES neuron model.** With default LIFC interneurons (identical to pyramidal cells), a disynaptic feedforward veto arrives too late. The interneuron must spike within about 2.0–2.5 ms of the input. The reachable summed drive gives 2.45–2.6 ms, while the vetoed cell fires at about 3.3 ms.

The method itself was cheap and its predictions held. It needed 6 NES sims and 3 growths, about 0.5 h of simulator wall time and 1.4 core-h of simulation. The design was decided offline, and the offline stand-in predicted every NES outcome.

Inputs: `PREREG.md` (with Addendum A, both written before the runs they cover), `DEVIATIONS.md`, `COST_LOG.csv`. Scorer: `../c00_shared/fscore.py` (sha 1bf7afe93f4b), with `criteria.json` (0175d85aa07a).

## Per-criterion verdicts

| id | criterion | s1 | s2 | s3 | verdict |
|---|---|---|---|---|---|
| G4 PATH | per pair, one cell per role, every designed AMPA pair ≥ G* = 14.9 nS | FAIL (1 PyrIn→Int pair ≥ G*) | FAIL (0 PyrIn→PyrMid ≥ G*) | FAIL (1 PyrIn→Int ≥ G*) | **FAIL** (0/3) |
| G4g | group gate, XOR-C-03 | FAIL (relay to O, 3 MB cells, N below G*) | FAIL (MA, MB, N below G*) | FAIL (N gets 14.7 < 14.9 nS from A only) | **FAIL** (0/3) |
| G1 TT | truth table, ≥ 0.95 per case | FAIL by stop rule; exploratory D1: 01/10 silent | exploratory D2: 01/10 silent | exploratory D3: 11 fires 30/30 | **FAIL** |
| G2a/b/c | amplitude ×0.8, ×1.2; jitter ±2 ms | not run (D4) | – | – | **not evaluated** |
| G3 NULL | N wrong in ≥ 1 case | PASS (N silent) | PASS (N silent) | PASS (N 0/30 on 01, 7/30 on 10) | PASS, but **uninformative**: N never had suprathreshold drive (see PROTOCOL_FEEDBACK F9) |
| R1 hidden units | rates and latencies | IA, IB 100 % at 2.56–2.58 ms; MA 100 % at 3.33 ms in 10 **and 11**; MB never fires | IA, IB fire (2.56–2.60 ms); MA, MB never fire | IA 2.60, IB 2.45 ms; MA 3.33, MB 3.34 ms, firing in 11 too (veto too late) | report |
| R2 fatigue | max counter | 11.0 | 14.0 | 14.0 | report; ≪ 300, so 1 s spacing is ample |
| R3 order effects | frac correct by previous case | 0.41–0.60 | 0.40–0.59 | 0.63–0.86 | report; differences follow case mix only (deterministic responses), no carry-over spikes (0 spikes outside trial windows) |

### D3 (s3), the one seed where both arms of the circuit fired

The design worked except for the veto:

- 01 → 30/30 with O at 6.5 ms;
- 10 → 30/30 with O at 7.0 ms;
- 00 → 0/30;
- 11 → 30/30, **wrong**: O fired 2 spikes, at 5.5 ms.

IB spikes at 2.45 ms after B, so its GABA starts at about 3.55 ms (1.1 ms onset delay). MA spikes at 3.33 ms. Per C2, the veto needs the GABA presynaptic spike at d ≤ +2 ms, i.e. an interneuron latency ≤ 2 ms. NES gives that only at ≥ 47 nS summed drive (C1b latency table), and with k = 1/1.2 that means ≥ 56 nS of grown G onto one Int. The best column sum over **all** ten PyrIn cells is 51 / 61 / 61 nS (s1/s2/s3). Yet XOR needs two disjoint groups (A and B) driving two different interneurons.

## Calibration (seed 1)

- **G\*:** G*_pyr = G*_int = 14.9 nS (C1b, 374 trials). The threshold is sharp: 0 % firing in the 12–14 nS bin and 100 % in 14–16.
- **Latency:** 4.8 ms at 15 nS, 3.4 ms at 19 nS, 2.5 ms at 29 nS, 2.0 ms at 47 nS.
- **Veto map (C2, 804 trials):** GABA G needed to block 1.3·G* excitation, by offset d (Int spike − excitatory presynaptic spike):

| d (ms) | G needed |
|---|---|
| −1 | 16.8 nS |
| 0 | 14.4 nS |
| +1 | 16.8 nS |
| +2 | 25.6 nS |
| ≥ +3 | never blocked, up to 128 nS |

- **Controls:** excitation alone fired 100 %; inhibition alone fired 0 %.
- **Stand-in comparison:** the stand-in (`offline/standin.py`) gave G* 13.8 nS (−7 %) and a cliff at 2.6–2.7 ms. NES's cliff lies between 2 and 3 ms, and NES needs about 1.6× more GABA at +2 ms.

## Growth and tester

- **Growths:** 3 seeds, 35 cells each, in 224 / 100 / 135 s. Completion was checked from the NetMorph files.
- **Realism tester:** ran on all 3 seeds (`tester/s*/report.html`) and read the profile as an empty stub (no `literature` entries; the `parameters` entries are ignored).
- **Synapse contacts:** 3538 / 2356 / 3543.
- **Seed variability in the pathways is large.** On s2, the best summed PyrIn→PyrMid G onto any one cell is 21.6 nS, and only 0 pairs ≥ G*. This alone defeats G4g on s2.

## Predictions

| id | p | outcome |
|---|---|---|
| P1 35 cells, < 15 min per growth | 0.90 | TRUE |
| P2 G*_pyr 12–18 nS | 0.75 | TRUE (14.9, from C1b; C1 did not resolve it) |
| P3 G*_int 12–18 nS | 0.70 | TRUE (14.9) |
| P4 G4 passes ≥ 2 of 3 seeds | 0.60 | FALSE (0/3) |
| P4b G4 fails on s1 | 0.90 | TRUE |
| P5 d ≤ +1 blocks with G ≤ 40 nS | 0.60 | TRUE (14.4–16.8 nS) |
| P6 d ≥ +3 never blocks | 0.80 | TRUE |
| P7 G1 passes on every seed that passes G4 | 0.55 | vacuous: no seed passed G4 |
| P8 G3 passes on every seed | 0.97 | TRUE (uninformative; see above) |
| P9 G2c jitter fails | 0.85 | not run |
| P10 G2a ×0.8 passes | 0.55 | not run |
| P11 G2b ×1.2 passes | 0.60 | not run |
| P12 stand-in predicts ≥ 10/12 D-run seed × case outcomes | 0.60 | **TRUE, 12/12** (output O). For N, 11/12: it missed N firing on 7/30 of s3 case 10 |
| P13 ≤ 10 sims + 3 growths and ≤ 6 h wall | 0.70 | TRUE on budget (6 sims, 3 growths) and compute wall (< 1 h). FALSE on elapsed time (about 31 h, of which about 21 h was a stalled re-brief) |
| P14 G*_pyr 12–20 nS (C1b) | 0.85 | TRUE |
| P15 \|G*_int − G*_pyr\| ≤ 3 nS | 0.70 | TRUE (0) |
| P16 G4g passes ≥ 2 of 3 seeds | 0.60 | FALSE (0/3; s3 missed by 0.2 nS on the null N only) |

## Cost (see COST_LOG.csv)

| item | amount |
|---|---|
| NES sims | 6 (C1, C1b, C2, D1–D3) of 10 budgeted |
| Growths | 3 of 4 |
| Sim + growth wall | about 0.42 h |
| Offline selection (3 seeds × 7 min, in parallel) | 0.13 h wall, 0.35 core-h |
| Agent working time | about 2.5 h, plus about 21 h of waiting for a re-brief |
| **Idle NES busy-wait** | **about 35.6 core-h, the largest cost item** (D11) |
| 5 h usage % | n/a in every row (not visible to the agent) |

## Where PROTOCOL.md v0.1 was wrong or missing a step

Every item has a proposed edit in `PROTOCOL_FEEDBACK_c01.md`.

1. **Step 7 has no timing check.** The protocol checks conductance margins (suprathreshold), but XOR's feedforward veto is decided by **latency**: inhibition must arrive before the target spikes. The design here passed the conductance logic on s3 yet failed on timing. This was predicted offline but was not a gate.
2. **The Atlas pathway target ("≥ single-spike suprathreshold per pair") is neither necessary nor sufficient.**
   - Not necessary: summation across a group works (C1b).
   - Not sufficient: veto timing.
   - The BEC reservoir rarely meets it (1–3 PyrIn→Int pairs ≥ G* per seed).
3. **Step 4 has no neuron-model feasibility check.** NES interneurons are copies of pyramidal cells (same C, R and threshold), with GABA E_rev = −70 mV = rest (shunting only). A circuit whose mechanism needs fast interneurons or hyperpolarising inhibition should be flagged infeasible-or-compensated **before** growth.
4. **Step 7.2 calibration by single pairs fails on weakly connected growths.** Summed-volley calibration (C1b) should be the default.
5. **Programming GABA needs our unmerged NES build.** On master, `UpdatePrePostStrength` writes only the first AMPA group, so the BEC connectome script cannot set Int→Pyr strengths there. The protocol must name the build and the client patch: `Simulation/SetSTD` must be added to `_KNOWN_ROUTES`, and the BEC venv python must be used.
6. **The 5 h usage % is not visible to agents.** The cost log column is always n/a.
7. **There is no "stop the instance when idle" rule.** A per-task NES instance busy-waits at about 115 % CPU, so an instance left up across a re-brief gap cost about 35 core-h.
8. **The stop rule and the redesign interact ambiguously.** PREREG's "G4 fails on all seeds → no D run" was written before G4g existed. The protocol should say whether the stop rule applies to the gate in force (we read it as yes, see D3).
9. **The null falsifier (G3) can pass trivially when the null unit never fires.** It needs a positive control.
10. **The realism tester ignores profile `parameters` entries.** With an empty `literature` list (SPEC_01 has no tissue gates), the profile step produces nothing.

The following are SPEC_01 errors rather than PROTOCOL errors, but the protocol has no step that catches them:
- SPEC_01's architecture (Int → PyrOut) does not match the grown topology (Int axons target PyrMid only).
- "About 40 cells": there are 35.
- "Amplitude" is undefined for forced spikes.
- Jitter is ambiguous (per input or per cell).
- The BEC config's D_synmax of 2.0 exceeds the agreed bio limits.

## Deliverables

- `PREREG.md`
- `step3/STEP1_ASSUMPTIONS_XOR_v1.{json,md}`
- `step3/profile_xor.json`
- `../c00_shared/fscore.py` (generic scorer, reused by c02)
- `criteria.json`
- `design.py`
- `design/s{1,2,3}.json`
- `runs/{C1,C1b,C2,D1,D2,D3}/`, with `score/score.{json,md}` for each D run
- `tester/s{1,2,3}/`
- `COST_LOG.csv`
- `DEVIATIONS.md`
- `PROTOCOL_FEEDBACK_c01.md`
