# LARGE: large assemblies in large networks (offline; prereg LARGE_PREREG.md; code `large.py`, `capacity.py`, `large_small.py`; logs `large*.log`, `capacity.log`)
All numbers ESTIMATED (generator + threshold cascade); nothing grown, no NES run. A NES check was not run: the only existing graphs are 96 pyramidal cells, so K = 40-100 memories do not fit (K/N 0.4-1).

## Setup in one paragraph
Generator calibrated on the real growths (kernel, in/out heterogeneity, spp 1.06-1.18 irrelevant here because member pairs are programmed). "Selected" memories = cells chosen by local search to maximise member in-degree (as one would pick members among the grown cells); "random" = random cells. d = member in-degree from other members. Bar: min d >= 4 (5 stricter) at 6.86 nS. Completion = threshold cascade (member inputs min(6.86, 49.5/d) nS, cell fires at 15.5 nS, cue 75% of members), calibrated only on K = 6-8 (Part 1). The search objective caps each member at d = 6, so "min 6.0" means "at least 6".

## Member in-degree, p = 0.05 (mean over 3-5 draws; min / 5th percentile / mean), and P(75% cue completes all members)
| N | K | random min/p5/mean | selected min/p5/mean | P(complete) selected |
|---|---|---|---|---|
| 500 | 20 | 0 / 0 / 1.1 | 1.4 / 2.5 / 4.9 | 0.64 |
| 500 | 40 | 0 / 0 / 2.0 | 3.4 / 5.0 / 6.5 | 0.98 |
| 500 | 60 | 0 / 0 / 3.1 | 4.8 / 5.6 / 7.5 | 1.00 |
| 500 | 100 | 0 / 0.4 / 4.9 | >=6 / >=6 / 8.7 | 1.00 |
| 1000 | 20 | 0 / 0 / 1.1 | 3.2 / 3.8 / 5.5 | 0.96 |
| 1000 | 40 | 0 / 0 / 2.2 | 5.2 / 6.0 / 6.9 | 1.00 |
| 1000 | 60, 100 | 0 / 0 / 3.1, 4.8 | >=5.8 / >=6 / 7.5, 8.6 | 1.00 |
| 2000 | 20 | 0 / 0 / 0.8 | 3.7 / 4.6 / 6.1 | 1.00 |
| 2000 | 40, 60, 100 | 0 / 0 / 1.8-5.3 | >=6 / >=6 / 7.1-8.6 | 1.00 |
Random placement never completes (P <= 0.07 in any cell of the 36-cell grid, p 0.10 included). Selected placement at p = 0.05 meets min d >= 4 from K = 60 at N = 500, K = 40 at N >= 1000, K = 20 at N = 2000 (3.7, borderline).
**p = 0.10:** selected sets reach min d >= 5-6 for every K >= 20 at every N >= 500 (P(complete) 1.00). **p = 0.03** (selected min d / P(complete)): N = 500: K = 20 1.0 / 0.18, K = 40 1.6 / 0.28, K = 60 2.0 / 0.74, K = 100 3.4 / 1.00; N = 1000: K = 40 2.2 / 0.74, K = 60 3.2 / 0.96, K = 100 4.4 / 1.00; N = 2000: K = 40 3.0 / 0.87, K = 60 4.3 / 1.00, K = 100 5.7 / 1.00. So at p = 0.03 the bar needs K = 60-100 and N >= 1000-2000.

## Inside the hard limits (<= 128 pyramidal; `large_small.log`, 8 draws)
| N | p | K | selected min / p5 / mean d | P(complete) |
|---|---|---|---|---|
| 96 | 0.03 | 12-40 | 0.0-0.1 / 0.2-0.5 / 2.0-2.8 | <= 0.01 |
| 96 | 0.05 | 12-40 | 0.4-0.5 / 0.8-1.4 / 2.8-4.3 | 0.05-0.11 |
| 96 | 0.10 | 12-40 | 1.2-2.9 / 1.9-4.2 / 4.3-6.9 | 0.54-0.91 |
| 128 | 0.03 | 12-40 | 0.0-0.4 / 0.6-0.8 / 2.2-3.1 | <= 0.05 |
| 128 | 0.05 | 12-40 | 0.5-0.9 / 1.2-1.9 / 3.0-4.8 | 0.24-0.38 |
| 128 | 0.10 | 20 / 30 / 40 | 2.6 / 3.5 / 4.6 / p5 3.5-5.2 / 5.6-7.6 | 0.91 / 0.95 / 1.00 |
So at <= 128 pyramidal cells a 30-40-cell memory is feasible at p ~ 0.10 (not at 0.03-0.05).

