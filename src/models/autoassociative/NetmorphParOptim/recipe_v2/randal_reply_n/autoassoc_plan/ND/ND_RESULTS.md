# ND results: R1 cell set on Netmorph new defaults plus Randal's hex wrap-around patch (stack a4)

**PREREG_ND.md, sha256 0b02fac673bf…**, frozen 2026-12-30T06:31:20Z (BEC commit 73697682). It ran as job jmy9rbrir7l from 22:31:43 to 00:02:52 PST (rc 0, hash check OK) on my own instance: ports 8770–8774, cores 56–63, login johnjose, batch `autoassoc-ND`.

The instance stopped in the pipeline's `finally` block, and the ports are free. Analysis: `nd_analyze.py` → `runs/analysis_nd.json`. Anything not in PREREG §5/§7 is marked **POSTHOC**. Labels: M = measured, E = estimated, offline or exploratory.

**Status:** this arm, its scan, the selection rules, the hub metrics and the verdicts are **John's proposal, not approved**. Randal has approved none of it.

## Headline
1. **Chosen D_synmax (surface):**
   - Int→Pyr **0.2**, with B-05 109 nS on seed 63121.
   - Pyr→Pyr **0.03**, labelled **A-08 PP FAIL**: even 0.03 gives 2.6–2.95 synapses per pair, above the tester band's 2.5.
   - Pyr→Int and Int→Int 0.2, as in Randal's recipe.
2. **Gates at (0.2, 0.03), on all 3 seeds:**
   - A-01, A-03, A-05, A-06 and B-05 PASS.
   - **A-08 Pyr→Pyr FAIL** (2.63–2.95) and **A-08 Pyr→Int FAIL** (7.5–14.4 per pair against the 3.75 ceiling). Pyr→Int 0.2 is too large for our cells.
3. **Hub: gone by the frozen rule (2 of 3 seeds) (M).**
   - Top-6 in-share is 0.12–0.15, against 0.43–0.48 in R1.
   - Central share is 0.27 / **0.67** / 0.11, against 0.97–0.99 in R1. Seed 63122 keeps a central excess.
   - Axon ball index is 1.6 / 20 / 0.2, against R1's 818 / 690 / 97.
4. **Attractors: still one (E).** Grown networks pass on seeds 63121 and 63123, each with exactly 1 attractor; seed 63122 has no pass. ×1.5 and ×2 have no pass at all. "Several attractors" = **no**.
5. **Key question (P ≥ 2 without H-cap), by the frozen rule: "yes (E)", but this is an artefact. Read as: no.**
   - Grown, untrimmed, reaches capacity 3/0/2 at 13.72 nS and 3/0/3 at 14.7 nS. That holds P=2 on 2 of 3 seeds at both G.
   - But every stored memory in those runs is **the same 64-cell set** (union of patterns = 64; pattern Jaccard 1.0).
   - Recruitment from any cue seed runs away to the 64-cell cap of the one attractor. The frozen O-2 code accepts that, because `pair_distinct` only requires engram overlap ≤ pattern overlap + 0.05 and never requires the patterns themselves to differ.
   - **POSTHOC:** if stored patterns must have pairwise Jaccard < 0.5 (the n_attr threshold), the maximum capacity is **1** in all 180 jobs, so P ≥ 2 is **not** reached. This flaw never showed in O-2, whose maximum capacity was 1 (DEVIATIONS ND-1).
6. **Prediction score:** Brier **0.231** over 19 predictions; 9 of 14 directional predictions right. The table is below.
7. **Determinism:**
   - The repeat growth (seed 63121, IP 0.1, PP 1.0) differs from its twin in every fingerprint.
   - The 10 growths of seed 63121 give 8 distinct fibre-node sets, so the phase-1 arms differ in growth, not only in synapse detection.
   - Three growths are identical in nodes and in Pyr→Pyr contacts: one from phase 1 (8 concurrent), the PP fallback (grown alone) and one from phase 2 (3 concurrent) (M).

