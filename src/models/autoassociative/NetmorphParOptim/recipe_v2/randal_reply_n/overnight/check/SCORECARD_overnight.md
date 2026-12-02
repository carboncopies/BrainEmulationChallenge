# SCORECARD_overnight (W3 independent scorer, score_goal.py)

## FINAL SUMMARY (all under assumptions Q1-Q5; item 1 at the 380 um goal, Q3)

| Network (p) | Attempt | Verdict | Why |
|---|---|---|---|
| V2T140 (p 0.141, fallback band) | 1 (c1/c1x, ON26H) | **FALLBACK HIT, with a cap flag** | items 1-4 pass; 24 pairs had AMPA+NMDA 7.41-7.96 nS combined (fails if the 6.86 cap is combined) |
| V2T140 | 2 (c2/c2x, ON26H2) | **FALLBACK HIT** | all 5 items pass with pairs read as AMPA+NMDA combined (max 6.86); 25 % cue 0/6 recruit both ways |
| G300W_D013 (p 0.096, FULL band) | f1 (ON27F) | **MISS** | item 3: 25 % cue recruits 2/6 (events p25 10, p25 18) |
| G300W_D013 | f2 (ON27G) | **MISS** | item 3: 25 % cue recruits 1/6 (event p25 26, member 176 once at 7.875 ms); everything else passes |

- Item 1 PASS for both networks (reach 383.3 and 382.4 >= 380); ball <= 2 is a missed stretch target (7.77, 9.23).
- Items 2, 4, 5 pass in all four attempts; caps audited independently from readback.json with pairs combined (c1 excepted, see flag).
- Memory: V2T140 d_min 3, p20-d 7, 3 members d<6 (floor met, weak); G300W d_min 6, p20-d 12, 0 members d<6.
- The only FULL-band candidate misses on one or two stray uncued spikes at the 25 % cue (recall rule: zero recruiting events). No hit under the full-band rule was recorded; the only hits are V2T140 in the fallback band.
- Limits: read-back is W2's file (the combined-pair/cell audit is recomputed independently from it); the scorer's chain definition differs from W2's rc_score; V2T140 members have weak connectivity.

---

## G300W_D013 confirm attempt 2 (f2 GABA on / f2x GABA off, key ON27G): **MISS on item 3 (25 % cue recruits 1/6). FULL band (p 0.096), under assumptions Q1-Q5**

Hash: designs_G300W.json[f2] = 21e2e4e9efb6184f, [f2x] = 744acebbd4dbf1f1. Both equal frozen/G300W_f2.sha and _f2x.sha (written 14:19:07) and the design_hash in each raw file. MATCH. Output: scores_goal/G300W_f2/.

| Item | Result | Verdict |
|---|---|---|
| 1 growth | same network: length 53,303 um, reach 382.4 um (goal >=380, Q3), ball 9.23 (stretch <=2, missed) | **PASS** |
| 2 p | 0.0963 | FULL band |
| 3 recall | K 100. 75 % cue 6/6, 50 % cue 6/6, full 1/1; blank 0/2 pyramidal spikes; last spike median 10.6 ms, max 15.7 ms; strict all-member completion 3/13; no pre-onset spikes | recall passes |
| 3, 25 % cue, two ways | **No completion: 0/6. Recruitment (uncued member spike): 1/6** (event p25 26, t = 78,020 ms). **Strict zero spikes: 5/6 clean, 1/6 not** (same event). Single-cell 0/4, unrelated 0/4 both ways | **FAIL: rule is 0 recruiting events** |
| 4 GABA | GABA on: chain 13/13, 0/13 active at 100+ ms, first interneuron spike median 7.4 ms. GABA off: 13/13 completing events active 100-450 ms; in the GABA-off run the same p25 26 event has no uncued spike | pass |
| 5 caps | see audit | pass |

### inhib-c's claim (25 % strict 5/6, member 176 once at 7.88 ms in p25 26): **CONFIRMED**
From the raw spike table: in the GABA-on event p25 26 (cue of 25 members, 78,020 ms) exactly one non-cue pyramidal cell fires in the first 100 ms: **member 176 at 7.875 ms**. No other uncued spike. The other five 25 % events have only the 25 cued spikes (last spike 1.5 ms). So strict = 5/6 clean, 1/6 recruiting; my "recruit 1/6" is the same count. 176 is a stored member, so under the rule it counts as recruitment; it is one spike and the pattern does not complete (26 of 100 members fire).

