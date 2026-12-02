# OVERNIGHT PLAN 2026-11-26/27: one grown network that hits Randal's goal (items 1-5)

Strategist (Opus), written 23:10-23:55 PT, before any growth or sim of this plan. Binding inputs: `ASSUMPTIONS_2026-11-26.md` (Q1-Q5 assumed answers, goal items 1-5). Every claim that depends on an assumption names it ("under Q1", ...). M = measured, E = estimated.

## 0. The bet in one paragraph
Grow **300 pyramidal + 63 interneurons** (Q1) in the largest legal disc (R 200, T 50), with the **s0009 interneuron axon** (the only grown arbor with natural length and reach ~383 um) and **pyramidal dm 1.0** (hub-rich graph, best measured lever for dense subsets). Grow three **same-seed twins that differ only in D_PP** so one of them lands at p 0.06-0.10 and one at 0.10-0.15 without a regrow. Pick a **30-100-cell memory by searching the grown graph** for the set with the highest minimum member in-degree (Q4). Program an **equal-input excitatory block** inside the caps, and stop it with the **inhib_c feedback-inhibition design** (members drive selected grown interneurons with a delay; those interneurons shunt every pyramid; GABA-per-cell uncapped under Q5). Tune on tuning cue keys, freeze, then run **once on a held-out key with GABA on and once with GABA off**. A 128-pyramidal twin set grows in parallel (ready in ~1 h) so the recall machinery is debugged and a fallback hit is possible by ~04:30, before the 300-cell net is ready.

Why this should work where K40 failed (K40: 0/6, members needed ~6 cued inputs): K40 used the *grown* inhibition (early, uncontrolled) and member weights min(6.86, 49.5/d). inhib_c showed that the *delay* of inhibition is the control knob (interneurons firing at ~6 ms let the memory complete, at ~3 ms they veto it) and that 5-11 % less excitation plus feedback inhibition gives 50 % completion and a stop within ~20 ms (C77/C66 confirmed, M). N=300 raises the searched set's minimum in-degree (LARGE, E), which narrows the 25 %-vs-50 % window problem.

## 1. Growth recipe (frozen now)
Base: K40 config (`scale_a/k40/plan_grow.json`) with the changes in bold. Generator: copy of `morph_tests2/gen_autonm_labels_mt2.py` plus a copy of bio_ranges with pyramidal max 1000 (Q1); patch the generator's own HARD_LIMITS in the copy too and **assert the copy is the one imported** (LEARNINGS). Build: nes-linefix (same as K40, so p(D) carries over).

| key | value |
|---|---|
| pyramidal / interneuron | **300 / 63** (G300); 128 / 27 (G128); 500 / 104 (G500 stretch). Ratio 0.21 = the 96:20 and 128:27 used so far (Q1: "in proportion") |
| shape.radius / thickness | **200 / 50** (hard maxima; radius raises interneuron reach, e2e C1c +9 SD) |
| days | 22 |
| minneuronseparation | 15 |
| dm.weight (pyramidal) | 1.0 (as K40) |
| all_interneuron_axons.dm_label / axondm.direction_model / direction_model | axondm / cell_attraction / segment_history_tension (as days_b, E1 fix: without direction_model the W line is silently ignored) |
| all_interneuron_axons.axondm.dm_weight (W) | 0.1078 |
| **all_interneuron_axons.B_inf / tau / E** | **37.165 / 795,517 / 0.5674** (s0009 exactly). Variant G300-b: **B_inf 33.0**, rest same (length hedge, about -6,000 um length, -9 um reach, E from days_b fit) |
| D_synmax PI / IP / II | 0.03 / 0.15 / 0.03 (interneuron limit 0.15) |
| **D_synmax PP (twins, same seed)** | G300: **0.009 / 0.015 / 0.024** -> p predicted ~0.06 / 0.09 / 0.13 (E, ±40 %). G128: **0.0125 / 0.017 / 0.028** -> ~0.08 / 0.10 / 0.15. G500: 0.012 / 0.018 -> ~0.075 / 0.10. G300-b: 0.015 |

D prediction (E): K40 p(D) at R183/T38: 0.0075 -> 0.08, 0.01 -> 0.10 (exponent ~0.78); R200/T50 has 1.49x the volume and the arbors fill the disc, so p x ~0.67 at the same D. Twins share arbors (same seed: e2e found identical segment counts), so the twin closest to target is the network; the offline D scan on the same arbors gives the exact p(D) curve. If no twin lands in band: preferred fix = regrow at the scanned D (same seed); time-pressed fix = labelled deviation (none planned).
Density: 363 cells / 6.28e6 um^3 = 58k/mm^3 (bio_ranges warning band 10-50k: warning only). G500: 96k/mm^3.

### Growth jobs (W1), all launched together ~00:15
| inst | jobs | seed | cells | est. wall (E) |
|---|---|---|---|---|
| g0 | G300 twins x3 (one batch, one seed, D per row) | 63001 | 363 | 3-9 h, central 4.5 h (K40 29-91 min at 155 cells x (363/155)^2.14 = 6.2) |
| g1 | G300-b x1 | 63002 | 363 | same |
| g2 | G128 twins x3 | 63101 | 155 | 30-90 min (K40 M) |
| g3 | G500 twins x2 (stretch) | 63201 | 605 | 9-28 h: will not finish by morning; for tomorrow |
~1.3-1.5 cores per growth -> ~13 cores; NES RSS ~2-6 GB per growth -> <= 40 GB.

