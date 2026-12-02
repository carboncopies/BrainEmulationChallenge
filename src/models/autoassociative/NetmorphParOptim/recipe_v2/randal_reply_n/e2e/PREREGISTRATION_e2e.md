# PREREGISTRATION_e2e: end-to-end test of the fast path on a NEW CA3-like model (written 2026-11-25, before any new growth; not to be edited)

## What is new data
- All growths in this run use seeds never used before and new parameter points. The seeds are drawn by `sample_arch.py` (random 32-bit ints, checked against the used list 11111, 16180, 22222, 27182, 31415, 33333, 44444, 55555, 66666, 77777, 88888, 99999, 20240628). The final networks use 12345, 23456 and 34567.
- **Holdout rule (fixed now):** samples whose index i satisfies i mod 5 == 4 are held out (20%). They are never used to fit a surrogate, to choose hyperparameters or to pick settings.

## Design (Stage 1-2)
- Architecture: `faster_path/D_tool/ca3_arch.json` (Swastik/Randal format, branch rkoene-20261104-schema-tree), emitted by `sample_arch.py`. Base = E4 (`ca3_base_E4`).
- Fixed: 96 pyramidal + 20 interneuron cells, D_synmax at E4 values (Pyr→Pyr 0.0175, others 0.03), dendrite-node attraction.
- Sampled, LHS, n = 50:
  - shape.radius 100–200 µm (hard limits);
  - shape.thickness 20–50 µm;
  - dm.weight (pyramidal axons) 0.1–1.0, log-uniform;
  - interneuron-only axon weight W 0.1–1.0, log-uniform (raw directives `all_interneuron_axons.dm_label=axondm; …direction_model=cell_attraction; …axondm.dm_weight=W`).
- **Screen of never-varied parameters (marked SCREEN):** days 20–25 and minneuronseparation 10–15 µm, sampled in the same LHS.
- Pathway D_synmax is NOT sampled; it is set afterwards by the threshold scan (C2).
- Build `wt/nes-linefix`, nesfarm, ≤ 3 growths per instance, ≤ 28 cores.

## Labels (Stage 3)
Realism tester (profile ca3_verified) and the placement contact counter, run on every growth. Statistics:
- p and spp for Pyr→Pyr, Int→Pyr, Pyr→Int and Int→Int;
- interneuron axon max reach (mean over cells);
- log10 axon ball index.

Seed SD for the error ratios: the 10-seed E4 values (C_samples) for the main run. As a check, the within-setting SD from the 3 final-network seeds.

## Claims, predictions, confidence, pass rules

### C1: surrogates from ~40–60 growths (faster_path/C_samples/RESULTS_C.md)
- **C1a.** Quadratic or GP (best per statistic chosen on the training set by leave-one-out, not on the holdout), fitted on the ~40 training growths. Holdout RMSE ≤ 1.25 × seed SD for at least 4 of the 6 main statistics (p PP, p IP, spp PP, spp IP, reach, log ball). Confidence 55%: there are now 6 inputs, not 2. Pass if ≥ 4/6. PARTLY if 2–3/6.
- **C1b.** Holdout RMSE in units of seed SD lies in 0.5–1.25 for the median statistic. Confidence 50%. Pass rule: median ratio ≤ 1.25.
- **C1c.** Sensitivity is replicated: synapses per pair, reach and ball are driven mainly by pyramidal dm and/or interneuron W, and p mainly by volume (radius, thickness). Confidence 75%. Pass rule: in the fitted quadratic, the largest standardized main effect for spp PP, reach and ball is dm or W, and for p PP it is radius or thickness. W must be the largest effect for spp IP or reach.
- **C1d (SCREEN).** days and minneuronseparation move no main statistic by ≥ 2 seed SD over their hard-limit range. Confidence 60% for minneuronseparation and 40% for days (days sets growth time and probably arbor length). Reported per parameter.
- **C1e.** The sequential search reaches a reachable target region in a median of 5–9 growths. On the new surrogate, run the same simulation as C_samples, with 5 targets (T1 plus 4 random ±1 SD boxes of 1–8% volume). Pass if the median over targets of the median growths-to-hit is ≤ 9 and below 0.5 × random. Confidence 70%.
- **C1f (real check).** I grow 3 settings picked by the search for a reachable target region (defined from the training surrogate before those growths). Pass if ≥ 2 of 3 real growths land inside the target region (each statistic within its bounds). Confidence 50%.