## 1. Scan on seed 63121 (phase 1 + fallback; M; tester on w1 copies for B-05)

| growth | IP | PP | B-05 nS | A-09 | Pyr→Pyr spp (p) | Pyr→Int spp | top-6 in | central | ball pyr ax |
|---|---|---|---|---|---|---|---|---|---|
| s1-ip0.1-pp1 | 0.1 | 1.0 | 89.2 | 7.08 | 13.48 (0.61) | 7.49 | 0.197 | 0.298 | 1.5 |
| s1-ip0.1-pp1-rep | 0.1 | 1.0 | 80.7 | 6.51 | 10.22 (0.68) | 8.26 | 0.166 | 0.341 | 2.0 |
| s1-ip0.15-pp1 | 0.15 | 1.0 | 96.4 | 7.50 | 12.58 (0.64) | 8.19 | 0.189 | 0.240 | 1.3 |
| s1-ip0.2-pp1 | 0.2 | 1.0 | 109.2 | 8.32 | 12.15 (0.65) | 6.76 | 0.208 | 0.301 | 1.7 |
| s1-ip0.3-pp1 | 0.3 | 1.0 | 134.7 | 10.38 | 12.80 (0.64) | 7.27 | 0.194 | 0.308 | 1.6 |
| s1-ip0.4-pp1 | 0.4 | 1.0 | 150.0 | 11.22 | 12.46 (0.64) | 8.00 | 0.171 | 0.222 | 1.0 |
| s1-ip0.1-pp0.3 | 0.1 | 0.3 | 89.3 | 7.08 | 7.23 (0.53) | 7.47 | 0.188 | 0.293 | 1.6 |
| s1-ip0.1-pp0.1 | 0.1 | 0.1 | 82.3 | 6.56 | 4.25 (0.50) | 7.79 | 0.171 | 0.336 | 2.4 |
| s1-ip0.1-pp0.03-fb | 0.1 | 0.03 | 89.3 | 7.08 | 2.95 (0.40) | 7.47 | 0.150 | 0.270 | 1.6 |

- B-05 rises with IP about as estimated (E prereg: 84 at about 0.22). It is in band from 0.15 to 0.3. At 0.1 it is 80.7–89.3, depending on the growth.
- **Selection note:** `nd_select` keyed rows by D, so the repeat growth's values (80.7 nS; spp 10.22) stood in for IP 0.1 / PP 1.0. That changes no choice: IP\* is 0.2 either way, since 109 is closest to 112, and PP 1.0 fails either way (ND-2).
- **PP:** no Pyr→Pyr value reached the band. 0.03 was the single allowed fallback, at 2.95, so PP\* = 0.03, labelled FAIL per §2.3.
- Phase-1 wall: 27.9 min for 8 concurrent growths. Total growths: 12 of the 15 budgeted, with no regrowths.

## 2. Gate table at the chosen arm (IP 0.2, PP 0.03; tester a4, ca3_verified, STEP1 v4; M)

| gate | 63121 | 63122 | 63123 | band |
|---|---|---|---|---|
| A-01 interneuron share | PASS 0.123 | PASS 0.123 | PASS 0.123 | 0.07–0.125 |
| A-03 Int axon length µm | PASS 55,752 | PASS 51,988 | PASS 48,954 | 21k–59k |
| A-05 Pyr dendrite µm | PASS | PASS 11,661 | PASS | 9.3k–15.8k |
| A-06 Int dendrite µm | PASS | PASS 9,475 | PASS | 7k–11k |
| A-08 Pyr→Pyr spp | **FAIL 2.95** | **FAIL 2.63** | **FAIL 2.80** | 0.75–2.5 (lit. ≤ 2.0) |
| A-08 Pyr→Int spp | **FAIL 7.47** | **FAIL 14.40** | **FAIL 13.39** | 0.75–3.75 |
| A-09 Int→Pyr spp (report) | 8.72 | 8.37 | 7.58 | ref 2–12 |
| B-05 nS (w1) | PASS 112.0 | PASS 111.9 | PASS 99.6 | 84–140 |
| Pyr→Pyr p | 0.40 | 0.47 | 0.37 | (R1 0.12) |

