# PREREG R1: grow H′ (H recipe + Int→Pyr D_synmax 0.40), apply COMP-09 step 1, score with STEP1 v4

Written 2026-12-15, before any H′ growth. Not run yet: it starts when the new NES and API (current master with the delay fix), the tester on main and John's own login are up. Plan: `AUTOASSOC_PLAN_2026-12-15.md` §1 and §5 (R0, R1, D1), approved by John (option A, 2026-12-15). PROTOCOL v2.0.1 steps 0 and 6.

Status:
- COMP-09 rule: **Randal provisional (2026-12-15)**.
- D_IP 0.40 / 0.45, the reading of A-09 as permission to exceed the old 0.15 maximum, and the implementation: **John's proposal, not approved**.
- Before R1 spends growths, John decides whether to ask Randal to confirm D_IP > 0.15 first. That is decision R1-0, recorded in `DEVIATIONS.md` if the answer changes the recipe.

## 1. Preconditions: R0 smoke test, on the new stack, before the first growth
All on a small model, 1–2 sims. Results go into `R0_SMOKE.md` before R1 starts.
1. The NES and API build commits are recorded (NES master with the delay fix; memory note: fixed in master ba758ff6a). John's own login. Default storage `/var/lib/BrainGenix/NES`, with no `Output_BasePath` rewrite.
2. A route sets the GABA weight per pair or per receptor type to 1 without zeroing NMDA or changing AMPA. Read back every Int→X receptor group.
3. `SaveModel` after the weight change stores weight 1. The tester on main reads it: `g_in.pyramidal.from.interneuron` equals contacts × 0.8 nS.
4. A grown synapse's delay reads back about 1.1 ms (delay fix active).
5. The conversion weight is still 0.2, or is now a parameter. If it is a parameter, R1 uses it, and that is recorded as a deviation from the plan's route.
6. A per-pair prune or STDP-block route exists, or not (needed by CAP-03b in O-1; not by R1).

If 2 or 3 fails, R1 still grows, but B-05 is scored offline from the stored contacts × 0.8 nS, labelled, and the route goes to John and Randal.

## 2. Recipe and runs
- **H recipe** (`combo_h/PREREG.md`): 128 pyramids + 18 interneurons, R200/T50, 22 days, pyr1.tuft.B_inf 10.5, all_interneuron_dendrites.B_inf 5.5, V2/G300W s0009 axon recipe, D_synmax PP 0.017 / PI 0.03 / II 0.03.
- **Changed:** Int→Pyr D_synmax 0.15 → **0.40**. No other parameter line is added or changed (an extra line reshuffles axon growth, LEARNINGS Nov 23).
- **Seeds:** 63121, 63122, 63123 (H′1–3). Budget: 3 growths plus 2 reruns for failed growths only. Fallback D_IP 0.45 (3 more growths) only under rule D1.
- **Infrastructure:**
  - own NES + API instance (≤ 8 cores, pinned, nice), started and stopped by a trap;
  - API Timeout_ms 600000;
  - completion checked from the files: `.synapses`, the neuron count of 146, "Runs completed", and the saved NES model. The runner's return code is not proof.
- **After growth**, for each seed:
  1. load the NES model;
  2. set every GABA receptor group's weight to 1 (route from R0), read back, save as `H′n_w1`.

## 3. Scoring
- **Tester:** the tester on main, found through `REALISM_TESTER_DIR` or `rt_dir.py`, with `--profile ca3_verified --step1 randal_dec6/STEP1_ASSUMPTIONS_v4.json`. Run twice:
  - on the Netmorph folder (A gates);
  - on the saved `H′n_w1` model with `--format nes --cell-types <Netmorph folder>` (B-05 and the g measures).
- **Offline:**
  - A-09 contacts per pair (mean, p90, share above 12), Int→Pyr p;
  - Pyr→Pyr p and synapses per pair against H, same seed;
  - per-pyramid excitatory weight-1 load (feeds O-1 and CAP-03).
- **Cost log:** one row per growth and per load, in `autoassoc_plan/COST_LOG.csv`.

## 4. Feasibility check (PROTOCOL v2 G1), done before freezing
- Offline candidate scan on the H growths (`dscan_ip_h.py`, `dscan_H*.log`, E), D_IP 0.40, weight 1:
  - B-05 mean 99.8 / 98.7 / 94.8 nS, p10 34.2 / 36.6 / 41.6;
  - A-09 mean 7.38 / 7.31 / 7.04;
  - pairs above 12: 16.8 / 16.8 / 15.4 %.
- The other gates passed on H (M, combo_h), and D_IP does not touch the morphology parameters.
- So a design exists that passes every gate jointly. Nothing to fix before freezing.

## 5. Predictions (confidence)
1. All 3 growths complete without rerun (80 %).
2. B-05 mean in 84–140 nS on 3 of 3 seeds (75 %). Each seed's mean within ±10 % of its scan value (95–100 nS) (60 %).
3. B-05 p10 in 28–48 nS on every seed (65 %).
4. Int→Pyr p 0.92–0.96, A-09 mean 6.5–8.0 contacts per pair, share of pairs above 12 between 10 and 22 % (70 %).
5. A-01, A-03, A-05, A-06 and A-08 (PP and PI) pass on 3 of 3 seeds (80 %).
6. Pyr→Pyr p and synapses per pair within ±5 % of H on the same seed (60 %; the same seed can grow a slightly different arbor, LEARNINGS Nov 18).
7. Growth wall time ≤ 1 h for the 3 seeds on 2 instances (70 %).

## 6. Decision rule D1 (fixed now)
- B-05 in band on 3 of 3 seeds and every other gate passing → R1 done; go to O-1 and R2.
- B-05 below 84 nS on any seed → regrow all 3 seeds at D_IP 0.45 (one round only).
- Still failing at 0.45, or an A gate broken by the change → stop. Report the profile route (COMP-09 step 3: declared B-09 range change) to John for Randal. No further knob search.
- B-05 above 140 nS on any seed → report it; no regrowth (not predicted).

## 7. Limits
3 seeds, one setting. The B-05 prediction rests on the candidate-scan extrapolation. R1 says nothing about dynamics: the weight-1 stop test is R2.

## 8. Frozen files (sha256, first 12)
See `PREREG_R1.sha` and the git commit containing this file. Inputs: `dscan_ip_h.py`, `dscan_H1.log`, `dscan_H2.log`, `dscan_H3.log`, `randal_dec6/STEP1_ASSUMPTIONS_v4.json`.
