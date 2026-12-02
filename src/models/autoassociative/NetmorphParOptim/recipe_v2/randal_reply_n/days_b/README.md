# days_b: do days + interneuron-axon branching reach reach >= 390 um with ball <= 2? (2026-11-26)

Preregistration: `PREREGISTRATION.md` (written before any growth, not edited). Progress: `PROGRESS.log`. Design: `spec_daysb.json`, `design/`. Scores: `scores.json`, `scores/<id>/`. Fit: `surrogate_b.py` -> `surrogate_b.json`.

## Short answer
- **Reach >= 390: yes, 2 of 23 grown networks.** s0024 reached 414 um (axon ball 5.5) and s0029 399 um (ball 5.2).
- **Ball <= 2: no.** The lowest ball in 23 growths is 5.2, against 7.8 in e2e. The surrogate puts 0.0% of the box at ball <= 2. **The joint target (reach >= 390 and ball <= 2) is not reached.**
- **The two long-reach networks are not plausible arbors.** Their interneuron axon length is 226,000 and 203,000 um, against the 21,000-59,000 um target (E4: about 35,000). They come from low tau with a high or mid B_inf, which means many early branches. The only network with reach near 390 *and* a plausible length is s0009 (reach 383, length 54,000, ball 10.4, Int->Pyr spp 1.64).
- **Int->Pyr synapses per pair (spp) is not the bottleneck on the huge arbors.** s0024 has spp 4.21 and s0029 3.63 at E4 D_synmax, with W still 0.108. This is because the axon is long and dense, not because W is raised. Pyr->Pyr p is 0.14 at E4 D (above the 10% band; the D scan, as in e2e, brings it down; I did not rerun the scan).
- **Censored (slow) region:** 7 of 30 growths did not finish and were stopped (below). They are all the high-branching, low-tau corner. That is itself a result: the corner that gives the longest axons is also the one that costs the most compute.

## Growths
| status | count | ids |
|---|---|---|
| finished and scored | 23 | all others |
| censored (stopped unfinished) | 7 | s0001 s0002 s0003 (stopped after 5.9 h, batches ETA 1.7-2 h+); s0018 s0021 s0022 s0023 (stopped after 7.5 h at 84-86%, ETA >1.3 h and rising) |

Censored design points (days, B_inf, tau, E): s0001 25, 32, 4.1e5, 0.35; s0002 22, 36, 4.5e5, 0.32; s0003 24, 34, 6.6e5, 0.23; s0018 22, 22, 1.2e6, 0.13; s0021 23, 24, 1.3e6, 0.18; s0022 21, 40, 3.1e6, 0.15; s0023 21, 31, 3.6e6, 0.11. Common feature: B_inf >= 22 with E <= 0.35, i.e. a lot of branching with weak competition. The 3 finished growths with huge arbors (s0024, s0029, s0009) took 1-7 h per batch; the censored ones were the biggest. The high-B_inf/low-E region is therefore under-sampled, and the surrogate extrapolates there: treat its reach there with caution. Censoring is informative (those are probably also very long arbors), but I did not impute anything.

## Grown networks (sorted by reach; inputs: days, interneuron axon B_inf, tau, E)
| id | days | B_inf | tau | E | reach um | ball | Int->Pyr spp | Pyr->Pyr p | Int axon length um |
|---|---|---|---|---|---|---|---|---|---|
| s0024 | 24 | 15.4 | 4.8e5 | 0.20 | 414 | 5.5 | 4.21 | 0.139 | 226,413 |
| s0029 | 23 | 34.4 | 5.4e5 | 0.39 | 399 | 5.2 | 3.63 | 0.140 | 202,683 |
| s0009 | 22 | 37.2 | 8.0e5 | 0.57 | 383 | 10.4 | 1.64 | 0.126 | 54,280 |
| s0028 | 24 | 16.6 | 6.5e5 | 0.25 | 369 | 9.9 | 2.43 | 0.145 | 111,692 |
| s0008 | 22 | 38.8 | 1.9e6 | 0.37 | 366 | 10.0 | 1.88 | 0.121 | 77,732 |
| s0016 | 24 | 17.9 | 7.7e5 | 0.45 | 366 | 9.3 | 1.47 | 0.161 | 33,634 |
| other 17 | 20-25 | 5-30 | 5.6e5-4.8e6 | 0.27-0.80 | 263-362 | 7.3-15.2 | 1.02-1.30 | 0.099-0.186 | 2,084-31,000 |

(Full list in `scores.json`; all fixed settings: radius 183, thickness 38, dm 0.1303, W 0.1078, minsep 15, 96 + 20 cells. Interneuron W verified in the NetMorph report of s0001: contrib.w = 0.11, and the sampled B_inf/tau/E appear for the interneuron axon subset.)

