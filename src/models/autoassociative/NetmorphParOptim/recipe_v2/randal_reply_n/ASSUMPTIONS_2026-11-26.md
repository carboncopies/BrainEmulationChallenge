# Working assumptions (John, 2026-11-26 ~22:00 PT)

Randal is busy with email. John says: assume he agrees with what we asked or asserted, and work toward his goal overnight.
These are ASSUMED answers, not Randal's. Every result that depends on one must name it: "under assumption Q1", and so on.

| # | Question we sent Randal | Assumed answer |
|---|---|---|
| Q1 | Pyramidal count above 128? | Yes, up to ~1000 pyramidal cells (interneurons scaled in proportion). |
| Q2 | p up to ~0.15, or keep p <= 0.10 with 30-100-cell memories? | Both are acceptable. Prefer p in 0.02-0.10 with 30-100-cell memories. p up to 0.15 is a fallback. |
| Q3 | Reach 383 um at natural length OK, or ball <= 2 required? | Natural axon length (21,000-59,000 um) with reach >= ~380 um is acceptable. Ball <= 2 stays a stretch target. |
| Q4 | Choose memory members by searching the grown connectome? | Yes, legitimate. |
| Q5 | Does the 49.5 nS per-cell cap cover GABA input? | No. It covers excitatory input only. The 6.86 nS per-pair cap still applies to every synapse type. |

Unchanged hard rules:
- D_synmax limits PP 1.5 and interneuron 0.15.
- Weights within the per-pair and per-cell caps above.
- No STD as the stopping mechanism (no CA3 evidence).
- No NES source changes.
- Preregister before any sims, and score hit/miss.
- Main NES PID 3156209 and API PID 1972355 are never touched. Ports 7999/8000/8001 belong to rkoene.
- Machine caps: <= 48 cores and < 250 GB RAM in total across all workers.
- Nothing is emailed to Randal without John's "Send".

## The goal: one integrated network ("Randal goal hit")
In ONE grown network:
1. Natural interneuron arbors: axon length 21,000-59,000 um, reach >= 380 um. Ball <= 2 is a stretch target.
2. Pyr->Pyr connection probability 0.02-0.10 (fallback <= 0.15).
3. CA3 recall: on held-out cues, a 50% cue completes the memory (>= 75% of members) in >= 3/6 events and a 75% cue in >= 5/6. Activity stops within 50 ms. Weak, unrelated and blank cues stay silent.
4. Stopping is by inhibition through the grown interneurons: with GABA off, the same network fails to stop.
5. All weights stay within the caps.
