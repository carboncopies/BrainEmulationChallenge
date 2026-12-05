# PREREG_bias: NES STDP index-order bias (written 2026-12-04, before any counted sim)

Task from CoS (John approved): measure the index-order bias found on 2026-11-26 (`stdp_lif/README.md`, `LIFTEST_NOTES.md` section 2), size it, and find a workaround. No NES source change. Own instances only, ports 8200+ (never 7999/8000/8001). Total <= 24 cores, <= 60 GB RAM.

## Background (from source reading, stdp_lif)
`LIFCReceptorData::STDP_Update` runs at every post spike; t_pre = pre cell's *last* spike; dt = t_post - t_pre + 4 ms (Shift -4); potentiation only (A+ 0.027, tau 7 ms, kernel dt/tau e^(-dt/tau)); weight clamped [0,1]; AMPA only. The step loop updates neurons in index order. Hypothesis H1: when pre and post spike in the same simulation step, only pre-index < post-index pairs see the pre spike; the reverse pairs see the previous volley.

## Questions
Q1 Does potentiation depend on neuron index (position in the simulation neuron list) or on something else (ID value, connection creation order)?
Q2 How large is the effect (per-volley dw forward vs backward; asymmetry index AI = (F-B)/(F+B))?
Q3 Which protocol or setting removes it: (a) Dt 0.1 ms, (b) sub-step precise time offsets, (c) doublet (second volley 3 ms later), (d) whole-step staggering in a random order per volley (symmetric protocol), (e) time-reversed order as a control?
Note on "creation order": in NES a neuron's ID is its position in the Neurons vector, assigned at creation (model file order). Index and creation order are the same variable and cannot be separated by any API call. I test index; I report dw vs ID and vs |index gap| to show it is the sign of the index difference, not ID magnitude. "Randomized index assignment" therefore only permutes which pairs are forward; it does not remove the bias, so it is not tested as a workaround (it would also need a new model file, which is a model change). A reference-correction (post-hoc rescale of weights) is not tested: the potentiation of backward pairs is lost, not mis-scaled.

## Design
Network: V2T140 saved model `ovg3-V2T140-0000` (155 cells: interneurons ids 0-26, pyramidal 27-154). Two builds: **std** (nes-std-build, the one used for recall; instance S, API 8200/NES 8202) and **lf** (nes-linefix, the build where the bias was found; instance L, API 8210/NES 8212). SetSTD never sent. STDP on; LIFC abstracted functional on; precise spike times on. Forced spikes only (SetSpecificAPTimes), no other input.
Cell set: 40 pyramidal cells, drawn at random (seed crc32 'stdp_enc-bias') among pyramidal cells with at least 1 AMPA partner inside the set, so that forward and backward pairs both exist; I report n forward (pre idx < post idx) and n backward pairs (AMPA pyr->pyr inside the set).
Each sim: 40 volleys, 150 ms apart (6 s), forced cells only; weights read (GetConnectome) before and after; dw per AMPA pair. Inside-set pairs are the test; all other pairs are a control (should not move by > 1e-3 except pairs onto cells of the set that fire secondarily; secondary spikes are counted).
Conditions (volley = every one of the 40 cells forced once):
- C1 simultaneous, Dt 1.0 (LIFtest default)
- C2 simultaneous, Dt 0.1
- C3 sub-step jitter: each cell at t + U(0, 0.9) ms (random per cell and volley), Dt 1.0
- C4 permuted chain: cells 1 ms apart in a fresh random order per volley, Dt 1.0 (symmetric protocol, window 40 ms)
- C5 doublet: volley at t and again at t+3 ms, Dt 1.0 (the stdp_lif workaround)
- C6 doublet, Dt 0.1
- C7 time-reversed chain: cells 1 ms apart in descending index order, Dt 1.0 (control: time should beat index when steps differ)
- C8 sub-step reversed: descending index order spaced 0.02 ms (whole volley inside one 1-ms step), Dt 1.0 (does precise time order beat index order inside a step?)
Runs: S build C1-C8 (8 sims); L build C1, C4, C5, C7 (4 sims). Total 12 sims, one pass each, deterministic simulator (Seed 0), no repeats unless a sim fails for an infrastructure reason (reported). If C4 or C5 leaves a residual asymmetry, one extra sim is allowed for a refinement (e.g. doublet spacing 2 or 5 ms); it is logged as an addendum before it runs.

## Metrics
F = mean dw per volley over forward in-set pairs, B = same over backward; AI = (F-B)/(F+B); also the fraction of pairs with dw > 0.001. dw vs |index gap| (bins). Decreases anywhere. Secondary (non-forced) spikes among the 40 cells.
Bias present: AI > 0.5 in C1. Workaround accepted: |AI| < 0.15 and B >= 0.8 F in that condition (and F >= 0.5 of the C1 F value, i.e. learning is not just lost), and pairs outside the set unchanged.

