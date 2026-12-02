# DRAFT, NOT SENT: consolidated note to Randal (needs John's "Send")
M = measured, E = estimated. Source: overnight/check/SCORECARD_overnight.md (independent scorer) and recall/PREREG_recall.md.

Randal,

**1. Please confirm our assumptions.** You were busy, so we worked overnight as if you had agreed to Q1-Q5 (ASSUMPTIONS_2026-11-26.md): Q1 up to ~1000 pyramidal cells; Q2 p 0.02-0.10 with 30-100-cell memories preferred, up to 0.15 as fallback; Q3 natural axon length 21,000-59,000 um with reach >= 380 um (ball <= 2 a stretch); Q4 choosing members by searching the grown connectome; Q5 the 49.5 nS cap is excitatory only, the 6.86 nS pair cap applies to every type. All results hold only under these.

**2. Result (all M), goal items 1-5**

| Item | G300W_D013, FULL band (300 pyr + 63 int) | V2T140, fallback (128 pyr) |
|---|---|---|
| 1 arbors | length 53,303 um, reach 382.4 um: pass. Ball 9.2 (<= 2 not met) | 51,494 um, reach 383.3: pass. Ball 7.8 (not met) |
| 2 p (Pyr->Pyr) | 0.0963, full band | 0.1409, fallback band |
| 3 recall | 100-member memory, d_min 6. 75 % cue 6/6, 50 % 6/6 complete, last spike median 10.6 ms; blank, single, unrelated silent. **25 % cue: no completion, but uncued members spike in 1 of 6 events (f2; 2 of 6 in f1)** | 30-member memory, d_min 3. 75 % 6/6, 50 % 5/6, last spike median 10.7 ms; 25 % cue 0/6 spikes |
| 4 inhibition | GABA on: 13/13 stop, none active at 100 ms. GABA off: 13/13 still active at 100-450 ms | on 12/12 stop; off 12/12 still active |
| 5 caps | 0 cells over 49.5, 0 pairs over 6.86 AMPA+NMDA combined | same, after attempt 2 (attempt 1 had 24 pairs at 7.41-7.96 combined) |

**Verdict.** V2T140 attempt 2: **fallback HIT** (all 5 items, strict combined cap). G300W_D013 (f1, f2): **near-hit in the FULL band, MISS only on the strict 25 % rule**: one stray uncued member spike (member 176 at 7.9 ms) in 1 of 6 events, before any interneuron fires. Everything else passes.

**Fix round, stated honestly.** f1 (T 41) leaked in 2 of 6 25 % events. We then ran 2 tuning sims with GABA off, refit the member threshold from them, and froze f2 with T lowered 41 -> 31 (hash recorded before the confirm key was used). f2 still leaked in 1 of 6. It was the last allowed attempt (2 of 2); our predicted chance of a clean pass was ~45 % (E). We did not change the rule after the fact.

**3. Caveats**
- Reach margin is 2.4 um above 380 (M). Ball <= 2 is not met in any grown network (M).
- V2T140 memory is weak (d_min 3, 3 members below d 6, M); G300W's is strong (d_min 6, p20-d 12, M).
- The V2T090 growth did not repeat: same seed and config as V2, different arbors (reach 397 vs 383). Cause unknown (E: growth not exactly reproducible); V2T097/140/150 did reproduce V2.
- Members were chosen by search (Q4). Strict all-member completion is rare (G300W f2 3/13; V2T140 1/13); we score >= 75 % of members.

**4. Two questions**
1. "Weak cues stay silent": does it mean **no recall (no completion)**, or **zero extra spikes** from any uncued member? G300W has no completion at 25 % in 12 of 12 events but one or two stray spikes fail the strict reading.
2. Is the **6.86 nS pair cap per receptor, or AMPA+NMDA combined**? We now use combined (V2T140 attempt 1 failed it for 24 pairs; attempt 2 and both G300W runs pass).

**Figures** (scale_a/figs): fig5_raster_f2_vs_f2x.png (same 75 % cue, GABA on stops by ~12 ms, GABA off runs to ~250 ms); fig6_goal_table.png (items 1-5 by attempt).