### C2: one growth + D_synmax threshold scan (faster_path/B_hybrid/README.md)
- On each of the 3 final networks, a threshold scan finds D values such that Pyr→Pyr p is in 0.9–10% and Int→Pyr spp ≥ 4, with arbors untouched. Confidence 80%.
- Re-growing the same seed with those D values reproduces the counter's predicted p and spp within 5%. Confidence 70%: segment counts are identical only if the random stream is unchanged. I check this.
- Reach and ball stay outside the targets on all 3. Confidence 85% for ball. For reach, 60%: W and dm may push reach toward 390 µm.
- Pass: band and spp met on ≥ 2/3, and regrowth within 5% on ≥ 2/3.

### C3: the contact counter reproduces each new growth (faster_path/A_template)
- On every new growth, the counter's contacts divided by the real contacts lie within [0.975, 1.025] for every pathway. Confidence 75%: new regimes (low dm, other days and densities) were never calibrated.
- Pass if ≥ 90% of growths meet this on all 4 pathways. PARTLY if ≥ 90% meet it within 5%.

### C4: doublet STDP stores the densest ~8-cell pattern (stdp_lif/README.md)
- Run on a final network grown at E4 D values (comparable to the claim) with 2 patterns: the densest 8-cell set and a random 8-cell set. Also run once on the target-D (realistic p) version if it can be programmed.
- **C4a.** Densest pattern: 75% cues complete ≥ 3/4, the median event ends ≤ 50 ms, and unrelated cues are silent. Confidence 60%.
- **C4b.** Random pattern: 75% cues complete 0/4. Confidence 85%.
- **C4c.** After training, ≥ 1 pair > 6.86 nS or ≥ 1 member > 49.5 nS input. Confidence 80%.
- **C4d.** On the realistic-p network, the densest 8-cell pattern does NOT complete (≤ 1/4). Confidence 75%. This follows from the stdp_lif offline result on sparse tissue.
- Pass for C4: C4a, C4b and C4c all hold.

### C5: timing tuning with stress margin (faster_path/B_timing/README.md)
- If the tooling can take the new STDP-learned assembly at low cost (≤ 2 h of adaptation): CMA-ES (stress 1.15) + NES verification reaches the timing targets on the new assembly in ≤ 3 NES rounds. A B_timing solution from s77777 applied unchanged does NOT pass. Confidence 40% for success, 85% for non-transfer.
- If the adaptation is not cheap, C5 is reported as NOT TESTED, with the reason. Only the untuned Vm figure is shown.

## Targets for the selection (Stage 4)
- Pyr→Pyr p 0.009–0.10;
- Int→Pyr spp ≥ 4;
- interneuron reach 390–870 µm;
- axon ball 0.5–2;
- arbors plausible: total pyramidal axon length within 0.5–2× of E4 and interneuron axon length 21,000–59,000 µm.

Predictions:
- From growth alone, with D at E4 values, the full set is unreachable. Confidence 85%. Specifically, reach ≥ 390 is not reached jointly with ball ≤ 2 (75%).
- With the threshold scan, p and spp become reachable (80%).

## Cost accounting
I report:
- growths, split into sampling, holdout, search, final and regrowth;
- NES sims;
- core-hours, from nesfarm and process CPU times;
- wall time.

These are compared with 700–2,200 per pathway.

## Decision rule for the final verdict
"Valid systematic procedure" requires C1a, C1c, C2 and C3 to pass, and C1e or C1f. Otherwise the answer is PARTLY or NO, stated per stage.
