# Job c: a cap-compliant E20-like design + STD, with the 25% recruit fixed (2026-11-25)

- Preregistration: `PREREGISTRATION_cap.md`, written before any screen or simulation.
- Deviations: `DEVIATIONS.md` C0–C4. C4 is a post-hoc exploratory NES round.
- Tables: `results_c.md`; per-run scores: `results_c.json`; reduced-model screen: `screen.json`.

## Answer
**No.** No cap-compliant design was found that completes from 50% and ends fast on BOTH models.

- **s77777: YES.** It needs a trimmed memory of 16 cells (hub cell 3 dropped).
  - All 3 verified designs at STD U 0.6 / τ_rec 500 pass the strict criterion on new cues (M2025b), and again in round 2:
    - 75% complete-and-end 6/6, 50% 4/6;
    - events end at about 20 ms (max 24);
    - 25%, single-cell and unrelated cues silent;
    - 0 events with non-member spikes;
    - every member ≤ 49.5 nS, largest pair 2.8 nS.
  - Robust: it also passes at weights ×0.95. At ×1.05 the dynamics still pass, but the cap breaks (8 members at 51.9 nS).
- **s66666: NO (within budget).**
  - Every cap-compliant design completes from 50% (6/6 complete) but does **not end**: about 400 ms reverberation at U 0.4 and 0.6.
  - The closest attempt is round 2, which is exploratory: F(10.45, 2.47) with member → non-member at 0.1·G. It reaches 130–190 ms and has no non-member spikes.
  - Weights ×0.95 do end it (≤ 83 ms; 75% 6/6, 50% 6/6), but that version puts some pairs below the 0.1·G floor and has a non-member (cell 30) firing in 13/27 events.
- **The two gaps from std_nes are fixed by the design rules:**
  1. **25% recruit fixed:** 25% cues recruited 0/6 in all 20 NES runs, on both models. The rule is a silence budget: each member's largest 4 in-assembly weights sum to ≤ T4 = 10–11 nS.
  2. **Cap met:** every member's total Pyr→Pyr input is ≤ 49.5 nS. This needs flat (water-filled) member weights plus the non-member background lowered toward the 0.1·G floor where needed.
- **What must give:**
  - **s77777:** member count (17 → 16). Hub cell 3 alone gets 47.4 nS from non-members even at the 0.1·G box floor, so it can never be recruited under the cap.
  - **s66666:** termination. About 5% less excitation ends the events. The likely missing piece is depressing NMDA as well: r = 1.0 NMDA is undepressed and members fire 17–19 spikes per event. It could also come from a lower c (about 2.3–2.4) inside the box. Both are untested.
  - **50% completion:** 4/6 on s77777 (the pass needs ≥ 3/6).

## What was done
1. **Calibration (`validate.py`):**
   - `rnt_c` = B_timing `rnt.sim2` (unchanged, imported) + AMPA-only STD like the NES patch + a pluggable member block. With STD off it is bit-identical to `sim2`.
   - On my 10 NES E20 runs, **stress 1.15** matches NES in 6/10 runs exactly and in the rest within 1 event; the 25% recruit is reproduced. Stress 1.0 is wrong where it matters (it says U 0.2 ends events).
2. **Designs (`design_c.py`):**
   - flat F(T4, c): per column Y = clip(c, 0.1·G, min(G, 6.86)), lowered where the top-4 budget or the cap needs it, with the background lowered toward 0.1·G first;
   - projected E20 P(T4): E20 clipped to the same budget and cap.
   - Pair weights are at most 2.6–2.8 nS, block in-sums 28–32 nS, ρ 21.5–23.
   - **s77777:** member 0 (hub cell 3) is dropped (C0), and member → cell 3 is set to the 0.1·G floor (C1) so it stays silent.
