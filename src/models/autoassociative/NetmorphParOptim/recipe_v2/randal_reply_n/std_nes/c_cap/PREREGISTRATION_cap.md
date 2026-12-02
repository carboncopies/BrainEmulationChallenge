# PREREGISTRATION (job c): a cap-compliant E20-like design + STD, with the 25% recruit fixed

Written 2026-11-25. Before this file the only things run were:
- `validate.py`: reduced-model calibration against the 10 existing NES E20 runs;
- a check that the cue key `M2025b-` has never been used.

No design was screened and no simulation was started. This file will not be edited after the first design screen; changes go in DEVIATIONS.md.

## Starting point (std_nes/README.md)
- E20 (ρ 20.4) + STD (U 0.4–0.6, AMPA only) completes from 50% cues and ends fast in NES, on s66666 only.
- **Gap (i):** one 25% cue ([14, 34, 39, 57]) recruits cell 28 with a single spike, identical OFF and ON. The cue → 28 input sum is 13.2 nS. 25% cues whose largest input sum was 10.0 or 9.6 nS recruited nothing.
- **Gap (ii):** total input (member block + non-member background) breaks the 49.5 nS cap on 5 members (max 68.2) on s66666 and on 7 members (max 77.1) on s77777. The E20 block itself sums to at most 32 nS; the background is 12–47 nS per member.

## Calibration (`validate.py`, `validate.json`)
- `rnt_c.sim3` = B_timing `rnt.sim2` (imported unchanged) with AMPA-only STD (matching the NES patch) and a pluggable member block. With STD off it is bit-identical to `sim2`.
- On the 10 NES E20 runs (OFF + 9 STD settings):
  - **stress 1.15** matches NES exactly in 6/10 runs and within 1 event in the other 4. The 25% recruit is reproduced in all 10.
  - stress 1.0 is wrong where it matters: it says U 0.2 ends events, NES does not.
- So **stress 1.15 is the NES-like nominal**, and the ×0.95 / ×1.05 robustness levels are stress 1.09 and 1.21.

## Constraints (hard, checked before any simulation)
- Per pair: 0.1·G ≤ AMPA ≤ min(G, 6.86 nS), contacts only (no new synapses). NMDA = min(r·AMPA, file NMDA peak), r = 1.0. GABA x1. Original neurons. Dale (AMPA ≥ 0).
- **Every member's total Pyr→Pyr input ≤ 49.5 nS:** member block + non-member background.
  - The background stays as built (LH arm) where there is room.
  - Otherwise non-member → member pairs are scaled down, never below 0.1·G (the same box floor).
- **Silence budget:** for every member, the sum of its 4 largest in-assembly weights is ≤ T4. Then no 4-cell cue can reach it; lean (b): s·w < T, and STD does not help at rest.

## Designs
1. **Flat family F(T4, c):** in each column, Y_ij = clip(c, lo, hi). A column is lowered uniformly where the top-4 budget T4 or the cap (with background at its floor) would break. Grid T4 ∈ {9, 10, 11, 12} nS × c ∈ {1.8, …, 3.0} nS.
   - Water-filling: for a given top-4 budget, a flat profile maximises every worst-subset sum.
   - Completion comes from the cascade, as in E20.
2. **Projected E20, E20p(T4):** E20 with each column's largest weights lowered to meet the top-4 budget, then the cap enforced (background first, then a uniform cut of the column). This is closest to the design that worked in NES.
3. **Trimmed member set (only if needed):** if a member cannot be recruited in the screen under the constraints, I may drop it (a 15- or 16-cell memory). That would be reported as a cost. Cues are then drawn from the trimmed set.

## Screening (reduced model only; cheap inner loop)
- **Design check:** constraints satisfied (asserted), threshold-cascade completion (T_eff 13.6) for random 9- and 13-of-17 cues, worst 4-sum.
- **rnt_c screen** for both models:
  - stress {1.09, 1.15, 1.21} × STD {(0.4, 500), (0.6, 500)};
  - screening cues: 20 random cues per class (p75, p50, p25, p1; seed 101) + the M2025 cue set.
- **A design screen-passes at an STD setting** if at all three stress levels and on both models:
  - 75% completing-with-end ≥ 90%;
  - 50% completing-with-end ≥ 60%;
  - 25% and single-cell: 0 uncued-member spikes (`any_uncued`).
- **Ranking:**
  1. number of (stress × model) cells passing;
  2. 50% completing-with-end at stress 1.09 (the weakest level);
  3. lower ρ (less reverberation risk and fewer non-member events).

## NES verification (std build `wt/nes-std-build`, own instances)
- **Runs:**
  - the best 3 designs (from at least 2 families if available) × STD U {0.4, 0.6}, τ_rec 500, AMPA only × both models;
  - plus the robustness check for the single best design and U: all weights ×0.95 and ×1.05 (member block and background) × both models.
- **Size:** at most 16 sims. At most 3 sims per instance, at most 2 instances (about 9 cores; limit 12), restart above 10 GB, every simulation deleted.
- **Runner:** the unchanged `run_pl` path (as `p2_run`) through a wrapper that sets the member block and the background, sends SetSTD, uses **new cues `M2025b-`** (never used before) and 9 s spacing, writes `std_nes/c_cap/runs/`.
- **NES PASS (per design × U, both models):**
  - 75% ≥ 5/6 and 50% ≥ 3/6 completing-with-end (complete within 30 ms, no pyramidal spike 100–450 ms);
  - 25% 0/6 and single-cell 0/4 recruiting;
  - unrelated 0/4 recruiting;
  - constraints above.

  **PASS-strict** also requires 0 events with non-member spikes.

## Predictions (probability true)
- **Q1:** at least one flat or projected design is constraint-feasible on both models without trimming members: 85%.
- **Q2:** at least one design screen-passes in rnt_c on both models (any STD setting): 55%. If none, the most likely failure is 50% completion at stress 1.09 (the E20 fragility seen in nc_study), not silence.
- **Q3:** the worst-4 budget removes the 25% recruit: in NES, 25% recruits 0/6 for every verified design: 85%.
- **Q4:** NES PASS for ≥ 1 verified design on BOTH models: 40%. On s66666 alone: 55%.
- **Q5:** U 0.6 is better than U 0.4 for ending: 60%.
- **Q6:** robustness: the best design still passes at ×1.05 on both models: 45%; at ×0.95: 30%. 50% completion is what fails at ×0.95.
- **Q7:** PASS-strict (0 non-member events) for the best design on both models: 30%.
- **Q8:** if no design passes, what must give: 50% completion on s77777 (fewer than 3/6), not silence or the cap: 60%.

## Not done
- No NES source change beyond `nes-std-local` (no change is planned).
- No push, emails, git remote operations or Drive.
- Main NES 3156209 / API 1972355 and other workers' instances are not touched.