### Independent cap audit from readback.json (AMPA+NMDA combined)
- f2: 25,825 pairs; max AMPA+NMDA **5.7167**, 0 pairs above 6.86; max GABA 6.86; 134 cells with programmed excitation, max 49.5001, 0 above 49.501; effective = intended on every row.
- f2x: 27,214 pairs, same (GABA all 0 as designed). SetSTD 0. Growth limits ok. W2 record agrees (0 combined pairs over, 0 cells over, 0 mismatches with the scorer's totals).
- Programmed AMPA pair max is 5.17 nS (f1 was 6.31): the design lowered member weights.

### Memory
d_min 6, 0 members with d<6, p20-d 12 (same memory as f1). 2 of 100 members (71, 339) fire in <25 % of uncued events.

---

> **Note (item 1 label fix, no rerun):** the goal is reach >= 380 um under Q3 (ASSUMPTIONS_2026-11-26.md), not 390. Item 1 is PASS for G300W_D013 (382.4) and V2T140 (383.3); ball <= 2 stays a missed stretch target (9.23 and 7.77). The 390 wording in the earlier tables and in my earlier reports was a label error. score_goal.py's threshold is 380 (its item-1 `ok` was already True at 380 in every run, so no score changed); the 390 appeared only in the scorecard text. Item-3 verdicts are untouched.

## G300W_D013 confirm f1 (GABA on) / f1x (GABA off), key ON27F: **MISS on item 3 (25 % cue recruits 2/6). Network is in the FULL p band (0.096), under assumptions Q1-Q5**

Not a FULL HIT: item 3 fails the 25 % rule. Items 1, 2, 4 and 5 pass.

Design hash: designs_G300W.json[f1] = 442a30d6c7bbd783, [f1x] = b48d75834540a0cd. Both equal frozen/G300W_f1.sha and _f1x.sha (written 10:40:29) and the design_hash stored in each raw file. MATCH. Scored with `--net G300W_D013` (card name). Full output: scores_goal/G300W_f1/.

| Item | Result | Verdict |
|---|---|---|
| 1 growth | length 53,303 um, reach 382.4 um (goal >=380, Q3), ball_index.axon.interneuron 9.23 (stretch target <=2, missed); R200/T50, 300 pyr, D_PP 0.013, D_PI/D_II 0.03, D_IP 0.15 | **PASS** (length in 21k-59k, reach >= 380); ball <= 2 stretch target missed |
| 2 p | 0.0963 | **FULL band [0.02, 0.10]** |
| 3 recall | K = 100 members. 75 % cue 6/6 complete+end, 50 % cue 6/6, full cue 1/1; blank 0/2 pyramidal spikes; last spike median 12.4 ms, max 14.5 ms; no pre-onset spikes; strict all-member completion 5/13 | recall passes |
| 3, 25 % cue, two ways | **No completion: 0/6 complete, but recruitment (uncued member spike) in 2/6** (events p25 10 and p25 18 at t = 30,020 and 54,020 ms; 27 and 26 members fired within 30 ms against 25 cued; last spike 7.1 and 4.7 ms). **Strict zero spikes: 2/6 events have uncued spikes, 4/6 have none.** Single-cell 0/4 and unrelated 0/4 both ways | **FAIL: rule is 0 recruiting events** |
| 4 GABA | GABA on: chain 13/13, 0/13 active at 100+ ms, first interneuron spike median 7.1 ms. GABA off: 13/13 completing events active 100-450 ms | pass |
| 5 caps | see audit | pass |

### Independent cap audit from readback.json (pairs = AMPA+NMDA combined)
- f1: 26,613 pairs; max AMPA+NMDA 6.86, **0 pairs above 6.86**; max GABA 6.86. 134 cells with programmed excitation, max 49.5001, 0 above 49.501; effective = intended on every row.
- f1x: 28,002 pairs, same result (GABA all 0 as designed); 134 cells, max 49.5001, 0 above.
- SetSTD 0. Growth limits ok. W2's record agrees (0 combined pairs over, 0 cells over). Floating-point excess 0.0001 to 0.0067 nS on cells at the cap, inside the 0.05 tolerance; strict count of cells above 49.5 is 84 from rounding only.
- Scorer cell totals for member 71: 43.30 vs W2 record 46.44 (scorer lower, safe side; the same unexplained gap as V2T140 c2).

### Memory (independent, from the contact graph)
d_min 6, 0 members with d<6, mean d 25.0, p20-d 12. Memory quality passes. Only 2 of 100 members (ids 71, 339) fire in <25 % of uncued events.

### Reading
The 25 % cue leak is small (one or two uncued member spikes on top of the 25 cued; the cued cells give only 1.5 ms last spike in the four clean events). Whether that is "recruitment" depends only on the strict rule above (>= 1 uncued member spike counts). Under the written rule it is a miss; I have not changed the rule.

Assumptions: Q1, Q2, Q4, Q5 (no per-cell GABA cap; 6.86 pair cap on every type, AMPA+NMDA summed here).

---


## V2T140 confirm pair c1 (GABA on) / c1x (GABA off), key ON26H: **FALLBACK (p 0.141), under assumptions Q1-Q5**

Verdict: **FALLBACK HIT**, with two flags (below) that John should see before it is called a hit.

Design hash check: design_hash(designs_V2T140.json[c1]) = bb74bbfc1adb994f, [c1x] = cb17787ebb6b2fb1. Both equal the frozen files (frozen/V2T140_c1.sha, _c1x.sha, written 07:33:56) and the `design_hash` stored in each raw file. MATCH.
Runs: recall/runs/V2T140_c1_ON26H, V2T140_c1x_ON26H (model ovg3-V2T140-0000). Full output: scores_goal/V2T140_c1/.

| Item | Result | Verdict |
|---|---|---|
| 1 growth | length 51,494 um, reach 383.3 um (goal >=380, Q3), ball_index.axon.interneuron 7.77 (stretch target <=2, missed); R200/T50/128 pyr, D_PP 0.028, D_PI/D_II 0.03, D_IP 0.15 | **PASS** (length in 21k-59k, reach >= 380); ball <= 2 stretch target missed |
| 2 p | 0.1409 | FALLBACK band (0.10, 0.15] |
| 3 recall | 75% cue 6/6, 50% cue 6/6 complete+end; 25% 0/6, single 0/4, unrelated 0/4 recruit (strict zero-spike also 0); blank 0/2; last spike median 10.7 ms, max 14.4 ms; no pre-onset spikes | pass |
| 4 GABA | GABA on: chain 13/13, none active at 100+ ms; first interneuron spike median 5.2 ms. GABA off: 12/13 completing events still active 100-450 ms (need >=80%) | pass |
| 5 caps | per-receptor pairs max 6.86 (AMPA), 6.86 (GABA), NMDA 1.92; 0 SetSTD; no cell above 49.5 nS (max 49.5; independent read-back below); growth limits ok | pass under the per-receptor pair reading, see flag 1 |

### Independent read-back audit (readback.json, both runs identical)
- 5017 distinct pairs, 42 cells with programmed excitation (AMPA+NMDA, nS effective): max 49.50, 0 above 49.55, 14 at exactly 49.50 (the cap, no excess). nS_effective equals nS_intended on every row (0 mismatches).
- Pair cap: AMPA alone and GABA alone <= 6.86 on every pair.

### Flags
1. **AMPA+NMDA on one pair exceeds 6.86 for 24 pairs** (6.86 AMPA + 0.55 to 1.10 NMDA = 7.41 to 7.96 nS, e.g. 49->58, 66->58, 113->58, 118->58). Plan item 5 says "every programmed pair <= 6.86 nS (all types)". If the cap means per synapse/receptor this passes; if it means the combined input of a pair, item 5 fails for these 24 pairs. Needs John's or Randal's reading. NMDA is a fixed 0.08 of AMPA convention; trimming AMPA to 6.86-NMDA on those pairs would fix it in a rerun.
2. **Memory quality is below the design floor**: independent graph check on the 30 members: d_min 3, 3 members with d<6, p20-d 7 (floor 6 met, target 8 not). Strict all-member completion in the completing events is 1/13 (>=75% rule met in all 13). 8 of 30 members (ids 58, 66, 101, 102, 118, 122, 123, 137) fire within 30 ms in <25% of events where they are not cued, i.e. completion leans on the other members.
- Scorer limits: read-back is the W2 file, not a fresh NES read; chain definition differs from W2's rc_score.

Assumptions: Q1 (limits R200/T50/pyr<=1000), Q2, Q4, Q5 (GABA not under the 49.5 cap; 6.86 pair cap applies to every type).

---

## V2T140 confirm attempt 2 (c2 GABA on / c2x GABA off, key ON26H2): **FALLBACK HIT (p 0.141), under assumptions Q1-Q5, pairs read as AMPA+NMDA combined**

**Supersedes attempt 1 on the cap flag.** Attempt 1's flag 1 (24 pairs at 7.41-7.96 nS combined) is cleared. Flag 2 (memory quality) is unchanged because the network and members are the same.

Design hash: designs_V2T140.json[c2] = 3617f022ec5f7799, [c2x] = 6face5058fe7f211. Both equal frozen/V2T140_c2.sha and _c2x.sha (written 10:41:55, before the runs) and the design_hash in each raw file. MATCH.
Full output: scores_goal/V2T140_c2/.

| Item | Result | Verdict |
|---|---|---|
| 1 growth | same network as attempt 1: length 51,494 um, reach 383.3, ball_index.axon.interneuron 7.77; limits ok | **PASS** (length in 21k-59k, reach >= 380); ball <= 2 stretch target missed |
| 2 p | 0.1409 | FALLBACK band |
| 3 recall | 75% cue 6/6 complete+end; 50% cue 5/6 (needs >=3/6); full cue 1/1; blank 0/2 pyramidal spikes; last spike median 10.7 ms, max 15.0 ms; no pre-onset spikes | pass |
| 3, 25% cue | **no completion: 0/6 recruit** (no uncued member spike, <3 non-cue pyramidal spikes); **strict zero spikes: 0/6** (single cell 0/4 and 0/4, unrelated 0/4 and 0/4 both ways) | pass both ways |
| 4 GABA | GABA on: chain 12/12, 0/12 active at 100+ ms; first interneuron spike median 5.0 ms. GABA off: 12/12 completing events active 100-450 ms (need >=80%) | pass |
| 5 caps | see audit | pass |

### Independent cap audit from readback.json (pairs = AMPA+NMDA combined)
- c2: 5017 pairs, max AMPA+NMDA on any pair 6.86, **0 pairs above 6.86**; max GABA pair 6.86; 42 cells with programmed excitation, max 49.50, 0 above 49.50 (+0.001); nS_effective = nS_intended on every row (0 mismatches).
- c2x: 5241 pairs, same result (max combined 6.86, 0 over; GABA all 0 as designed; cells max 49.50, 0 over).
- SetSTD 0. W2 record agrees: 0 combined-pair violations, 0 cells over 49.5.
- Programmed AMPA pair max is now 6.31 in the scorer's table (AMPA trimmed so AMPA+NMDA <= 6.86).

### Notes
- Member total excitatory input fell by about 2.2-4 nS versus attempt 1 (member 58: 37.05 to 34.30, 88 and 123: 49.5 to 45.81), a result of the trim. The scorer's cell totals for 5 members (58, 88, 102, 118, 123) are 2.2-3.7 nS below the totals in the W2 audit record (37.34 vs 40.09 etc.); the difference is on the safe side of the cap, but I have not resolved which side is stale (the W2 record looks like the untrimmed AMPA values).
- Memory-quality flag from attempt 1 stands: d_min 3, 3 members with d<6, p20-d 7 (floor 6 met, 8 not), strict all-member completion 1/13; 9 of 30 members (58, 66, 88, 101, 102, 118, 122, 123, 137) fire in <25% of uncued events.
- Read-back is W2's file (not a fresh NES read); the combined-pair and cell audit above is recomputed independently from it.

Assumptions: Q1, Q2, Q4, Q5 (no per-cell GABA cap; 6.86 pair cap on every type; here AMPA+NMDA on a pair summed).
