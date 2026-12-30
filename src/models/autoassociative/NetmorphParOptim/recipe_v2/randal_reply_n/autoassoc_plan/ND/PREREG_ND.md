# PREREG ND: our R1 cell set grown on Netmorph's new defaults with Randal's hexagonal wrap-around patch

Written 2026-12-30, before any ND growth. Stack a4, now the default (NES eef6f1819, Netmorph 2bba628, API 7f0133a44, PythonClient 1989c65, tester BEC 0a70345c; `a4_stack/REPORT.md`, commit ba1ffee7). PROTOCOL v2.0.1: this file and the code are frozen before the first growth. Labels: M measured, E estimated or exploratory.

**Status:** John chose to test on a4 and to run this new-defaults arm (2026-12-29/30). Everything else is **John's proposal, not approved**: the arm, the D_synmax values, the selection rules, the hub metrics and the verdict rules. Randal has approved none of it.
- Randal's recipe (BEC 0d675abf, f7018bd0) is used only as the source of the patch and of the Pyr→Int and Int→Int values.
- This arm is separate from p8's compat reruns (R1R).

## 1. Questions
1. Which Int→Pyr surface D_synmax (IP) makes our 146-cell network meet B-05 (mean 84–140 nS per pyramid at GABA weight 1) and A-09 (mean contacts per Int→Pyr pair, reference 2–12)?
2. Do the other gates still pass at that value? These are A-01, A-03, A-05, A-06 and A-08 (Pyr→Pyr and Pyr→Int).
3. Does the single hub cluster, the "axon ball" behind O-2's single attractor, disappear? Randal's patch is meant to stop axons balling up at the centre.
4. **Key question (E): does P ≥ 2 become possible without H-cap?** Tested with the offline O-2 method at G_needed 13.72 nS, with 14.7 nS as a check.

## 2. Recipe, arms and runs

### 2.1 Recipe (`nd_recipe.py`)
The base is the H recipe of the same seed: `combo_h/grow/H<n>/design/sheets/effective/s0000.netmorph`, the text R1 sent but without R1's D_IP edit. That is 128 pyramids (region In) and 18 interneurons (region In_int), 22 days, seeds 63121–63123. The changes, and nothing else:
- **New defaults:** `neurite_diameter_model=rall;` is removed, so the default path_distance diameters apply, and with them avoid_fibres. There is no `netmorph_compat` line, so `synapse_distance=surface` and the other 2026-12 defaults apply. This equals `netmorph_rules.apply(txt, 'newdefaults')`, which the runner asserts and records.
- **Randal's patch (0d675abf):**
  - In and In_int change from disc to `hexagon`, radius 200 → **220 µm** (centre to corner; the same area as the disc of r 200; thickness 50 kept);
  - `attraction_wraparound=In;` is set explicitly, since it is off by default (p5 audit, 8359e47). It repeats the attraction of all regions with In's tile;
  - `attraction_half_distance=3` on both axon attraction chains: `all_axons.axondm`, and `all_interneuron_axons.axondm`, which our recipe adds;
  - our dm_weights (1.0 for pyramidal axons, 0.1 for interneuron axons) are kept.
