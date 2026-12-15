# Task J: memory feasibility with iterative recruitment and an outcome-defined engram: preregistration

Written 2026-12-11, before any computation in this task. Redoes the Dec 8 offline estimate (`design_i/`, task tmxeutgn5) on the basis Randal set in his Dec 11 email (Gmail msg 1a266735d279871d, thread 1a24df73038d6bf3).

Scope: stage 1 is file reads and computation only (no NES, no growth, no source change). Stage 2 (a small NES check) is conditional, below. Nothing goes to a remote; no email.

## What Randal asked (Dec 11 email, "Memory design: the offline test is stricter than recall")
1. Let newly covered members add their input in further rounds (pattern completion), instead of counting only direct input from the cue cells.
2. Define the engram by outcome: the cells that the smallest cue reliably retrieves across different cue draws. Provisional rule: a cell is a member if retrieved in >= 80 % of cue draws; the engram must have at least the minimum size declared with K/N (GEN-04). Report engram size and the four checks: **size, consistency, distinctness, containment** (wording from the email; the same four are in STEP1_ASSUMPTIONS_v2 REC-02).
3. Redo the feasibility estimate before choosing between (a) declare stronger pairs under COMP-06 plus a CAP-03 value, grow denser; and (b) keep A-08 and raise p without more synapses per pair.
John's brief adds: build each engram by iterative recruitment (cue -> who fires -> add/strengthen), not by a fixed offline choice.

## Data
- H1-H3 (`combo_h/`, seeds 63121-63123; 128 pyramidal + 18 interneurons; int dendrite B_inf 5.5). Pyr->Pyr AMPAR synapse counts n_ij from the NetMorph `.synapses` file (loader `design_i/dlib.py`), cross-checked against `rt.io_netmorph` from the realism tester on BEC origin/main (exported to `rt_main/`, commit in `rt_main/COMMIT`). Known before this task: p 0.117 / 0.136 / 0.141, 1.6-1.8 synapses per pair.
- Ceiling (CAP-02): G_ij = 0.98 nS x n_ij at weight 1 (E for the 0.98 quantum, as in design_i). No weight above 1 except in the labelled COMP-06 sensitivity arm.

