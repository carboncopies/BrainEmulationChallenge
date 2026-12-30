# R2A4 results: R2 rerun on the stack-a4 R1 networks (PREREG_R1A4 §6)

**Bottom line**
- G_needed on a4 is **13.72 nS** with GABA on and off, the same as R2 on the a2 networks.
- In the cue test (part A), GABA on − off is **0 nS** on both stacks. GABA cannot act before the target's first spike, and G_needed counts only that first spike (§3).
- **GABA still matters on a4 in the assembly test (part B).** It ends events 7.4 ms earlier (9.3 against 16.7 ms median) and cuts pyramidal spikes per event by 25 %. Unlike R2, it no longer reduces how many uncued members fire (43 % against 43 %).

Labels: M = measured, E = estimate or judgement, POSTHOC = not in the prereg.

## 1. Run and validity (M)
- **Job:** jmy9vobje40, 00:33:41–01:24:03 PST (50.4 min). Own instance on ports 8740–8744 and cores 48–55, John's login. The stack shas and the frozen hashes (`FROZEN_R2A4.sha256`, commit bf61fd28) were checked at start. The log ends `analysis rc 0; runs without spikes: 0`.
- **Networks:** `R1A4r1-Hp{1,2,3}_w1-20261229-222644` (stack a4, compat, grown concurrently in R1A4 round r1).
- **Scripts:** R2's, with only the edits in `DIFF_vs_R2.txt` (DEVIATIONS R1A4-2).
- **Simulations:** 27 (3 pilots + 24 main):
  - all rc 0, and all loaded the planned model (StatusCode 0);
  - all reached their full simulated time, and all were deleted afterwards.
- **Weight audits:** 0 mismatches, 0 unsent groups changed and 0 sent pairs missing in every run.
  - GABA weights read back as {1.0} in the on runs and {0.0} in the off runs.
  - Part A AMPA weights are {0, 0.2, 1}; part B AMPA weights are {0.2, 1}.
- **Trials:** all part A trials are valid. Blank trials gave 0 target spikes and 0 non-cue spikes, with GABA on and off.
- **Spacing (DYN-04 from the pilots):** 3 s in part A and 7 s in part B, as in R2.

## 2. R2A4 against R2 (M)

| measure | R2 (a2, `Hp1_w1-20261215-161104`) | R2A4 (a4, `R1A4r1-Hp1_w1-…`) |
|---|---|---|
| Hp1 eligible targets / targets drawn | 20 / [21, 39, 56, 58, 71, 78, 88, 117] | the same 20 cells / the same 8 targets |
| Hp1 cue pools | – | differ (pool sums 40.18–42.14 nS) |
| **G_needed, Hp1 median G90, GABA on** | **13.72 nS** | **13.72 nS** |
| GABA off median G90 | 13.72 | 13.72 |
| all-members p90 of G90 | 13.87 | 14.21 |
| per-target G90 | 13.23–14.21 (2 at 13.23, 1 at 14.21) | 13.72–14.21 (3 at 14.21) |
| G50 = G90 = G95 (deterministic step) | yes | yes |
| median target latency, Hp1 / Hp2 / Hp3 | 3.48 / 4.16 / 4.16 ms | 3.46 / 4.17 / 4.17 ms |
| Hp2 / Hp3 median G90 (15, 20, 25 nS levels) | ≤ 14.70 / ≤ 14.70 (Hp2 31/32 at 15 nS) | ≤ 14.70 / ≤ 14.70 (32/32 at every level) |
| part B cluster: seed cell, K, set pairs, set ΣG | 61, 30, 325, 763.4 nS | 58, 30, 329, 760.5 nS (25 of 30 members shared) |
| **B on: median event end (max)** | **8.9 ms (11.0)** | **9.3 ms (11.0)** |
| **B off: median event end (max)** | **16.4 ms (18.5)** | **16.7 ms (18.8)** |
| B uncued members firing, median (mean), on / off | 43 % (45 %) / 57 % (57 %) | 43 % (43 %) / 43 % (44 %) |
| B spikes per uncued member, mean, on / off | 0.91 / 1.52 | 0.86 / 1.26 |
| B pyramidal spikes per event, mean, on / off | 42.0 / 57.4 | 41.8 / 55.4 |
| B interneuron spikes per event, mean, on / off | 2.6 / 3.9 | 1.9 / 2.3 |
| non-member pyramidal spikes in part B | 0 | 0 |
| fatigue, maximum per simulation | 7.0 | 7.0 (part B off, cell 56) |