3. **Screen (`screen.py`, reduced model, about 3 min on 8 cores):**
   - stress {1.09, 1.15, 1.21} × STD {(0.4, 500), (0.6, 500)} × both models, 104 events each.
   - Five flat designs at U 0.6 pass all 6 cells.
   - U 0.4 fails on s66666 at stress ≥ 1.15. The projected E20 fails 50% completion (clipping E20's concentrated weights collapses its cascade).
4. **NES (`c_run.py`, `c_queue.py`):**
   - Unchanged `run_pl` path; std build `wt/nes-std-build`; my instances k0/k1 (at most 3 sims each, about 9 cores); new cues **M2025b** (never used before); 9 s spacing; r 1.0; GABA x1; STD AMPA only, τ_rec 500.
   - 16 preregistered runs (3 designs × U {0.4, 0.6} × 2 models + robustness ×0.95/×1.05) + 4 exploratory (C4).

## NES results (members: s66666 17, s77777 16)

| design (U 0.6 unless noted) | s66666 75% / 50% ce, end ms | s77777 75% / 50% ce, end ms | both PASS |
|---|---|---|---|
| F(11, 2.6) | 0/6, 0/6 (reverb ~405 ms) | **6/6, 4/6, 19.5 / 22.6 — strict pass** | no |
| F(10, 2.6) | 0/6, 0/6 (~397) | **6/6, 4/6, 20.2 / 23.8 — strict pass** | no |
| F(10, 2.8) | 0/6, 0/6 (~403) | **6/6, 4/6, 20.4 / 23.1 — strict pass** | no |
| all three at U 0.4 | 0/6, 0/6 (~396–414) | 0/6, 0/6 (~375–382) | no |
| F(11, 2.6) ×0.95 (below the 0.1·G floor on some pairs) | **6/6, 6/6, 48.8 / 83.1**; non-member events 13/27 | **6/6, 4/6 — strict pass** | yes (not strict; not box-compliant) |
| F(11, 2.6) ×1.05 (cap broken: 8 members at 51.9) | 0/6, 0/6 (~448) | 6/6, 5/6 | no |
| C4: F(11, 2.6) + member → non-member 0.1·G | 0/6, 0/6 (~406), 0 non-member events | **strict pass** | no |
| C4: F(10.45, 2.47) + member → non-member 0.1·G | 0/6, 1/6 (130 / 193), 0 non-member events | **strict pass** | no |

- In all 20 runs: 25% 0/6, single-cell 0/4 and unrelated 0/4 recruiting.
- Every nominal run is at ≤ 49.5 nS input per member and ≤ 2.8 nS per pair.

## Predictions, scored

| # | prediction | outcome |
|---|---|---|
| Q1 | a feasible design on both models without trimming (85%) | **wrong**: s77777 hub cell 3 must go |
| Q2 | screen pass on both models (55%) | right (5 designs) |
| Q3 | 25% recruits 0/6 in NES for every verified design (85%) | right (20/20 runs) |
| Q4 | NES PASS on both (40%) / on s66666 (55%) | wrong / wrong. s77777 passes, s66666 does not end |
| Q5 | U 0.6 better than U 0.4 (60%) | right (U 0.4 reverberates on both) |
| Q6 | ×1.05 passes both (45%); ×0.95 passes both (30%) | wrong; **right**, but not strict and below the floor |
| Q7 | strict pass both (30%) | wrong |
| Q8 | if it fails, 50% completion on s77777 is what gives (60%) | **wrong**: termination on s66666 gives; completion was fine |

**Reduced-model miss:** stress 1.15 (calibrated on E20) passed s66666 at U 0.6 for stress 1.09–1.21, but NES reverberated. The flat designs carry more total excitation than E20 (ρ 23 vs 20.4, 17–19 spikes per member in NES). The calibration did not transfer to this design family on this model; s77777 transferred.

## Next steps (for John; not run)
1. **s66666, first test (2–4 sims):** STD on AMPA + NMDA (`"Receptors": ["AMPA", "NMDA"]`, already in the build), with F(11, 2.6) and F(10.45, 2.47) + the 0.1·G member → non-member rule. Undepressed r = 1.0 NMDA is the most likely sustainer of the 17–19 spikes per member.
2. **s66666, alternative:** lower c inside the box (F(10, 2.3–2.4)), checking that 50% completion holds. Re-calibrate the rnt stress on these flat-design NES runs first.
3. **Acceptability:** is a 16-cell memory on s77777 acceptable? The alternative is lowering the background of cell 3 below 0.1·G, which breaks the box.
4. **Held-out check:** another new cue set for any s66666 fix, because round 2 (C4) was chosen after seeing M2025b results.

## Resources and safety
- 24 NES simulations created and 24 deleted: 16 preregistered + 4 exploratory + 4 failed starts (C2, no data).
- Peak NES RSS 2.8 GB, about 9 cores; both instances are stopped.
- No NES source change (the existing local branch `nes-std-local` build was used).
- Main NES 3156209 / API 1972355 and other workers' instances were not touched. No push, emails or Drive.

## Files

| file | purpose |
|---|---|
| `rnt_c.py` | reduced model + AMPA-only STD, events, scoring |
| `validate.py` → `validate.json` | calibration against NES E20 |
| `design_c.py` → `design_flat.json` | designs and constraint statistics |
| `screen.py` → `screen.json` (+ `screen_v1_dropcol02.*`) | reduced-model screen |
| `picks.txt` | ranking |
| `c_run.py`, `c_queue.py`, `jobs_nes.txt`, `jobs_round2.txt` | NES runner and queue |
| `analyze_c.py` → `results_c.md`, `results_c.json` | scoring |
| `runs/<tag>/rawC_*.json` | raw spikes per run |
| `logs/`, `queue*.log` | logs |