## 2. Memory choice (search allowed, Q4), preregistered rule
On the Pyr->Pyr contact graph of the exact NES model that will be simulated (not the counter): for K in {30, 40, 50, 60, 80, 100} find the K-set maximising min member in-degree d_min (tie-break: mean d, then fewest members with out-hub status) by local search (`scale_a/k40/k40_pick.py` / `capacity.py` objective with **no cap on d**; >= 200 restarts; random seed recorded).
**Choose K* = the largest K with d_min >= 8; if none, the K with the highest d_min (larger K on ties).** If d_min < 6 at every K, the design cannot give a member T >= 41 nS at 6.86 nS/pair: report, and move down the ladder. One memory per network. Non-members with >= 0.25 K member inputs are listed as hub hazards (inhib_c cell 3) and monitored, not excluded.

## 3. Excitatory design within caps
**Equal-input block E(T):** for each member j with member in-degree d_j, every present member->j pair gets w = min(6.86, T/d_j) nS (contacts only, no new synapses, Dale). Non-member->member background stays as grown (0.2 G), lowered toward the 0.1 G floor only if a member's total excitatory input (programmed + background, the strict 3T reading) would exceed 49.5 nS. NMDA as inhib_c (r 1.0, same convention). Tuning variable: T in [20, 45] nS (start 34: 50 % cue ~17 nS > ~15.5 threshold, 25 % cue ~8.5 nS below it). Equalising inputs is the rule that opened the window before (LEARNINGS 76); inhib_c's lesson: run 5-11 % below the T that reverberates-and-completes without inhibition.

## 4. Inhibitory stop (inhib_c design, Q5)
- Pyr->Int AMPA: members -> selected interneurons at a x G per pair (pair <= 6.86); each interneuron's total excitatory input <= 49.5 (non-member->Int lowered toward 0.1 G if needed, inhib_c D2).
- Int->Pyr GABA: selected interneurons -> every pyramid, pair <= 6.86 nS. **Under Q5 there is no per-cell GABA cap.** Check first (W2, on G128): whether `BatchSetPrePostStrength` GABA strength can exceed 1 x G_grown (inhib_c: clipped at 1; LEVER: no bound). With s0009 arbors Int->Pyr p ~0.5 and spp ~1.6, so at weight <= 1 x G the GABA per pyramid may be only ~30-60 nS (s77777 needed ~76): if clipped, use all connected interneurons, not 8-10.
- Interneuron subset: rank by member drive; n_sel from 8 up to all. Target: first interneuron spike 4-8 ms after the first member spike (inhib_c: ~3 ms vetoes completion, ~6 ms works).
- Tuning variables: T, a, b (or GABA nS), n_sel. Start from inhib_c (a 0.3-0.8, b 0.75-1.0). Int->Int and others as grown. No STD: SetSTD count = 0 in every log. No GABA kinetics changes (not exposed).

## 5. Protocols and budgets
- **Tuning sims** (cue keys `ON26t1-`, `ON26t2-`, ...): 4 x 75 %, 4 x 50 %, 4 x 25 %, 2 unrelated, 2 blank; 3 s spacing. Budget: <= 8 per network (G128 <= 8, G300 <= 10).
- **Confirm sims** (key `ON26H-`, generated only at freeze time, never used before): 1 full, 6 x 75 %, 6 x 50 %, 6 x 25 %, 4 single-cell, 4 unrelated (0.5 K random non-members, the 50 %-cue size), 2 blank; 3 s spacing (pre-check: no slow variable in this model; scorer verifies 0 pyramidal spikes in the 1 s before each onset). One GABA-on run + one GABA-off run (all GABA weights 0, incl. Int->Int), same frozen design, same key. **Max 2 confirm attempts per network (second key `ON26H2-`), both reported, no cherry-picking.**
- Development runs on saved K40 models (`scale_a/farm/k40/i*/out/Admonishing/Models`, 128 pyr) are allowed for debugging the runner only; they are not scored and not counted.
- Every sim deleted in `finally`; one sim at a time per instance (LEARNINGS: two concurrent sims hung an instance); restart an idle instance at RSS > 10 GB.