## 3. Hub metrics against R1 (M; same code, `reference_hub.json`)

| metric | ND 63121 | ND 63122 | ND 63123 | R1 Hp1 | Hp2 | Hp3 |
|---|---|---|---|---|---|---|
| top-6 in-share (rule ≤ 0.20) | **0.150** | **0.127** | **0.120** | 0.43 | 0.43 | 0.48 |
| central share r 100 µm (rule ≤ 0.60) | **0.270** | 0.674 | **0.110** | 0.973 | 0.986 | 0.978 |
| hub gone on this seed | yes | no | yes | – | – | – |
| Gini in-load | 0.40 | 0.38 | 0.32 | 0.77 | 0.78 | 0.78 |
| in-load median / max nS | 116 / 588 | 125 / 495 | 116 / 391 | 4.9 / 361 | 5.4 / 450 | 5.9 / 552 |
| cells > 240 nS | 22 | 27 | 15 | 2 | 4 | 2 |
| ball_index.axon.pyramidal | 1.6 | 20.3 | 0.2 | 818 | 690 | 97 |

**Verdict: hub gone (2 of 3 seeds).** Load is now spread; it is no longer concentrated in a few cells. But overall Pyr→Pyr drive is much higher: p 0.37–0.47 against 0.12, and 15–27 cells above 240 nS against 2–4. So the network is dense, not hub-shaped.

## 4. Attractors (E; cue 0.75, G 13.72 nS)

| base | 63121 n_pass / n_attr | 63122 | 63123 |
|---|---|---|---|
| grown | 305 / **1** (best 64, overlap 0.92) | 0 / 0 | 147 / **1** (best 64, overlap 0.84) |
| ×1.5 | 0 / 0 | 0 / 0 | 0 / 0 |
| ×2 | 0 / 0 | 0 / 0 | 0 / 0 |

Several attractors = **no**. ×1.5 and ×2 fail because their engrams grow to 84–105 cells and break the checks.

## 5. O-2 capacity (E; frozen o2lib; median over 3 draws for trimmed arms; seeds 63121/63122/63123)

The table shows capacity by the frozen rule, then the POSTHOC distinct capacity (stored patterns with pairwise Jaccard < 0.5).

| base | E_max | G 13.72 frozen | 13.72 distinct | G 14.7 frozen | 14.7 distinct |
|---|---|---|---|---|---|
| grown | none | **3/0/2 → P=2** | 1/0/1 → P=1 | **3/0/3 → P=2** | 1/0/1 → P=1 |
| grown | 240 | 1/1/1 → P=1 | 1/1/1 | 1/1/2 → P=1 | 1/1/1 |
| grown | 150 | 3/1/2 → P=2 | 1/1/1 | 3/1/2 → P=2 | 1/1/1 |
| grown | 100 | 1/1/2 → P=1 | 1/1/1 | 1/1/1 → P=1 | 1/1/1 |
| ×1.5 | none | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| ×1.5 | 240 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| ×1.5 | 150 | 1/1/1 | 1/1/1 | 1/1/2 | 1/1/1 |
| ×1.5 | 100 | 1/1/2 | 1/1/1 | 1/1/3 | 1/1/1 |
| ×2 | none | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| ×2 | 240 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| ×2 | 150 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| ×2 | 100 | 1/2/2 → P=2 | 1/1/1 | 1/1/1 | 1/1/1 |