## Capacity / interference (one selected memory + M-1 random memories, programmed pairs, cue = 75% of the selected one; 3 networks x 6 cues; false recruit = non-member cell firing)
| N, p, K | clean (0 false recruits in >= 2/3 of cues) up to M | completion starts to fail (P(all) < 0.9) at M | note |
|---|---|---|---|
| 500, 0.05, 40 | 1 (M = 2: 1 false cell in 1/3 of cues) | 16 (0.61) | 0.8% of N recruited at M = 16 |
| 1000, 0.05, 60 | 2 | 8-32 (0.89, 0.11 at 32) | 2-7 false cells at M = 4-8 |
| 1000, 0.05, 100 | 1 | 16 (0.78) | M = 2 already 22 false cells (2%), M = 8: 21% of N: K/N too large |
| 2000, 0.05, 60 | 16 (0 false) | > 16 | |
| 2000, 0.05, 100 | 4 | 16 (0.56); 0 at M >= 32 | 4 false cells at M = 8 |
| 1000, 0.10, 40 | 8 (M = 4 and 32 show 1-2 false cells) | 8-32 (0.83-0.67) | |
| 2000, 0.10, 40 | 32 (0 false) | 32-64 (0.83, 0.44) | |
Rule of thumb from these 7 settings: clean capacity is about 0.5-1 memory per K^2 p-fold of cells, e.g. N = 2000 holds ~4-16 memories of 60-100 cells (p 0.05) and ~30 memories of 40 cells (p 0.10), N = 500-1000 holds only 1-2. Caveat: the other M-1 memories are random sets, which themselves would not complete; capacity of M mutually completing memories is lower (not run).

## Prediction scorecard
Random placement never meets the bar: HIT. Selected min d 2-4 (predicted): MISS, it is larger (up to >= 6) because local search finds dense subsets in sparse random graphs (the same effect as best-8 sets in Part 1, just stronger for K >> 8). Bar met only for K = 100 at N >= 1000 (50%): MISS (met from K = 40-60). Statement "no size below ~60 works at p <= 0.05 whatever N": MISS (K = 20-40 works at N >= 1000-2000). Capacity K = 100, N = 2000 15 [6-40]: clean 4, usable ~8-16, HIT; K = 100, N = 1000: 4 [1-10]: observed 1, MISS-low.

## Caveats
1. Threshold cascade calibrated on K = 6-8; large-K completion by it is plausible (members have 5-12 inputs, 75% cued) but untested in NES. 2. Memory members are chosen among existing cells by a search over the whole graph (needs the grown connectome); real graphs are more clustered than the generator at higher p (generator under-predicted e4ctrl, 39 vs 55 pairs), so this is probably conservative. 3. The N > 128 rows exceed the pyramidal hard limit; they show the trend only. 4. 6.86 nS pairs and 49.5 nS cells as in Part 1; the e4ctrl showed the grown background alone can exceed 49.5 nS at p 0.245, not seen at p <= 0.10. 5. Interference counted only the cascade from one cue; no noise, no inhibition.
## Answer
Cell number is not the problem for LARGE memories: at p = 0.05 a 40-60-cell memory chosen by search has min in-degree >= 3.4-5.2 from N = 500-1000 pyramidal cells (>= 6 at N = 2000), versus ~1-2 for a 6-8-cell memory at any N. Within <= 128 cells only p ~ 0.10 works (K = 30-40, P ~ 0.95-1.0). Capacity is a few (4-16) memories of 60-100 cells per 2000 cells.