## Model
- **Weights.** A pair (i->j) is *potentiated* (weight 1 = ceiling) if both cells are in the same encoded set E (both spiked during encoding). All other grown pairs stay at the floor w_f = 0.1 (main; COMP-07 says near-zero initial weights, 0.1 is the floor used in earlier work). Sensitivity: w_f = 0.
- **Recall dynamics (offline rounds).** Active set A_0 = cue. A_{t+1} = A_t U {x : sum_{j in A_t} w_jx G_jx >= G_need}, over all 128 pyramids (not just members), until no change (cap 20 rounds). Main = *cumulative* (every cell active so far contributes, Randal's point 1). Conservative variant *W2*: in round t only cells that became active in rounds t-1 and t-2 contribute (cue cells count for the first two rounds only), a stand-in for AMPA decay since G_need was measured for a volley within 1.5 ms.
- **G_need** = 19 nS main (covers 90 % of targets, calib_g); 16 and 20 reported.
- **Cue.** round(c x |E|) cells drawn uniformly from E. c in {0.25, 0.5, 0.75}. c_min is OPEN (GEN-04); the answer is given separately for c = 0.5 and c = 0.75; 0.25 is reported.
- **Encoding by iterative recruitment (main, "R-cue").** Start from a seed E_0 of K_0 cells (forced spikes, COMP-07); potentiate pairs within E_0. Each step: draw 200 cues of size round(c |E_k|) from E_k; run the recall dynamics with the potentiated weights, plus each outsider x receiving its input from members of E_k at the ceiling (if x fires with them, those pairs potentiate). Every outsider active in >= 80 % of the draws is added; potentiate all pairs within E_{k+1}. Stop when nothing is added or |E| >= 64.
- Secondary "R-full": the whole of E_k is active during encoding; outsider x is added if sum_{j in E_k} G_jx >= G_need; same stop rule.
- **Seeds E_0.** K_0 in {6, 8, 10, 12}. (i) *random*: 20 uniform random sets per K_0 per network (no search). (ii) *cluster* (declared search, COMP-01): from each of the 20 cells with the highest grown in+out degree, add one cell at a time with the largest summed ceiling conductance to and from the set, up to K_0.
- **Outcome engram.** After encoding, 1000 fresh cue draws (new RNG seed), potentiated weights only. Rate of cell x = fraction of draws in which x ends active, over the draws where x is not a cue cell. Engram = {x : rate >= 0.8} (any pyramid, in E or not).

## The four checks (per memory, at the given c, gates fixed now)
1. **Size:** |engram| >= K_min. Main K_min = 13 (K/N = 0.10 at N = 128, our declaration under GEN-04: above the tissue 2-5 % so that a 50 % cue is >= 6 cells, below the COMP-02 1/5-1/3 so that several memories fit). Also reported at K_min 8, 10, 16, 20, 26.
2. **Consistency:** mean Jaccard of the final active sets over 300 random pairs of the 1000 draws >= 0.80. Reported, not gated: mean fraction of the engram active per draw, and P(complete) = fraction of draws in which every engram cell is active (the REC-01 100 % target applied to the outcome engram).
3. **Distinctness:** (a) unrelated cues: 300 cues of the same size drawn from pyramids outside E retrieve on average <= 10 % of the engram and complete it in 0 draws; (b) with several memories, Jaccard(engram_A, engram_B) <= Jaccard(E_A, E_B) + 0.05, and a cue of A retrieves on average <= 20 % of the cells of engram_B not in engram_A.
4. **Containment:** over the 1000 draws, active non-cue cells outside E are <= 10 % of all active non-cue cells.
A memory *passes* if all four hold. P(complete) is reported beside every result.

## Capacity (several memories)
Sequential encoding on one network: memory m is seeded from cells in no earlier E (seed disjoint; recruitment may take cells of earlier memories). Candidate seeds in order of their single-memory engram size (cluster seeds, K_0 giving the largest passing engram). After each new memory, re-test every memory with the full weight state (all potentiated pairs). Accept the new memory only if all memories then pass; stop after 30 rejected candidates. Capacity = number accepted.

## Comparison and sensitivity (labelled)
- **Strict vs relaxed:** the Dec 8 best sets (re-searched with `dlib.search`, K = 10, 20) scored under the Dec 8 rule (one round, every chosen member) and under this task's rule.
- **(a) COMP-06 stronger pairs:** grown graph with the pair ceiling x m, m in {1.5, 2, 3} (equivalent to more synapses per pair at the same p).
- **(b) higher p, synapses per pair held:** candidate contact graphs from the same arbors at D_PP 0.03 / 0.05 / 0.1 (`design_i/counts_H*.npz`), each pair's count capped at 2 so the mean stays inside A-08 (<= 2.5); p and spp reported. Not grown: E for what a regrown net would do.
- CAP-03: per-cell total excitatory input at the final weights for engram members, against the provisional 49.5 nS (reported).

## Decision rule (fixed now)
- **Feasible on the grown nets** at c if, on every seed, at least one memory passes all four checks with K_min 13 (R-cue, cumulative, G 19, w_f 0.1). Then "how many memories" = capacity per seed, and "engram size" = the median engram size of the accepted memories.
- Which option the result supports: target = capacity >= 3 per seed at K_min 13 (Randal's next stage is several memories per network) at c = 0.5, else at c = 0.75 (stated which).
  - If the grown nets already reach the target: neither change is needed for feasibility; say so.
  - Else (b) is supported if a capped-spp graph at p <= 0.25 (D_PP <= 0.05) reaches the target on all seeds; (a) is supported if m <= 2 reaches it. If both, report both and name the smaller departure from the step-1 file (relative change in p vs in pair conductance). If neither, say "still short" with the closest arm.

## Stage 2 (conditional, small)
No NES model exists for H1-H3 (morphology only). If stage 1 finds a passing memory, a small NES check is proposed (1 network, 1 memory, <= 20 cue draws, spaced trials for FatigueThreshold) but run only if conversion plus programming fits in this task without new code paths; otherwise it is listed as the next step, not done.

## Predictions (scored afterwards, none rewritten)
| id | prediction | conf. |
|---|---|---|
| P1 | Grown nets, c 0.75, G 19: at least one memory passes all four checks (K_min 13) on >= 2 of 3 seeds | 50 % |
| P2 | Grown nets, c 0.5: no memory passes on any seed | 70 % |
| P3 | On the Dec 8 best K = 10 sets (c 0.75, G 19) iterative rounds raise mean uncued coverage by >= 0.15 | 70 % |
| P4 | Random seeds give an engram >= 13 that passes, in < 10 % of seeds per network | 80 % |
| P5 | Capacity on the grown nets (c 0.75, K_min 13) is <= 2 on every seed | 75 % |
| P6 | Containment passes whenever size passes (w_f 0.1) | 80 % |
| P7 | (a) m = 2: capacity >= 3 at c 0.75 on every seed | 55 % |
| P8 | (b) D_PP 0.05 with spp capped: capacity >= 3 at c 0.75 on every seed | 40 % |
| P9 | W2 shrinks the best engram by >= 30 % compared with cumulative | 50 % |
| P10 | P(complete) of passing engrams is below 0.9 (the 80 % rule is looser than REC-01's 100 %) | 65 % |

Resources: <= 8 cores, nice 10; check load first.

## Addendum 2026-12-11 (written before running it): fair (b) arm, replaces the invalid capped arm
John approved K_min 13 and asked for a fair (b) arm. The capped arm (deviation 1 in RESULTS.md) removed the grown 3+-synapse pairs.
- **Graph "b2_D":** start from the grown counts n_ij unchanged. Every pair that has candidate contacts at D_PP = D (`design_i/counts_H*.npz`) but no grown synapse gets a synapse count drawn from that network's grown nonzero count distribution (RNG seed 4242 + network index). So p rises to the D_PP value while the synapses-per-pair distribution stays the grown one (mean about 1.6-1.8, inside A-08). D in {0.03, 0.05, 0.1}. Report p and the mean spp, median spp and fraction of pairs with >= 3 synapses.
- Scoring identical to the main run: single memories (160 seeds, c 0.25 / 0.5 / 0.75, G 19, floor 0.1, cumulative, R-cue) and capacity at c 0.5 / 0.75, K_min 13, the same four checks.
- The decision rule is unchanged: (b) is supported if b2 at p <= 0.25 (D <= 0.05) reaches capacity >= 3 on all seeds. Also reported: the smallest D at which every seed holds >= 1 passing memory, to compare with (a) x 1.5 / x 2.
- Predictions: Q1 b2_D0.05: >= 1 passing memory at a 75 % cue on every seed (55 %). Q2 b2_D0.1: capacity >= 3 at a 75 % cue on any seed (35 %). Q3 b2 at any D: capacity <= 1 on every seed at a 75 % cue, i.e. the merging into one core persists (60 %).