**Why the targets match R2:** the targets are drawn with a seed made from the network name, among the cells with ≥ 40 nS of summed AMPA input. On a4 the same 20 cells pass that test, so the same 8 targets come out. Everything after that differs: the pools, the cues and the per-target G90.

**Why G_needed is again exactly 13.72 nS (M plus E):**
- Each pair's summed conductance is a multiple of 0.98 nS, so the cue sums come in 0.98 nS steps (… 12.74, 13.72, 14.70 …).
- Every target has a sharp threshold within one of those steps. So a per-target G90 can only be the midpoint of a step: 13.23, 13.72 or 14.21.
- The median of 8 lands on 13.72 on both stacks.
- **(E)** The threshold is set by the cell model (LIFC) and the 1.5 ms cue spread, not by the arbors. a4's halved radius cannot reach it.
- So **13.72 nS stays the value for O-2.** The all-members value is 14.21 nS on a4 (13.87 on a2).

## 3. Does GABA still matter, and why is on − off 0? (M, POSTHOC timing check `posthoc/onoff_timing.py`)
**Part A (cue → single target): GABA cannot change the outcome.** The check pairs each of the 480 cue trials between the on and off arms:

| | R2 | R2A4 |
|---|---|---|
| trials where the target fired, on / off | 352 / 352 | 352 / 352 |
| trials where firing differs between arms | 0 | 0 |
| largest first-spike latency difference | 0.0 ms | 0.0 ms |
| median target latency (range) | 3.48 ms (2.83–5.85) | 3.46 ms (2.81–6.02) |
| trials where an interneuron spiked before the target | 0 | 0 |
| trials with any interneuron spike (30 ms window) | 57 / 480 | 66 / 480 |
| first interneuron spike after the target's first spike, min / median | 0.65 / 1.29 ms | 0.83 / 1.36 ms |
| interneuron spikes per trial, on / off | 0.119 / 0.119 | 0.144 / 0.144 |
| non-cue pyramidal spikes, on / off (480 trials) | 680 / 688 | 695 / 712 |

**The mechanism:**
- The cue is forced into 1.5 ms. The target crosses threshold about 2 ms later (latency 2.8–6.0 ms).
- In part A, every other pyramidal→pyramidal pair is at weight 0. So the only route to inhibition is cue cells → interneurons → target.
- An interneuron fires, at the earliest, 0.8 ms after the target's first spike. Its GABA then needs another 1.1 ms of synaptic delay.
- So GABA arrives at least about 2 ms after the spike that decides "fired / did not fire". G90 uses only that spike, so on − off = 0 exactly, not approximately.
- GABA does act: it removes 17 later pyramidal spikes over 480 trials. That is too late and too small to change any trial's outcome.
- This is a property of the protocol, not of the a4 networks. R2 shows the same timing.

**Part B (the assembly recalled by 23 of 30 members):** GABA matters, mainly by shortening the event.
- **Event end:** 9.3 ms with GABA on against 16.7 ms off (−7.4 ms). It is ≤ 11.0 ms with GABA on in all 20 trials.
- **Spikes:** pyramidal spikes per event fall 25 % (55.4 → 41.8), and spikes per uncued member fall 0.86 against 1.26.
- **What changed from R2:** on a4, GABA no longer lowers the share of uncued members that fire (43 % on, 44 % off; R2 had 45 % against 57 %).
  - The uncued members that fire do so in the first wave, before feedback inhibition arrives. GABA removes their later, repeat spikes.
  - **(E)** The a4 cluster has a different seed cell, and its interneurons fire less with GABA off (2.3 against 3.9 per event). That leaves less second-wave recruitment for GABA to block.