## Which knobs matter (linear fit on 17 training growths, change over the full range; sample SD in brackets)
| statistic | days | B_inf | tau | E |
|---|---|---|---|---|
| reach um (SD 37) | +14 | **+76** | **-69** | -46 |
| log10 ball (SD 0.12) | +0.01 | -0.14 | **+0.24** | +0.04 |
| Int->Pyr spp (SD 0.8) | +0.24 | +0.51 | -0.59 | **-0.73** |
| Pyr->Pyr p (SD 0.022) | **+0.075** | -0.02 | +0.02 | 0.00 |
| Pyr axon length um (SD 2,400) | **+7,970** | -1,060 | +100 | -520 |
| Int axon length um (SD 60,000) | +19,000 | +53,000 | -42,000 | -58,000 |
- **Interneuron-axon branching is the reach knob, not days.** B_inf up, tau down and E down all lengthen and extend the axon. Days matters for the pyramidal side (Pyr->Pyr p, pyramidal length), as in the e2e screen.
- **Ball moves mainly with tau (higher tau, higher ball) and falls slightly with B_inf.** The lowest ball values are all at low tau (4.8e5-5.4e5). No setting got below 5.
- Because the model is linear on 17 points over a wide range, treat the sizes as rough. Quadratic terms were allowed in model choice by leave-one-out; the interaction between B_inf, tau and E is clearly strong (the two long-reach cases differ in B_inf by a factor 2).

## Preregistered predictions
| | prediction | result |
|---|---|---|
| P1 | days raises reach >= 25 um; arbor lengths +5 SD | **MISS**: reach +14 um; pyramidal axon length +3.3 sample SD. |
| P2 | higher interneuron B_inf lowers reach by >= 20; tau and E move it < 20 | **MISS, opposite sign**: B_inf +76, tau -69, E -46. |
| P3 | days is the largest effect on reach; ball is driven by B_inf or E | **MISS**: B_inf largest on reach; tau largest on ball. |
| P4 | some reach >= 390 (40%); some ball <= 2 (8%); both (5%); min ball >= 4 (85%) | **reach HIT (2 growths), ball <= 2 none (as expected), both none, min ball 5.2 HIT.** |
| P5 | Pyr->Pyr p moves with days, not with branching | **HIT**. |
| P6 | Int->Pyr spp stays 1.2-2.0 in all 30; W 0.3 follow-up raises spp and cuts reach | **MISS**: spp 1.02-4.21 (the huge arbors). Follow-up **not run** (see below). |
| P7 | holdout RMSE <= 1.25 seed SD for reach and ball; counter within 2.5% on >= 90% | **reach MISS** (holdout 17.9 um = 2.3 seed SD of 7.9; the seed SD was measured in the E4 regime, so this is a harsh comparison), **ball HIT** (0.13 = 0.76 SD); counter **HIT**, 23/23 within 2.5% on all 4 pathways. |

## Deviations
- 7 of 30 growths censored (above), so the design is 23 points with 5 in the holdout (indices mod 5 == 4 among the finished). Surrogate numbers have wide uncertainty.
- The W = 0.3 follow-up (<= 4 growths) was **not run**. The stop rule allowed it only after the 30 were scored; with a single growth now taking hours and 23 points scoring no ball <= 2, the cost was not justified. It remains open: the question "does W 0.3 trade reach for spp on a plausible arbor" is untested. s0009's neighbourhood (B_inf ~37, tau ~8e5, E ~0.57) is the one to try.
- The slow-wave/idle burn: instances i2, i3 sat idle from about 12:58 while the others finished, and all 7 ran past 6 h.
- Caps: one transient reading "nesfarm cores 265 > 48" at 09:59 held dispatch briefly; actual use was about 26-29 cores on 32 pinned CPUs. My own shell was killed once by a `pkill -f` pattern, nothing else; I stopped everything by verified PID afterwards.

## What this says for the targets
- Reach >= 390 is **reachable by growth**, via interneuron-axon branching (low tau, B_inf mid to high), but only with 4-6 times the interneuron axon length the target allows, or at ball ~5.
- Ball <= 2 is **still not reached**; best 5.2. Ball is a steering artefact (e2e note) and branching does not remove it.
- The plausible-length edge (s0009: reach 383, 54,000 um interneuron axon length) is at ball 10 and spp 1.6.
- Next knobs to try, not tried here: lower the interneuron axon's growth F or nu0 (fixed by the team, so needs Randal), or the direction model parameters (dm and W only here at low values).

## Cost
- 30 growths started, 23 finished and scored, 7 censored. NES sims: 30 growth sims, all gone with the instances (no STDP).
- Wall: 09:52-17:25 (7.5 h). Roughly 26-29 cores busy for the first 6 h, then 3 instances: about 150-190 core-hours (estimated from nesfarm status readings, not measured).
- Scoring: tester 9 s and counter 11 s per growth; surrogates seconds.
- Saved models and NetMorph outputs of the 23 finished growths: `/home/johnjose/cos/netmorph_work/nesfarm_state/daysb/i*/out` (6.9 GB, kept). Censored growths have none.
- All 7 daysb instances are stopped (ports 8700-8762). Main NES 3156209, API 1972355 and every other process were not touched.
