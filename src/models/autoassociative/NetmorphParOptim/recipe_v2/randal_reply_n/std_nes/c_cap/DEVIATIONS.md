# Deviations from PREREGISTRATION_cap.md

- **C0 (preregistered option used, noted for clarity): s77777 hub cell 3 trimmed (16-cell memory).** Its non-member background at the 0.1·G box floor is already 47.4 nS, which leaves 2.1 nS of the 49.5 nS cap for its whole in-assembly input. Under the cap it can never be recruited (threshold cascade 75%: 0.78 with it kept, the misses all being cell 3). It is dropped as allowed by "Designs 3". Cues on s77777 are drawn from the 16 members (75% = 12, 50% = 8, 25% = 4 cells).
- **C1 (design rule changed after the first screen, before any NES run):**
  - The preregistration gave dropped cells member → dropped weights of 0.2·G (default). In the first screen (`screen_v1_dropcol02.json`), the dropped cell 3 then fired in about 50 of 104 events per run: it is a non-member spike, which would fail the strict criterion. That was the only change.
  - **Changed:** member → dropped = 0.1·G (the same box floor). The members' own inputs are unaffected.
  - Test: cell 3 then fires in 0/80 events at stress 1.09 and 1.15 and in 4/80 at 1.21; completion is unchanged within 1 event.
  - The full screen was re-run with the change (`screen.json`); the ranking and picks were the same as in v1.
- **C2 (setup error, no data affected):** my instances k0/k1 had model symlinks for s66666 and s33333 only. The first 4 s77777 NES runs failed at ModelLoad (TaskStatus 3). Each deleted its simulation in `finally` (logs in `logs/pass1_failed/`). The s77777 model symlink was added (and to `make_inst.sh`), and the missing runs were re-queued by a second queue pass (`queue.log`; first pass `queue_pass1.log`).
- **C3 (picks, as preregistered but worth noting):** only the flat family survived the screen; the projected-E20 family fails 50% completion (`screen.json`). So the 3 NES designs are all flat: F(11, 2.6), F(10, 2.6), F(10, 2.8). The last two are near-twins (the rule's tie-break). "From ≥ 2 families if available" could not be met.
- **C4 (post hoc, exploratory; NOT preregistered; 4 extra NES sims, total 20 + 4 failed starts):**
  - **Why:** the preregistered round failed on s66666 only. Every nominal design reverberated about 400 ms (17–19 spikes per member), while ×0.95 ended events (≤ 83 ms). In all 13 completing events of both runs one non-member, cell 30, fired. The reduced model has no non-member pyramids and could not see this.
  - **Rule tried (inside the box):** member → non-member pyramid AMPA at the 0.1·G floor (was 0.2·G as built; `C_NMOUT=0.1`). Member → cell 30 drops from about 12.7 to 6.4 nS. Member inputs and the cap are unaffected.
  - **Round 2:** F(11, 2.6) and F(10.45, 2.47) (the box-respecting equivalent of F(11, 2.6) × 0.95) × both models, U 0.6, τ_rec 500, the same M2025b cues (`jobs_round2.txt`).
  - **Status:** these runs were chosen after seeing NES results on the same cues, so they are reported separately and are NOT a held-out test.