- Frozen maximum capacity: 5 (grown, E_max 150, one draw). Distinct maximum: **1** in all 180 jobs.
- Wherever the frozen capacity is ≥ 2, the stored patterns overlap with Jaccard 0.97–1.0 and their union is 64 cells.
- Every trimmed arm holds P=1 at both G. The untrimmed ×1.5 and ×2 hold nothing.
- **Against O-2 on the center-line H networks** (`o2/RESULTS_O2_GNEEDED.md`): P=1 was held by 15 of 20 arms there, with maximum capacity 1. Here P=1 is held in 10 of 12 arms at 13.72 (all except untrimmed ×1.5 and ×2), and maximum distinct capacity is still 1.
- **Key question:**
  - Frozen §5 rule: **yes (E)**. Grown untrimmed holds P=2 at 13.72 and 14.7.
  - POSTHOC, distinct patterns required: **no**. P ≥ 2 is still not possible without H-cap; the patch turns the hub into one dense 64-cell attractor.

## 6. Predictions (PREREG §7)

| # | prediction | p | outcome |
|---|---|---|---|
| 1 | phase-1 completes, no warnings, no regrowth | 0.75 | ✔ |
| 2 | repeat identical in all fingerprints | 0.40 | ✘ (correct direction) |
| 3 | IP arms identical nodes and Pyr→Pyr | 0.40 | ✘ (correct direction) |
| 4a | B-05 at IP 0.1 < 84 nS (primary growth) | 0.65 | ✘ 89.2 (the repeat was 80.7) |
| 4b | IP\* is 0.2 or 0.3 | 0.50 | ✔ 0.2 |
| 4c | IP fallback needed | 0.30 | ✘ (correct direction) |
| 5 | A-09 at IP\* in 2–12 (3 of 3) | 0.80 | ✔ |
| 6 | PP 1.0 fails A-08 (spp > 2.5) | 0.70 | ✔ 13.5 |
| 7a | A-01, A-05, A-06 pass on 3 of 3 | 0.65 | ✔ |
| 7b | A-03 passes on 3 of 3 | 0.40 | ✔ (wrong direction) |
| 7c | A-08 Pyr→Int passes on 3 of 3 | 0.50 | ✘ |
| 8a | central ≤ 0.60 on 3 of 3 | 0.60 | ✘ (0.67 on 63122) |
| 8b | top-6 ≤ 0.20 on 3 of 3 | 0.50 | ✔ |
| 8c | ball index ≤ 10 on 3 of 3 | 0.50 | ✘ (20.3 on 63122) |
| 9 | several attractors | 0.35 | ✘ (correct direction) |
| 10a | key question yes (frozen rule) | 0.25 | ✔ (artefact, §5; wrong direction) |
| 10b | maximum capacity ≥ 2 anywhere (frozen) | 0.35 | ✔ (artefact; wrong direction) |
| 11 | grown untrimmed holds P=1 at 13.72 | 0.50 | ✔ |
| 12 | phase-1 wall ≤ 45 min | 0.60 | ✔ 27.9 min |

- Brier 0.231 (19 predictions); 9 of 14 directional (p ≠ 0.5) right.
- With the POSTHOC distinct capacity, 10a and 10b would be ✘, giving Brier 0.189 and 11 of 14. That is not the frozen score.

## 7. Limits and what this means
- **IP\* and PP\* rest on one seed, and growth is not repeatable.** At a fixed seed, B-05 varied by 80.7–89.3 nS and Pyr→Pyr spp by 10.2–13.5 between growths.
- G_needed and E_max come from center-line networks. The offline model has no inhibition timing.
- **Next levers (John's proposal, not approved):**
  - Pyr→Int D_synmax well below 0.2 (about 0.05) for A-08 Pyr→Int.
  - Pyr→Pyr below 0.03, or a contact-fraction change, for A-08 Pyr→Pyr.
  - A capacity rule that requires distinct patterns, before any O-2 claim on these networks.

## Files
- `ND/runs/`: grow_*, score_*, decision.json, pipeline.json, final_nd.json, analysis_nd.json.
- `ND/nd_analyze.py`.
- Tester output: `ND/tester/`.
- NES models: `ND-<name>-<stamp>` under johnjose.
