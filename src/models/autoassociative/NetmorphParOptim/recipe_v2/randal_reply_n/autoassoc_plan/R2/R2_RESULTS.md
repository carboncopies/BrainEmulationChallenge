# R2 results: G_needed with GABA at weight 1, and the weight-1 stop test (PREREG_R2.md, frozen 21c9cda9)

**Validity: the run is valid.** Both arms loaded the R1 weight-1 model, and the weight audits confirm the GABA switch was applied. Part A's on = off result is real. The first part B score (event end 0 ms, 0 % uncued recruitment) came from an analysis bug, now fixed by reanalysis only (DEVIATIONS R2-1b); no simulation was rerun.

Job jmxraiq98co, which reused the pilots from jmxraafubgy. New stack (NES ba758ff6a, PythonClient 8b3c6f8), own instance on ports 8730–8734 and cores 40–47, John's saved login. Models loaded by name: `Hp{1,2,3}_w1-20261215-161104`. 24 main simulations plus 3 pilots; all rc 0, all reached their full simulated time, and all were deleted afterwards. Results: `R2/results_r2.json` (the bugged first analysis is kept as `results_r2_try1_keybug.json`).

## Validity checks
- **Loaded model:** every run's `load_resp` shows StatusCode 0 for `Hp1_w1-20261215-161104` (or Hp2/Hp3 as planned).
- **Weight audits** (read back after the batch set; every run asserts no mismatch, no unsent group changed, and no sent pair missing):
  - part A, GABA on: 2361 sent; GABA weights read back {1.0}; AMPA {0, 0.2, 1}.
  - part A, GABA off: 4672 sent (including 2311 GABA groups); GABA weights {0.0}.
  - part B on: 325 sent; GABA {1.0}. Part B off: 2636 sent; GABA {0.0}. AMPA {0.2, 1}, as the prereg states (set pairs at 1, others at 0.2).
- **Why on = off in part A is genuine.** In all 352 paired trials where the target fired, its first-spike latency is identical between arms (max difference 0.0 ms; median latency 3.5 ms). No interneuron spiked before the target's first spike in any trial; interneurons fire on average 0.12 spikes per trial in the 30 ms window. In this protocol (cue only, every other Pyr→Pyr pair at 0), the target crosses threshold about 2 ms after the 1.5 ms cue. GABA from the interneurons the cue recruits (prereg §7) arrives too late to change the 30 ms outcome. Total spikes differ (807 vs 808 in chunk 0), so GABA is acting, but only after the target's spike.
- **Part B bug (analysis only).** `part_B` compared cell ids from the run JSON, whose keys are strings, against integer cell lists. As a result it matched no cell, giving event end 0 and 0 recruitment. Fixed by casting the ids to int. Raw spikes show events in every trial: 892 spikes with GABA on, 1224 off.
- All 504 + 504 + 96 + 96 part A trials are valid (no spike in the 50 ms before onset). Blank trials: 0 target spikes and 0 non-cue spikes.

## G_needed per network (median G90 over 8 targets, GABA on)

| net | design | G_needed (median G90) | all-members (p90 of G90) | G50 / G95 (median) | GABA off median G90 | per-target G90 |
|---|---|---|---|---|---|---|
| H′1 (Hp1) | full: 15 levels 5–40 nS × 4 × 8 + 24 blanks, on and off | **13.72 nS** | **13.87 nS** | 13.72 / 13.72 | 13.72 (all-members 13.87) | 13.23–14.21 (all complete-separation steps) |
| H′2 (Hp2) | 15/20/25 nS × 4 × 8, GABA on | ≤ 14.70 | 14.85 | – | – | 7/8 "all fire" (= lowest cue sum tested, an upper bound); t89 fit 15.19 |
| H′3 (Hp3) | same | ≤ 14.70 | 14.99 | – | – | 7/8 "all fire"; t91 15.68 (all fire, its lowest sum) |