- **D_synmax, surface gaps,** set explicitly at the end; the final center-line override lines PP 0.017 and IP 0.15 are removed:
  - Pyr→Int **0.2** and Int→Int **0.2** (Randal);
  - Int→Pyr = the scan value;
  - Pyr→Pyr = **1.0** (Netmorph's default, which Randal leaves unset), or a PP-arm value.

### 2.2 Phase 1: seed 63121, 8 growths at once on one NES
- **IP scan:** IP ∈ {0.1 (Randal and Netmorph default), 0.15, 0.2, 0.3, 0.4}, each at PP 1.0.
- **PP arms:** PP ∈ {0.3, 0.1} at IP 0.1. These are added because Pyr→Pyr 1.0 (spine reach) may break A-08. Our 0.017 was a center-line value, now obsolete, like D_IP 0.40.
- **Determinism:** a repeat of (IP 0.1, PP 1.0).
- Under the surface rule, D_synmax is applied after growth (Netmorph `synapse_formation_model.cc`). So arms on one seed differ only in synapse detection if growth is deterministic. Prediction P3 tests that.

### 2.3 Selection (frozen in `nd_select.py`; uses seed 63121)
- **IP\*:** among the PP-1.0 growths whose B-05 mean (tester on the w1 copy, else the offline value) is in 84–140 nS **and** whose A-09 mean is in 2–12, take the one with B-05 closest to 112 nS (tie: smaller D).
  - If none qualifies, one fallback growth at the D where the line through the bracketing pair (else the two highest or the two lowest D) reaches 112 nS. The D is rounded to 0.01 and clipped to [0.02, 1.0].
  - If the fallback also fails, IP\* = the arm closest to 112, labelled B-05 FAIL.
- **PP\*:** among the IP-0.1 growths whose Pyr→Pyr mean synapses per connected pair is in the tester's A-08 band 0.75–2.5, take 1.0 if it passes, else the largest passing value.
  - If all are above 2.5, one fallback at PP 0.03.
  - If that still fails, PP\* = the value nearest the band, labelled A-08 PP FAIL.
- The corrected literature bound (≤ 2.0, `LIT_RANDAL_DEC15.md`) is reported, not used for selection.

### 2.4 Phase 2
(IP\*, PP\*) on 63122 and 63123, and on 63121 if that combination was not grown in phase 1 or as the fallback. The 3-seed set is the chosen arm.

### 2.5 Budget
8 + at most 2 fallbacks + at most 3 + at most 2 regrowths for failed growths = **15 growths at most**. Nothing else is grown.

### 2.6 Infrastructure (`nd_pipeline.py`, `inst_nd.sh`)
- Own NES and API on ports **8770–8774**, cores **56–63** (≤ 8), nice 10, default storage `/var/lib/BrainGenix/NES`. The instance is stopped by a `finally` block.
- John's own login (johnjose), checked on this instance on 2026-12-30.
- Stored items carry `bgx_meta` batch **autoassoc-ND**, sample = seed, tags `[john, autoassoc, stack-a4, newdefaults]`, parameters {network, stamp, ip, pp}.
- Completion is checked from the files:
  - `.synapses` present and non-empty;
  - 146 neurons in the Netmorph output and in the saved model;
  - no warning in the Netmorph warnings file naming one of our new options (attraction, D_synmax, shape, diameter, avoid, synapse_distance) as unknown, unused or invalid. This is also the parse check, since no standalone Netmorph exists.
- Weight 1 for B-05 is a tester-only offline copy, W = 1 on every GABA receptor (the R0/R1 route). It is not registered in NES; it would be needed only if ND goes on to simulations.

## 3. Measures per growth (`nd_score.py`)
- **Tester** (a4, `--profile ca3_verified --step1 STEP1_ASSUMPTIONS_v4.json`):
  - on the Netmorph folder: A-01, A-03, A-05, A-06, A-08, A-09, and `ball_index.*`;
  - on the w1 copy (`--format nes --cell-types <folder>`): B-05.
- **Offline, from the `.synapses` file:**
  - A-09: Int→Pyr p, mean, median, p90, max, and share of pairs above 12;
  - B-05: GABA contacts × 0.8 nS × weight 1 per pyramid (mean, p10, median, min, share ≥ 84);
  - A-08: Pyr→Pyr and Pyr→Int p and synapses per pair.
  - Receptor g per contact on a4 is unchanged (smoke model: AMPA 0.98, GABA 0.8, NMDA 0.55 nS at W 0.2; M).
- **Fingerprints** (sha256 of sorted text, neuron index instead of address labels):
  - all contacts (pre, post, receptor, count);
  - synapse points (3 decimals);
  - fibre nodes (root, continuation, bifurcation, growth cone; coordinates to 3 decimals);
  - the Pyr→Pyr and Int→Pyr contact sets.
- **Hub load and spatial metrics** (`nd_hub.py`), on G[pre, post] = Pyr→Pyr AMPAR contacts × 0.98 nS (the O-2 graph construction):
  - **load:** in-load median, p99 and max; cells > 240 nS; Gini of in-load and out-load; share of all Pyr→Pyr input received by the top 6 pyramids (5 %), and share of output sent by the top 6;
  - **spatial:** share of Pyr→Pyr contacts within 100 µm (xy) of the soma centroid (uniform over the patch: about 25 %), and beyond 200 µm.
- **Cost log:** one row in `autoassoc_plan/COST_LOG.csv`.

## 4. Offline stage on the chosen 3-seed set (E; `nd_final.py`)
- **Attractor metrics** (`nd_hub.attractors`: cue 0.75, G 13.72 nS, wf 0.1, the O-2 candidate seeds), per base graph (grown, ×1.5, ×2):
  - n_pass, the number of single-memory passes;
  - the best single engram;
  - overlap_med, the median share of each passing engram inside the best one;
  - n_attr, the number of distinct attractors: passing engrams taken by size, counted if Jaccard < 0.5 with every one already counted.
- **O-2 capacity:**
  - Method: frozen `o2/o2lib.py`, unchanged (trim, capacity, verdict rule: "holds P" = capacity ≥ P on at least 2 of 3 networks).
  - Arms: grown, ×1.5 and ×2, each at E_max none/240/150/100 with draws 0–2, cue 0.75, at G 13.72 and 14.7 nS. That is 180 jobs on 8 workers.
  - Network k uses O-2's index, so the seeded candidate and trim streams are the same.
  - Fair (b) arms are not built: there are no candidate-distance counts for these growths.
  - G_needed was measured on H′1 (center-line, rall), so its use here is E.

## 5. Verdict rules
- **Gates:** per seed, at the chosen arm. "Pass" = PASS on all 3 seeds, as in R1.
- **Hub gone:** on at least 2 of 3 seeds, the top-6 in-share is ≤ 0.20 **and** the central share within 100 µm is ≤ 0.60.
  - R1 reference (M, `reference_hub.json`): Hp1/2/3 0.43/0.43/0.48 and 0.973/0.986/0.978.
  - Tester `ball_index.axon.pyramidal` is reported (R1: 818/690/97); no gate.
- **Several attractors:** n_attr ≥ 2 on at least 2 of 3 seeds, on the untrimmed base with the most passes. R1: 1 on every seed and base that has any pass.
- **Key question:** "P ≥ 2 without H-cap" = **yes (E)** if some untrimmed base (grown, ×1.5 or ×2) holds P = 2 at G 13.72; **conditional** if only a trimmed arm does, or it holds only at 13.72 and not at 14.7; **no** otherwise.
  - The reference is O-2 at 13.72 on H graphs: maximum capacity 1 everywhere (`o2/RESULTS_O2_GNEEDED.md`).

## 6. Feasibility and reference, done before freezing (PROTOCOL v2 G1)
- **Reference** (`nd_reference.py` → `reference_hub.json`, M, offline): the same metric code on H1–H3 (the O-2 graphs, checked equal to `G_H*.npy`) and on R1's Hp1–Hp3.
  - Hp1/2/3 in-load max: 361/450/552 nS; cells > 240: 2/4/2; Gini in-load 0.77/0.78/0.78.
  - Attractors at 13.72: grown n_pass 0/142/0; ×1.5 22/505/15, all with n_attr 1 and overlap 1.0/1.0/0.93; ×2 0/0/325, with n_attr 1.
  - So the R1 networks show one centre-heavy hub cluster and one attractor. The metrics separate that from a spread network: uniform is about 25 % central, and the top 5 % of a random graph receives about 7 % of input.
- **B-05 estimate (E):**
  - Center-line scan on H (`dscan_H1.log`): B-05 ≈ 249 nS per µm × D.
  - a4 smoke (`a4_stack/smoke/compare_a3_a4.txt`): at the same Int→Pyr D, the new defaults give 1.53× the center-line contacts (Int>PyrMid 3,268 vs 2,135). Netmorph's default D_synmax does not depend on the rule (`synapse_formation_model.cc`).
  - So surface B-05 ≈ 38 nS at 0.1, 84 nS at about 0.22, and 140 nS at about 0.37, if the ratio holds at every D. That is why the scan runs to 0.4, with one fallback.
- **Code check:**
  - `nd_score.network` on the a4 smoke output reproduces p4's receptor counts exactly (2,334 / 3,280 / 1,828), and its fingerprints are stable on reread.
  - `nd_select` was tested on constructed scores: in band, bracketed fallback, accepted fallback, PP fallback.
  - The instance was made, started (login johnjose), and stopped.
- **No criterion depends on an unreachable value.** B-05 is reachable by the scan or the fallback range if the estimate is right within about 2×. The hub thresholds sit between R1 and a uniform network.

## 7. Predictions (confidence)
1. All 8 phase-1 growths complete, with no warnings on our lines, and without a regrowth (75 %).
2. The repeat growth is identical to its twin in all fingerprints (40 %). Netmorph documents growth with avoid_fibres as order-dependent when multithreaded (`doc/determinism.md`); a4's compat repeat was identical, but without avoidance.
3. The IP arms at PP 1.0 have identical node and Pyr→Pyr fingerprints (40 %; 90 % if P2 hits).
4. B-05 mean at IP 0.1 is below 84 nS (65 %). IP\* is 0.2 or 0.3 (50 %). A fallback growth is needed for IP (30 %).
5. A-09 mean at IP\* is in 2–12 (80 %).
6. PP 1.0 fails A-08, with Pyr→Pyr spp > 2.5 (70 %). (Smoke (c): about 4.8 per pair in PyrIn>PyrIn at the default.)
7. At the chosen arm, on 3 of 3 seeds:
   - A-01, A-05 and A-06 pass (65 %);
   - A-03 passes (40 %). R1's interneuron axons are at 50–54k of a 59k upper bound, and the new defaults made fibres about 29 % longer in the smoke;
   - A-08 Pyr→Int passes at 0.2 (50 %).
8. Hub, at the chosen arm, on 3 of 3 seeds:
   - central share ≤ 0.60 (60 %);
   - top-6 in-share ≤ 0.20 (50 %);
   - `ball_index.axon.pyramidal` ≤ 10 (50 %).
9. Several attractors (rule §5) (35 %).
10. Key question "yes": some untrimmed base holds P = 2 at 13.72 (25 %). Maximum capacity ≥ 2 on any seed in any arm (35 %).
11. Grown, untrimmed, holds P = 1 at 13.72 (50 %).
12. Phase-1 growth wall ≤ 45 min (60 %).

## 8. Limits
- The O-2 stage is the offline threshold model, with no inhibition timing (R2: GABA arrives after the target spike, but it cuts uncued recruitment).
- G_needed 13.72 was measured on center-line networks.
- E_max values come from H/H′.
- One seed decides IP\* and PP\*.
- Selection uses offline A-08 spp, which is the tester's metric. The tester's A-08 status is reported next to it.
- The hub verdict uses 2 metrics chosen here; others are reported.

## 9. Run
- **Command:** `nd_pipeline.py` (a4 venv, `-I`), registered with the job runner as task newdefaults-arm. It checks `FROZEN_ND.sha256` first.
- **Analysis:** `nd_analyze.py`, written after the run and limited to §5 and §7. Anything else is labelled post hoc.
- **Deviations:** go to `autoassoc_plan/DEVIATIONS.md` (ND-n entries).

## 10. Frozen files
Listed in `FROZEN_ND.sha256`; the freeze time is in `FROZEN_ND_AT.txt`; the git commit contains them.