## 6. Preregistered pass criteria ("Randal goal hit", all on ONE network = one growth + its NES model)
| item | criterion | measured by |
|---|---|---|
| 1 arbors | network mean interneuron axon length in [21,000, 59,000] um AND network mean of per-interneuron axon reach_max >= 380 um (days_b tester definitions: s0009 = 54,280 / 382.9). Ball <= 2 reported (stretch). | tester on the growth |
| 2 p | Pyr->Pyr conn prob on the simulated model in [0.02, 0.10] = **full**; (0.10, 0.15] = **fallback** (Q2) | tester/counter at the grown D |
| 3 recall (held-out key) | 75 %: >= 5/6 complete-and-end; 50 %: >= 3/6 complete-and-end; complete = >= 75 % of members spike within 30 ms of onset; end = last pyramidal spike <= 50 ms after onset and none at 100-2500 ms. 25 %, single, unrelated: 0 events with recruitment (>= 1 uncued member spike, or >= 3 non-cue pyramidal spikes); blank: 0 pyramidal spikes. Strict zero-spike reading also reported. | scorer (W3, independent of W2's) |
| 4 stop by inhibition | GABA-off run: >= 80 % of its completing events still active at 100-450 ms; GABA-on: causal chain (interneuron spike after the first member spike, before the event ends) in >= 80 % of completing events | same |
| 5 caps | every programmed pair <= 6.86 nS (all types incl. GABA); every cell's total excitatory input (programmed + background) <= 49.5 nS (Q5: GABA total reported, not capped); D_synmax PP <= 1.5, interneuron pathways <= 0.15; radius <= 200, thickness <= 50, pyramidal <= 1000 (Q1); SetSTD = 0; read-back of every programmed weight from NES, 0 mismatches | read-back audit (W3) |
**FULL HIT** = 1-5 with item 2 full. **FALLBACK HIT** = 1-5 with item 2 fallback. Anything else = MISS, reported item by item. Results are "under Q1, Q2, Q4, Q5" (Q3 only if ball is invoked).

### Predictions (E, before any run)
- G128 finishes by 02:00: 75 %. G300 finishes by 05:00: 50 %; by 07:30: 80 %. G500 by 07:30: 5 %.
- A twin lands in [0.06, 0.10]: 75 % (G300), 70 % (G128).
- Item 1 holds on G300: 70 % (risk: R200 lengthens the axon past 59,000; G300-b hedges); on G300 or G300-b: 85 %.
- Searched set d_min >= 8: G300 at p ~0.09 K 40-60: 60 %; G128 at p ~0.10: 25 %; at p ~0.15: 65 %.
- Recall passes on the held-out key given a d_min >= 8 set: 45 %. Ablation fails to stop given recall passes: 90 %.
- **Any FULL HIT by 08:00: 25 %. FULL or FALLBACK HIT: 40 %.**

## 7. Fallback ladder (bank the first hit, keep climbing)
| rung | network | expected ready |
|---|---|---|
| L0 FULL | G300 (or G300-b) twin with p in [0.06, 0.10] | sims ~04:30-07:30 |
| L1 FULL | G128 twin with p <= 0.10 | sims ~01:30-04:30 |
| L2 FALLBACK | G300 twin with p 0.10-0.15 | after L0 tuning |
| L3 FALLBACK | G128 twin with p ~0.15 | after L1 tuning (<= 4 of G128's 8 tuning sims) |
| L4 MISS, honest | best network, item-by-item scorecard + what failed | 07:30 |
| L5 tomorrow | G500 twins (p 0.075 / 0.10), K 60-100 | when grown |
Decision rules: (a) at 02:30 if G128 tuning shows no 50 % completion at any T with GABA off, drop to G128-p0.15 (L3). (b) If G300 is not grown by 05:30, spend the remaining sims on G128 (L1/L3) and keep G300 for a single frozen-design confirm (design transferred from G128, scaled by T and n_sel ratio) as soon as it lands. (c) If a twin's arbor fails item 1, switch to G300-b. (d) Hit found: run nothing new on that network; spend remaining budget on the next-higher rung.

## 8. Compute (machine shared; never touch NES 3156209, API 1972355, ports 7999/8000/8001, or 8790, or any process we did not start)
| worker | cores | RAM | ports | CPUs (pin) |
|---|---|---|---|---|
| W1 scale-a growth + search | <= 16 | <= 50 GB | 9100-9149 | 16-31 |
| W2 inhib-c recall | <= 12 (3 instances x 4) | <= 40 GB | 9400-9429 | 48-59 |
| W3 days-b check + scorer | <= 6 | <= 20 GB | 9200-9219 | 60-63 + offline |
| watcher (Haiku) | ~0 | | | |
Total <= 34-40 cores, <= 110 GB (caps: 40 cores, 200 GB). Check ports free with `ss` before binding. Stop processes by verified PID, never broad `pkill -f`.

## 9. Workstream briefs (copy-paste to workers)

### W1 -> scale-a (w1:p11): GROW + STRUCTURE + MEMORY SEARCH
Folder: `randal_reply_n/overnight/grow/`. Budget <= 16 cores, <= 50 GB, ports 9100-9149, pin CPUs 16-31.
1. Read OVERNIGHT_PLAN.md sections 1, 2, 6, 8. Write `grow/PREREG_grow.md` (copy sections 1-2 + the growth predictions; timestamp) before launching.
2. Build the generator copy with pyramidal max 1000 (bio_ranges copy + the generator's HARD_LIMITS; assert the copy is imported). Dry-run a 16+4-cell growth with the s0009 lines + R200/T50 and check the NetMorph report echoes B_inf/tau/E and W for the interneuron axons. ~15 min max.
3. Launch the 4 instances/jobs of section 1 (savemodels true). Twins: same seed, D per row. Log to `grow/PROGRESS.log` every 30 min (cores, RSS, % done).
4. On each finished growth (G128 first): tester + counter (days_b `score.py` style), D scan of Pyr->Pyr on its own arbors (0.001-0.05), Int->Pyr p/spp, arbor item 1, write `grow/cards/<name>.json` + a line in `grow/CARDS.md`. Tell W2 the model path and pyramidal/interneuron NES ids (two-region layout: read ids from the dump, never assume 0-95).
5. Memory search (section 2 rule) on the NES model graph of every twin that passes items 1-2; write `grow/memories/<name>_K*.json` (members, d per member, d_min, hub hazards, search seed). Hand K* to W2.
6. Do not stop G500; leave it running at morning with its ETA. Never run sims. Report at each growth completion and at 03:00 / 06:00.

### W2 -> inhib-c (w1:p14): RECALL WITH INHIBITORY STOP
Folder: `randal_reply_n/overnight/recall/`. Budget <= 12 cores (3 own instances x 4 cores, std build `nes-std-build`, one sim at a time each), <= 40 GB, ports 9400-9429, pin CPUs 48-59.
1. Read OVERNIGHT_PLAN.md sections 3-6 and your inhib_c README/CONFIRM. Write `recall/PREREG_recall.md` before the first counted sim: the design family E(T) + inhibition (a, b/GABA nS, n_sel), tuning protocol, budgets, confirm procedure and pass criteria exactly as section 5-6, plus your own predictions.
2. Until G128 lands: generalise `ic_run.py` to any network (ids from the dump, any K, equal-input block, interneuron selection by member drive, cap asserts incl. 3T total-excitatory and per-pair 6.86 for GABA, read-back, SetSTD=0 check). Debug on a saved K40 model (dev only, not counted). Measure sim wall time per simulated second; check whether GABA strength can exceed 1 x G_grown and report.
3. G128 (memory from W1): tuning <= 8 sims (start p <= 0.10 twin; rule 7a for moving to p 0.15). Freeze -> write the frozen design JSON + hash into PREREG addendum BEFORE generating key ON26H- -> confirm GABA on and GABA off in parallel on two instances.
4. G300: same, start from the G128 design scaled (T same, n_sel by interneuron ratio), tuning <= 10 sims, then confirm. Max 2 confirm attempts per network, all reported.
5. Output per run: `recall/runs/<net>_<design>_<key>/raw*.json` (spikes, events, programmed-weight record). Do not self-score the confirm runs as final: W3's scorer is the record; your scorer is a cross-check. Report after each confirm and at 03:00 / 06:00.

### W3 -> days-b (w1:p12): ARBOR CHECK + PREDICTIONS + INDEPENDENT SCORER/AUDITOR
Folder: `randal_reply_n/overnight/check/`. Budget <= 6 cores, <= 20 GB, ports 9200-9219 if an instance is needed, pin CPUs 60-63.
1. (by 01:00) Arbor pre-check: Randal's `sample_growth.py` (grows a few neurons, no synapses) with the s0009 interneuron axon at R200/T50, 3 seeds, and B_inf 33: mean axon length and reach_max per interneuron vs item 1. Report immediately if length > 59,000 is likely (W1 then prioritises G300-b).
2. (by 02:00) Offline predictions with the scale_a generator (`scale_a/lib.py`, `gen.py`, `capacity.py`), d **uncapped**: selected-set d_min and mean d for N in {128, 300, 500} x p in {0.06, 0.08, 0.10, 0.13, 0.15} x K in {30, 40, 50, 60, 80, 100}, 5 draws; calibrate against the three real K40 graphs (128, p 0.09-0.10: real min d 2-5). Write `check/PRED_dmin.md` (a table and one sentence: which K* the rule will likely pick).
3. (by 03:00) Independent scorer `check/score_goal.py`: input = growth card + recall raw files + NES model read-back; output = item 1-5 verdicts exactly per section 6 (incl. GABA-off ablation, causal chain, strict reading), and a caps audit that reads programmed weights back from the saved/loaded model independently of W2's record. Test it on inhib_c's C77/C77x raw files (expected PASS on items 3-4 with their 8-cell unrelated definition noted).
4. Score every confirm run as it lands; write `check/SCORECARD_overnight.md` (one table per network, hit / fallback hit / miss, assumptions named).

### Watcher (Haiku)
Every 10 min: sum %CPU and RSS of processes started by W1-W3 (ports 9100-9149, 9200-9219, 9400-9429 listeners and their children, plus worker python jobs); alert cos if > 40 cores or > 200 GB, if 3156209 or 1972355 are missing (do not act), if anything of ours binds 7999-8001/8790, if a worker's PROGRESS log is silent > 45 min, if a growth log has not changed in 60 min, or if an instance is idle with RSS > 10 GB. Never kill or restart anything; report only.

## 10. What I will check at each checkpoint (review rubric)
1. Prereg file timestamp earlier than the first counted growth/sim; held-out key absent from every file before freeze; frozen-design hash matches the confirm run.
2. Caps from read-back (not from the intended table); SetSTD = 0; GABA-per-cell reported (Q5); D values and cell counts inside the limits.
3. p and arbor numbers taken on the same growth that was simulated (no mixing twins: the twins share arbors, so item 1 is shared, but p is per twin).
4. Counted vs dev sims; tuning-budget overruns declared as deviations; no reruns of a failed confirm with the same key.
5. Wording: "under Q1/Q2/Q4/Q5"; FALLBACK not called FULL; 6 events per class is noise-level (one event matters); no claim of biological realism for the programmed weights.

## ADDENDUM 1 (2026-11-26 ~23:35, after W2's runner checks; before any counted growth result or sim)
Finding (W2, M): GABA and NMDA strengths are clipped at 1 x the pair's own grown G (b = 3 reads back as 1.0 x G). The plan's "GABA up to 6.86 nS per pair" is therefore not available. Changes:
1. **Default n_sel = all interneurons** that have >= 1 member->Int contact and Int->Pyr contacts, at b = 1 (GABA = G per pair). Narrowing the subset is now only a timing tool (inhib_c: interneurons firing at ~3 ms veto completion), not the default. Timing is set mainly by a (Pyr->Int) and rank_lo.
2. **New feasibility number on every growth card (W1):** GABA available per pyramid = sum over all interneurons of G(Int->Pyr) at weight 1, reported as median / min over the chosen memory's members. Reference: s77777 needed ~76 nS on its heaviest member to stop a 16-cell memory at ~49.5 nS excitation (inhib_c). Below ~50 nS on most members, expect stopping to fail: say so before tuning, and lower T first.
3. **Consequence for the ladder:** GABA per pyramid scales with the interneuron count (63 at G300 vs 27 at G128, same Int->Pyr p), so G300 should have ~2.3x the inhibition of G128 (E). G128 is now more likely to fail on item 4/3-stop than on completion, which makes it a weaker fallback. Priority order unchanged; if G128's available GABA is < 50 nS, spend at most 4 tuning sims on it and keep the budget for G300.
4. **NMDA clip:** NMDA = min(r x AMPA, own NMDA G), so once AMPA is programmed above G, NMDA contributes much less than in inhib_c (where pairs were below G). The T range [20, 45] stays, but the effective drive at a given T is lower than inhib_c's: start at T 38, not 34. W2 states in the PREREG addendum whether the 49.5 nS per-cell sum counts AMPA alone or AMPA + NMDA, and uses the stricter one where both fit (AMPA + NMDA as programmed).
5. AMPA is unchanged: K40 read back programmed AMPA up to 6.86 nS with 0 mismatches, so the equal-input block stands. W2 confirms this once on G128 (an AMPA pair above G reads back exactly).

## ADDENDUM 2 (2026-11-27, after G128 cards; before any G300 result or counted sim)
**Facts (M, CARDS.md):** G128 (155 cells, R200/T50, s0009 axon, dm 1.0): length 51,257 um, reach_max 363 um, so item 1 FAILS. The 44-cell pre-check gave 386, which is 2.9 seed-SD away, so this is not seed noise. Density is not the cause (days_b at 116 cells/R183 is denser and gave 383). The likely cause is the number of pyramidal cells pulling the cell_attraction axons (24 -> 128 pyramids), so **G300 (300 pyramids) is expected to be at or below 363 (E, 70 %)**. Pyr->Pyr spp is 1.9-2.4 and Int->Pyr p 0.86, spp 3.2: far above the older families. d_min: D0125 4 (K30/40), D017 6 (K30).
Labelling: G128_D0125's p 0.100 is FULL if the unrounded p is <= 0.10, otherwise fallback (W1: report 4 decimals).

### (a) Replace G300-b now with a reach hedge, "G300-R" (same instance slot; stop G300-b by its verified PID only)
- 300 + 63, R200/T50, days 22, minsep 15, dm 1.0, D PI/IP/II 0.03/0.15/0.03, new seed **63003**, **2 twins with D_PP 0.009 / 0.012** (G128 ran ~25 % hotter in p than predicted, so p is expected ~0.08 / ~0.10).
- Interneuron axon: **B_inf 33.0, tau 6.0e5, E 0.50, W (axondm.dm_weight) 0.10**.
- Rationale (E, days_b fit + pre-check): lowering tau 7.96e5 -> 6.0e5 gives reach +8 um and length +4,600; E 0.567 -> 0.50 gives +4 um and +5,500; W 0.1078 -> 0.10 gives +2-6 um (e2e: W is the strongest reach knob, lower W means longer reach); B_inf 33 gives 0 um and -8,400 (pre-check). Net at 155-cell crowding: reach ~378 +- 10, length ~53,000. **P(item 1 at 363 cells) ~ 30 %.** It is a hedge, not a fix. W 0.10 is the bottom of the sampled range: do not go lower (W1: confirm against bio_ranges and the e2e range; if 0.10 violates a hard limit, use 0.1078).
- Expected wall ~4.5-5 h from now (lower tau branches more, so maybe slower), so sims could start ~06:00 at the earliest.

### (a2) Fast reach diagnostic at 155 cells (W1, the freed G128 slot g2, 3 growths, ~40-60 min, ~4.5 cores)
128 + 27, R200/T50, D_PP 0.017 (p ~0.13, the fallback band), D others as above, seeds 63111-63113:
- V1 = the G300-R axon (B 33, tau 6.0e5, E 0.50, W 0.10)
- V2 = s0009 axon with W 0.10 only
- V3 = s0009 axon with pyramidal dm 0.13 (tests the dm/pyramid-pull hypothesis)
Purpose: (i) learn which lever restores reach at a realistic cell count (for the morning report and G500/tomorrow); (ii) **any V that passes item 1 becomes a FALLBACK-rung network** (128 cells, p ~0.13). If so, W1 runs the memory search on it and W2 may switch the G128 machinery test to it.
W1 core total after this: G300 ~4.5 + G300-R ~3 + G500 ~3 + diagnostic ~4.5 = ~15 (<= 16).

### (b) W2 on G128: tune on G128_D017, K30 (d_min 6) as a machinery and transfer test (<= 4 tuning sims)
Goal: calibrate T / a / n_sel and check that the stop works with clipped GABA (median 62 nS per pyramid, min 14: report the GABA on members). Equal-input T is capped at 6.86 x d_min = 41 nS. It is not a hit candidate (item 1 fails). If tuning passes, run ONE confirm pair (key ON26H-, GABA on/off) to record items 2-5 for the scorecard as "items 2-5 on a network that fails item 1". After that the budget goes to G300 / G300-R / any passing V network. Skip D0125 (d_min 4 is below the design floor of 6).
### Ladder update
L0 is now G300-R or G300 *only if* their measured reach is >= 380. If neither passes item 1, the best honest result tonight is a MISS on item 1 with items 2-5 shown. Report reach as measured, never ">= ~380" by rounding (Q3 says ~380; 363-375 is not ~380, and we say so).

## ADDENDUM 3 (2026-11-27, after G128_D017 tuning 4/4; before any G300 sim)
**Problem (M, W2):** grown Pyr->Int p is 0.86, so a 50 % cue alone drives interneurons to their first spike at 3.0-4.7 ms whatever a is, which vetoes completion (50 %: 1/16). Interneurons 0 and 25 carry 127 / 105 nS of as-built AMPA. **That is also an item-5 violation:** the cap is per cell for every cell, interneurons included. The 0.1 G floor is our own convention, not one of Randal's rules (ASSUMPTIONS lists only the 6.86 pair and 49.5 cell caps), so it gives way to the cap.

**G300 recall design family "EQ2" (frozen as a family now; W2 adds it to PREREG_recall.md before the first G300 sim):**
1. **Cap compliance on every interneuron (mandatory):** scale each interneuron's non-member Pyr->Int inputs uniformly so that its total excitatory input (AMPA + NMDA, programmed + as built) is <= 49.5 nS. No 0.1 G floor (declared deviation from our own convention); keep each contact > 0 (>= 0.01 G, Dale, no synapse removed). Also apply the strict cap to every pyramid (already done for members; check non-members too).
2. **Equal member drive to interneurons, M nS (the delay knob):** for each interneuron with member contacts, set member->int pairs to min(G, 6.86, M / d_int) (weight <= 1 x G as clipped), with d_int = its number of member inputs. A 50 % cue then gives ~M/2 and full recall ~M, so interneurons fire only once most members have fired. Tune M in [14, 40] nS (start 24). Interneurons whose clipped member drive can't reach M/2 are left at what they get.
3. Excitation: E(T) as before, T in [24, 41] (start: the G128 best T).
4. GABA: every interneuron -> every pyramid at b x G, b in {0.5, 0.75, 1.0} (start 1.0). Option (i), zeroing the GABA of individual "hot" interneurons, is allowed only as a tuning step when one interneuron still fires < 4 ms after rule 2. Option (iii), selection by measured latency, is allowed on tuning keys only, and the selection is frozen in the design JSON.
5. Tuning target: first interneuron spike >= 5 ms after the first member spike on 50 % cues, with 75 %/50 % complete-and-end. Rule: if 50 % is vetoed, lower M; if events reverberate, raise M or b; lower T last.
**Budget:** a declared deviation of **+3 sims on G128_D017** (not hit candidates, item 1 fails) to test EQ2 now while G300 grows, then **G300 / G300-R <= 10 tuning sims each**, confirm per section 5 (max 2 attempts). The scorer's item-5 audit (W3) must list every interneuron's total excitatory input. The 4 G128 tuning sims broke the cap on interneurons 0/25 (as built): they are tuning only, never cited as cap-compliant.
6. **(Added after checkpoint 5, before any G300 sim) GABA-off gate first.** The first G300 / G300-R tuning sim is GABA-OFF at the starting T. Gate: >= 80 % of completing events are still active at 100-450 ms. If the gate fails (events end by exhaustion), raise T toward the cap, or pick the K with a higher d_min, and repeat the GABA-off check before tuning M or b. These sims count in the 10-sim budget. Any later T change needs one more GABA-off check before freezing. Reason: the G128 M16/M20 events ended in ~6 ms, partly without any interneuron spike, so item 4 could fail even with recall passing.

## ADDENDUM 4 (2026-11-27, after reach diagnostics V1-V3; URGENT re-plan)
**Facts (M):** V2 (s0009 axon + W 0.10, 128+27, seed of V2, D_PP 0.017): length 51,494, reach 383 -> **item 1 PASS**; p 0.104 (fallback). V1 (tau/E changes): length 72,900 -> FAIL. V3 (dm 0.13): reach 369 -> FAIL. So W is the reach lever, W does not move length, and tau/E overshoot length. Caveat: one seed each (seed SD ~8 um), so V2's +20 um over G128 is partly W and maybe partly seed.
**Decisions:**
(a) **Stop G300-R** (verified PID). Launch **G300-W**: G300 recipe with the s0009 axon and **W 0.10** (B_inf 37.165, tau 795,517, E 0.5674), seed **63004**, twins **D_PP 0.010 / 0.013** (p ~0.08 / ~0.10). W stays at 0.10, the bottom of the sampled range. Going lower is not done tonight: it is an extrapolation, and possibly under the dm-weight hard limit. P(item 1 at 300 pyramids) ~45 % (crowding could cost another 10-20 um). Ready ~06:15; GABA-off gate + <= 6 tuning sims + confirm, so a result ~08:00-08:30.
(b) **Yes: V2 twins with the same seed and same arbors** (item 1 identical, check that reach/length reproduce exactly). **Pick D_PP from V2's own offline D scan** for p = 0.090 and 0.097 (expected ~0.014 / 0.0155). Ready in ~40 min. W1 runs the memory search on V2 (p 0.104) and both twins at once.
   **W2 priority from now:** the V2-family network with the highest d_min >= 6 (prefer the full-band twin when its d_min >= 6, else V2 at 0.104 = fallback). Budget <= 8 sims: GABA-off gate first, then EQ2 tuning starting from G128's M20 / T best, then one confirm pair. This is the earliest realistic hit (~05:00-06:00).
(c) **Stop G500** (verified PID). It uses W 0.1078 and would fail item 1, and it cannot finish by morning. Relaunch tomorrow with W 0.10. **Keep G300** (W 0.1078, ~363 expected): it will land ~05:00 and serves as the 300-cell transfer test of EQ2 and d_min (items 2-5), with <= 3 sims, after V2.
Cores: about -6 (G300-R, G500) +3 (G300-W) +3 for 40 min (V2 twins), so W1 stays <= 16.
**Ladder now:** L1' = V2-twin full (128 cells, p <= 0.10) | L3' = V2 at 0.104 fallback | L0 = G300-W (if reach >= 380) | G300 = items 2-5 only.

## ADDENDUM 5 (2026-11-27, after V2 memory search; before any V2 sim)
1. **The search objective is a deviation from section 2 and must be redone.** Section 2 preregistered "maximise d_min, no cap"; W1 optimised sum min(d, 10). W3 re-runs `lib.best_set` (maximise d_min, tie-break mean d, >= 200 restarts, seed recorded) on V2 and both full-band twins now, and later on G300 / G300-W. W1 runs its own search with the preregistered objective as a cross-check. The higher d_min of the two is used, both are reported, and W1 logs the deviation. Also report, as diagnostic only, the 20th-percentile member d (the >= 75 %-completion criterion tolerates a weak tail; the choice rule stays d_min).
2. **K < 30 is not used for a FULL hit.** Q2's assumed answer pairs p <= 0.10 with 30-100-cell memories. At p 0.10-0.15 (fallback) Q2 does not fix K, so K 16-24 is allowed there, labelled "fallback p, K < 30". Expect no gain: smaller sets have lower d_min at a fixed p (scale_a: 8-sets need p ~0.25).
3. **Yes: grow V2 twins now at a higher D (same seed, identical arbors)**, D_PP from V2's own D scan for **p 0.140 and 0.150** (<= 0.15, both FALLBACK). G128 at p 0.13 had d_min 6 at K30 even with the weak objective. ~40 min. The full-band twins (0.090 / 0.097) finish as planned (cheap) but get no sims unless the new search gives d_min >= 6.
**W2 order:** (i) the V2 network (any twin) with d_min >= 6 and the lowest p; (ii) otherwise wait for the p 0.14/0.15 twins. Budget unchanged (<= 8, GABA-off gate first).
**Honest outlook:** a FULL hit now rests on G300-W having both reach >= 380 and d_min >= 6 at p <= 0.10 (~15 %). The likeliest best result tonight is a FALLBACK hit on a 128-cell V2 twin at p 0.14-0.15 (~30 %).

## ADDENDUM 6 (2026-11-27, accepted before any V2-family sim; a declared change to the section 2 selection rule)
Verdict: principled, not goal-post moving, because (1) the pass criteria (items 3-4, ">= 75 % of members") are unchanged, (2) it is fixed before any recall result on these networks, and (3) it applies to every remaining network (V2 family, G300, G300-W). The memory is still the full K-set: cues are drawn from all K members, and the scorer counts all K.
**Rule:** maximise d at rank ceil(0.2 K) from the bottom (the 20th percentile, which leaves 5 % slack under the 25 % allowed to miss), tie-break mean d. K* = the largest K in {30, 40, 50, 60, 80, 100} with p20-d >= 8, else the K with the highest p20-d; floor 6. W3 runs `lib.best_set` with this objective (>= 200 restarts, seed recorded) on the V2 p 0.14 / 0.15 twins first, then V2 / the full-band twins, then G300 / G300-W. W1 cross-checks.
**Reporting (mandatory):** d_min, the number of members with d < 6, and per member P(fire) over the confirm events. The scorecard states "completion = >= 75 % of members; X of K weak members rarely or never fire", and also gives the strict all-member completion.

## ADDENDUM 7 (2026-11-27, strategist; PROPOSED, needs John's approval; nothing run): one fix round for the G300W 25 % leak
**What happened (M, from the raw files; `overnight/add7/leak.py` -> `leak_out.txt`):** in f1 the leaking members are 206 / 283 (event p25 10) and 93 (p25 18); in tuning t1-t4 / w1y they are 108, 167, 87 and 278. Each one gets **20.7-31.3 nS of direct input from the cued members** (8-13 cued inputs; d 14-31, i.e. typical members, **not hubs** and not low-d ones), spikes at 4.7-7.1 ms, and **no interneuron fires in any 25 % event within 30 ms** (M 14-28). Pooled over the 10 distinct 25 % events: uncued members with cued input < 20 nS: 0 of 710 fire; 20-24 nS: 5 of 33; >= 28 nS: 2 of 2. In 50 % events, 44-50 uncued members fire before the first interneuron (7-10 ms), while completion needs only 25: **the 50 % cue has a large surplus; the 25 % tail is binomial cue overlap.**
**Levers weighed:**
- Raise Pyr->Int drive: **rejected by data.** t2 (M 28) leaked the same members (interneurons do not fire on 25 % cues before 7 ms), and its earlier inhibition cut 50 % recruitment from ~47 to ~34. Firing interneurons before 4.7 ms would need drive that also vetoes 50 % completion (the G128 failure).
- Cap the hub members' input: **rejected.** The leakers are typical-d members, and the equal-input block already gives every member the same T.
- **Lower T uniformly: chosen.** It scales every cued input. The 50 % surplus absorbs it, and the GABA-off reverberation should survive, since a fully active memory gives each member ~T > threshold.
**Model (frozen now, `overnight/add7/model.py`):** threshold cascade on the real f1 member matrix, logistic P(fire | input) with threshold theta and slope 2 nS, calibrated on the 25 % data (theta 26-28 fits). Predicted P(confirm passes items 3) = P(0 leaks in 6 x 25 %) x P(>= 3/6 complete at 50 %): theta 26: T 32 0.46, T 31 0.50, T 33 0.32; theta 27: T 32 0.56, T 33 0.50; theta 28: T 33 0.60, T 32 0.30. T 41 (as run): 0.02-0.34. So the optimum is T ~31-33, but it depends on theta, which tuning must pin down.
**Round (<= 4 sims; G300W confirm attempt 2 of 2, the last; f1 stays on record as a MISS on the strict 25 % rule):**
1. Tuning, 2 sims in parallel, **GABA OFF** (the 25 % leak and the 30-ms completion are identical with GABA on and off in f1/f1x, because interneurons fire only after ~10 ms; GABA-off sims also serve as the rule-6 gate): **u1 T 34, u2 T 31**, otherwise f1's design (eq2, M 14, b 0.75, pair_rule combined; the M and b are irrelevant with GABA off). Protocol "leak": 12 x 25 %, 6 x 50 %, 2 x 75 %, 1 blank, 3 s spacing, fresh key **ON27u-** (~65 s simulated, ~1.6-2 h wall).
2. Freeze rule (mechanical): refit theta by maximum likelihood with `model.py` on u1 + u2 (25 % direct firing and 50 % recruitment), then T* = argmax predicted pass over T in {31.0, 31.5, ..., 34.0}. Freeze f2 = {eq2, T*, M 14, b 0.75, pair_rule combined} and f2x (GABA off). T* >= 31 is covered by the gate: if u2 (T 31) reverberates in >= 80 % of its completing events, every higher T does. **Stop without confirming** if u2 fails the gate, or if neither u1 nor u2 has 50 % >= 4/6 complete, or if both leak in >= 4/12 events. Then report.
3. Confirm pair f2 / f2x in parallel, fresh key **ON27G-** (generated only after the hashes are written), confirm protocol unchanged (~2.1 h). Scoring rules unchanged: 25 % recruitment = >= 1 uncued member spike. No relaxation.
Total ~4-4.5 h wall, 4 instances x 1 core, RAM as before.
**Predictions:** u2 passes the gate (GABA off, T 31): 80 %. The tuning picks T* in 31.5-33: 70 %. The confirm pair passes all items: **40 %** (the model says ~50 % at the optimum, minus the theta-fit error and NES-vs-model gap). Most likely failure mode: 1 leak in 6 x 25 % (35 %); the 50 % cue falling below 3/6: 10 %; item 4 (no reverberation with GABA off at T*): 5 %.
**Scorecard correction (W3, no rerun needed):** item 1 is scored against "reach >= 390". The goal (ASSUMPTIONS item 1) is **>= 380**, so G300W_D013 (382.4 um, 53,303 um) and V2T140 (383.3) **PASS item 1**; ball <= 2 stays a missed stretch target. Please fix the label. As it stands, f1 meets items 1, 2 (FULL band), 4 and 5, and item 3 except the strict 25 % rule (2 of 6 events with 1-2 uncued member spikes).