- **Caveat (as in R2):** with GABA off, the event also ends by itself (16.7 ms, no reverberation). So the stop is not credited to GABA alone. GABA at weight 1 shortens events and trims repeat spikes.

## 4. Frozen predictions
### 4a. PREREG_R1A4 §6, R2A4's own predictions (frozen 10be5027)

| id | prediction (odds) | result | score |
|---|---|---|---|
| R2-1 | G_needed in 12.5–15.0 nS (75 %); within ±0.5 of 13.72 (55 %) | 13.72 | hit / hit |
| R2-2 | on = off within 0.05 nS (75 %) | 0.00 | hit |
| R2-3 | Hp2 and Hp3 G90 ≤ 15 nS (70 %) | 14.70 / 14.70 (32/32 at 15 nS) | hit |
| R2-4 | blanks: 0 target fires (90 %) | 0/24 on, 0/24 off | hit |
| R2-5 | B on median end ≤ 11 ms (65 %); B off ≤ 30 ms (70 %); on < off (80 %) | 9.3 / 16.7 ms | hit / hit / hit |
| R2-6 | fewer uncued members fire with GABA on (75 %) | median 43 % = 43 % (mean 42.9 against 43.6 %) | miss (a tie on the median) |
| R2-7 | fatigue ≤ 150 in every simulation (90 %) | max 7.0 | hit |

**Score: 9 hit, 1 miss** (10 parts).

### 4b. PREREG_R2 §5 (R2's predictions; the analysis script re-scores them as written)
These predate R2 and assumed calib_g's 16.3 nS, so they are reported for comparison only.

| # | prediction (odds) | R2 | R2A4 |
|---|---|---|---|
| P1 | G_needed in 16–25 nS (70 %); > 19 nS (50 %) | 13.72: miss / miss | 13.72: miss / miss |
| P2 | GABA-off G90 in 14–18 and within 1.5 of 16.3 (70 %) | 13.72: miss | 13.72: miss |
| P3 | on − off ≥ 2 nS (45 %) | 0.0: miss | 0.0: miss |
| P4 | 8/8 targets reach P ≥ 0.9 by 40 nS, GABA on (75 %) | hit | hit |
| P5 | Hp2, Hp3 ≥ 90 % fire at 25 nS (70 %) | hit | hit |
| P6 | blanks: no target fires (90 %) | hit | hit |
| P7 | fatigue ≤ 150 (75 %); never ≥ 300 (90 %) | hit / hit | hit / hit |
| P8 | B on end ≤ 30 ms (70 %); B off ≥ 100 ms (60 %) | hit / miss | hit / miss |
| P9 | B on: ≥ 50 % of uncued members fire (55 %) | 43 %: miss | 43 %: miss |

**Same pattern on both stacks:** P4–P7 hit, P8 split, and P1, P2, P3 and P9 miss.

## 5. Interpretation rules (PREREG_R2 §6)
- **G_needed above 25 nS?** No (13.72).
- **Stop failure (GABA-on median end > 100 ms)?** No (9.3 ms).
- **Fatigue invalid?** No (max 7.0).
- **Changing from stack a2 to a4** (dedup, halved radius, new arbors) moves neither G_needed nor the part B event lengths by more than 0.4 ms.

## 6. Cost (M)
- **Wall:** 50.4 min; core-h upper bound 6.7 (8 cores × wall). NES CPU time was 20 754 s = 5.8 core-h.
- **R1A4 + R2A4:** 18.8 core-h by the upper bound, over PREREG_R1A4 §5's 15 core-h stop. R2A4 ran on the hub's instruction after the overrun was reported (DEVIATIONS R1A4-2, R1A4-3).
