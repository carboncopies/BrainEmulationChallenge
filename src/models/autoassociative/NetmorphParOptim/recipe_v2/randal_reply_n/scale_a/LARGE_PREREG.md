# LARGE_PREREG: offline large-assembly check (written 2026-11-26 BEFORE any simulation of it; no growth, no NES)

Question: at the realistic p (0.03 / 0.05 / 0.10), how many pyramidal cells N and how large a memory K make member in-degree reach the Part 1 bar, and how many such memories fit before a cue recruits non-members?

## Method (all estimated, E)
- Networks: `gen.py` generator calibrated on the real growths (kernel from the 3 realistic regrows, gamma in/out propensities k_in 2.2, k_out 8.5 from them; for p = 0.10 the pooled p ~0.12 growths), constant cell density (disc radius 185 um x sqrt(N/96), thickness 36 um), flat kernel beyond 400 um (assumption), mean p set exactly. N = 500, 1000, 2000; p = 0.03, 0.05, 0.10; 5 draws per cell (N = 2000: 3). Synapses per pair 1.06-1.18 (measured) does not enter the in-degree; programmed weights replace the grown strengths.
- Memories of K = 20, 40, 60, 100 cells placed two ways: (a) random cells; (b) selected: local search that maximises sum_j min(d_j, 6) over members (d_j = in-degree from other members), 3 restarts, then min/5th percentile/mean of d_j.
- Bar (Part 1): min member in-degree >= 4 (stricter 5), pairs at 6.86 nS. Because large K changes the cue geometry, I also run the threshold cascade that reproduced Part 1 (member pairs programmed at min(6.86, 49.5/d_j) nS so a cell's input stays <= 49.5 nS; a cell fires when input from fired cells >= 15.5 nS, i.e. 3 inputs at the cap; cue = random 75% of members; 20 cues): report P(all members fire) and the mean fraction of members that fire. This threshold model is calibrated only on K = 6-8 (Part 1: d = 3 never, d = 4 sometimes, d >= 5 yes).
- Capacity: M random memories (K = 40 and 100) on one network, member pairs programmed as above (summed over memories, pair cap 6.86, cell cap 49.5 scaled), non-member pairs at background (0.2 x ~1 nS). Cue 75% of memory 0; count non-member cells that fire (cascade). Capacity M* = largest M with 0 false recruits in >= 80% of 20 cues, and also with <= 1% of N recruited. Placement random (selected sets would pile onto the same dense cells; not run).

## Predictions (E)
- Random placement: mean in-degree = (K-1) p; min d = 0-1 for every cell with K <= 100 at p <= 0.05 (95%); the bar is never met by random placement except K = 100, p = 0.10 (min 2-3, 70%: still below 4).
- Selected placement raises the mean by 1.3-2x and the min to 2-4. The bar (min >= 4) is met only for K = 100 at p >= 0.05 for N >= 1000 (50%), for K = 60 at p = 0.10 for N >= 1000 (40%), and not for K <= 40 at p <= 0.05 at any N (90%). N = 500 is not enough for K = 100 (it is 20% of cells).
- Cascade completion P(all members) >= 0.5 needs min d >= 4: same cells as above.
- Capacity: M* ~ N / (K^2 p) style limit: K = 100, N = 2000: 15 [6-40]; N = 1000: 4 [1-10]; N = 500: 1; K = 40, N = 2000: 100 [40-300].
- Statement to be tested: "in this growth family the cell number needed for a completing memory at p 0.05 is N >= 1000 only for memories of ~100 cells, and no size below ~60 cells works at p <= 0.05 whatever N".
