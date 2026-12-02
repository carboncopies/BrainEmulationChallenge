# CONFIRM: held-out run of the passing designs (cue key M2026c-, never used; prereg `CONFIRM_PREREG.md`, written before the sims)

4 sims (C77, C66, C77x, C66x), own instances, no STD (0 SetSTD in the logs), caps as before, all sims deleted, instances stopped, no 94xx listeners. Designs frozen as run: C77 = I77c = I77k parameters (s77777); C66 = I66d = I66k parameters (s66666). Only the cue key (and GABA on/off) differ.

| run | GABA | 75% ce | 50% ce | 25% / single / unrel / blank recruit | median / max last pyramidal spike (completing) | completing events still active 100-450 ms | 1st interneuron | causal chain | spikes/member |
|---|---|---|---|---|---|---|---|---|---|
| C77 (s77777) | on | 6/6 | **5/6** | 0/6, 0/4, 0/4, 0/2 | 18.1 / 96.9 ms | 0/13 | 5.9 ms | 12/13 | 4.1 |
| C77x | OFF | 0/6 | 0/6 | silent | 350 / 399 ms | **13/13** | | | 30.8 |
| C66 (s66666) | on | 6/6 | **6/6** | 0/6, 0/4, 0/4, 0/2 | 9.1 / 11.3 ms | 0/13 | 3.5 ms | 13/13 | 1.4 |
| C66x | OFF | 0/6 | 0/6 | silent | 408 / 430 ms | **13/13** | | | 32.4 |

Preregistered criteria 1-7: **C77 PASS, C66 PASS** (`verdicts_ic.json`). The 5/6 on C77's 50% cues is one event that ended at 97 ms (completed, but > 50 ms).

## What is confirmed (plain statement)
- On a cue set that no design choice ever saw, both frozen designs complete from 75 % and 50 % cues (>= 75 % of members) and stop within ~20 ms (one event 97 ms), with 25 %, single-cell, unrelated and blank cues silent. With every GABA weight set to 0 the same design and cues never stop (13/13 events reverberate, 350-408 ms median). So in these two networks it is the feedback inhibition that ends the activity. The four earlier PASS verdicts (I77c, I77k, I66d, I66k) are now backed by this independent run; they are the same two parameter sets.
- **Not confirmed / still limits:** 6 events per class, one assembly per network, one fresh cue set. The excitation was lowered 5-11 % during tuning (D3), so the claim is "this inhibition plus this excitation", not "inhibition at the original excitation" (I77 and I66 at F(11, 2.6) failed). On s66666 completion is >= 75 % but not all members (strict all-member 0/6: 1.4 spikes/member; the GABA-off run recruits all 17), so inhibition shortens the recall. On s77777 the GABA total on the heaviest member is 75.9 nS; with 49.5 nS enforced on GABA the design fails (I77d, not rerun). x0.8 robustness not run (per instruction).

## Predictions, scored
C1 both pass (70 %, 55 %): right, right. C2 ablation >= 80 % reverberates: right (100 %). C3 50 % >= 3/6: right (5/6, 6/6). C4 median end <= 25 ms: right (18.1, 9.1). C5 silent: right. C6 both confirmed (40 %): right.