## Predictions (confidence)
P1 C1 and C2: AI > 0.9, F per volley within 0.007-0.010 (analytic 0.0087 at dt 4 ms), B < 0.0005 (90%).
P2 C3 (sub-step jitter) still biased by index, AI > 0.8: inside one step the order is index, not precise time (70%).
P3 C8 (reversed precise times inside a step) still forward-only, AI > 0.8 (70%).
P4 C4 (random chain) and C5/C6 (doublet) symmetric: |AI| < 0.15 (80%); C5 F per volley about 2x C1 (two volleys plus 3 ms and 4 ms-kernel terms), so weights saturate about twice as fast (65%).
P5 C7 reverses the sign: AI < -0.5 (85%).
P6 L and S builds agree within 10% on F and B (80%).
P7 dw depends on the sign of the index gap only, not on ID value or on |gap| beyond the chain-time effect (75%).
P8 no weight decreases anywhere (80%).
P9 secondary spikes among the 40 cells: none in any condition (75%).

## Cost
12 sims x 6 s simulated; V2T140 about 7 s wall per simulated second plus loading (about 1-2 min per sim, <= 3 at a time per instance, 2 cores each). Peak RAM < 8 GB per instance. Total load <= 8 cores.

## Cleanup
Instances stopped by verified PID (cwd check) when done; sims deleted in `finally`. Files kept in stdp_enc/.

## Addendum 1 (2026-12-04, written after the 12 planned sims, before any refinement sim)
The 12 planned sims are done (results in BIAS.md). Two clauses of the workaround-acceptance rule were not cleanly met by the planned candidates: C4 (random chain, Dt 1, 1 ms spacing) is unbiased (AI -0.03) but learns at 0.33 of C1's rate (kernel shrinks with the chain gap; F 0.0029 vs 0.0087 per volley); C5 (doublet) has AI 0.12 but B/F 0.78 (< 0.8). Cause by arithmetic: a doublet gives forward pairs two dt = 4 ms events (2 x 0.0087) and backward pairs one dt = 7 ms event (0.0099). Refinement (S build only, <= 3 sims, same 40-cell set, 40 volleys, 150 ms apart unless stated):
- R1 fine permuted chain: fresh random cell order per volley, cells 0.1 ms apart, Dt 0.1 ms (all gaps <= 4 ms, i.e. kernel dt 4-8 ms near the peak; different steps, so time order, not index, decides).
- R2 as R1 but alternating a random order and its exact reverse (pair-exact symmetry).
- R3 as R1 with 100 random pyramidal cells (the upper end of the planned memory size; chain window 10 ms), 40 volleys.
Predictions (confidence): R1 |AI| < 0.10 and F, B each within 0.007-0.0095 per volley (65%); R2 |AI| < 0.05 and pair-level CV(dw) <= R1's (60%); R3 |AI| < 0.15 and F within 25% of R1's F (60%); no weight decrease (80%). Acceptance rule unchanged but the rate clause is replaced by "F >= 0.8 x C1's F": the aim is a protocol that is both symmetric and as fast as the biased one. Cost: Dt 0.1 sims, about 1-2 min each.

## Addendum 2 (2026-12-04, after R1-R3, before the next sim): a bug and an unexpected result
- Bug: R3 was meant to use 100 cells but `run()` called `cellset()` without the condition, so R3 ran the same 40 cells as R1. That file is kept as `raw/bias_S_R3_INVALID_40cells.json` and is not a result. R3 is re-run after the fix (this is the planned sim, not an extra one).
- Unexpected: R1, R2 and the invalid R3 give almost identical per-pair dw (pair-level correlation 0.98-0.99 between runs with different random orders; mean F 0.0058, B 0.0082 per volley, AI -0.17), and the per-pair dw does not follow the precise-time prediction (corr -0.08) nor the index-order model. So at Dt 0.1 with 0.1 ms spacing the random order is not what sets dw. Hypothesis H2: the order or timing of forced spikes is quantized (for example forced times snapped to a coarser grid, or applied together within one update), so random order is lost. This is not analysed further by guesswork: one diagnostic sim (D1: R1 schedule, 3 volleys only, spike times of all forced cells saved, Dt 0.1) tests whether forced spike times keep their 0.1 ms offsets. Plus the corrected R3. Total extra sims: 2. Prediction: D1 recorded spike times are quantized to a grid coarser than 0.1 ms (55%); they keep the offsets (45%). The statement of the workaround in BIAS.md waits for this.