- H′1's curve is a deterministic step between levels 12.5 nS (0/32 fire) and 15 nS (32/32). G50 = G90 = G95, so the per-target values are the midpoints of the step.
- H′2 at 15 nS: 31/32 fire; 20 and 25 nS: 32/32. H′3: 32/32 at all three levels. On H′2 and H′3, G90 is bounded above by about 15 nS, consistent with H′1.
- Median target latency is 3.5 ms (H′1) and 4.2 ms (H′2, H′3).
- **For O-2's rerun:** G_needed = 13.72 nS, all-members value 13.87 nS (H′1). This is below calib_g's 16.3 nS on the old stack. The likely reasons (new stack and arbors, NMDA into targets zeroed) were not tested here.

## Stop test (part B, H′1; engram_j cluster K = 30, seed cell 61; 20 cues of 23 cells, 7 s apart)

| | median event end (max) | uncued members firing (median) | spikes per uncued member | interneuron spikes per trial | non-member pyramid spikes | trials with the window full |
|---|---|---|---|---|---|---|
| GABA on (weight 1) | **8.9 ms** (11.0) | **43 %** | 1.0 | 3 | 0 | 0/20 |
| GABA off | **16.4 ms** (18.5) | 57 % | 1.43 | 4 | 0 | 0/20 |

- An event starts on every cue: forced cells, then recruitment of uncued members.
- With GABA at weight 1, the event ends in under 11 ms on all 20 trials, so the stop works by the prereg's measure.
- With GABA off, the assembly does **not** reverberate on this stack (prereg §7 expected reverberation from earlier work). The event ends by 18.5 ms with no second wave, so the short event cannot be credited to GABA alone. GABA shortens it by about 7.5 ms and cuts uncued recruitment from 57 % to 43 %.

## Fatigue (DYN-04 replay, forced spikes included)
- Maximum per simulation: 7.0 counts (part B GABA off, cell 56); part B on 5.0; part A at most 2.0 in every chunk.
- Replay across each whole part A protocol (chunks in order): at most 2.0 counts.
- Never near 150 or 300, so every run is valid. Spacing: 3 s (part A), 7 s (part B), both under the 30 s guard.

## Predictions (frozen PREREG_R2 §5)

| # | prediction (confidence) | result | verdict |
|---|---|---|---|
| 1 | G_needed in 16–25 nS (70 %); > 19 nS (50 %) | 13.72 | miss / miss |
| 2 | GABA-off median G90 in 14–18, within 1.5 of 16.3 (70 %) | 13.72 | miss |
| 3 | on − off ≥ 2 nS (45 %) | 0.0 | miss |
| 4 | 8/8 targets reach P ≥ 0.9 by 40 nS, GABA on (75 %) | 8/8 | hit |
| 5 | H′2, H′3 ≥ 90 % fire at 25 nS (70 %) | 32/32, 32/32 | hit |
| 6 | blanks: no target fires (90 %) | 0/24 on, 0/24 off | hit |
| 7 | fatigue ≤ 150 every sim (75 %); never ≥ 300 (90 %) | max 7.0 | hit / hit |
| 8 | B on median end ≤ 30 ms (70 %); B off ≥ 100 ms (60 %) | 8.9 / 16.4 ms | hit / miss |
| 9 | B on ≥ 50 % of uncued members fire (55 %) | 43 % | miss |

Score: 4 full hits (P4–P7), P8 split (on hit, off miss), 4 misses (P1, P2, P3, P9).

## Interpretation rules (PREREG_R2 §6)
- G_needed above 25 nS? **No** (13.72), so there is no report-to-John trigger. O-2's rerun uses 13.72 nS (all-members 13.87).
- Stop failure (GABA-on median end > 100 ms)? **No** (8.9 ms). Caveat for John: the GABA-off arm also stops (16.4 ms), so this run does not show GABA providing the stop; weight 1 shortens events and vetoes some late recruits (P9 miss, the plan's §1.3 risk).
- No fatigue invalidity.
