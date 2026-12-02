# stdp_lif: LIFtest-style STDP training on grown NetMorph models + per-cell neuron parameters (2026-11-25)

**What was run.** 24 simulations (12 jobs x train + test), none failed, no reruns, every sim deleted (24 "deleted" lines), all 6 V-arm model copies removed. Own instance only: nes-linefix build, API 8600 / NES 8602 (`inst.sh`; NES 4018106 / API 4019693, peak RSS 5.1 GB, no restart needed), <= 3 sims at once. Main NES 3156209 / API 1972355 and the std_nes / nc_study / multi_instance instances (8001, 8009-8011, 8400-8412) untouched. No NES source change, no git, no email, no Drive. Wall: 12 jobs x 9-12 min, 42 min queue.

**Files.** `LIFTEST_NOTES.md` (Part 1), `NEURON_PARAM_DISTRIBUTION.md` (Part 3), `PREREGISTRATION_stdp.md` (written before any sim, unedited), `DEVIATIONS.md`, `offline_patterns.py/.json/.log` (10 grown E4 graphs, threshold model), `offline_x3.py/.json` (morph_tests2 x3 arms), `neuron_dist.py`, `run_stdp.py`, `run_queue.py`, `queue.log`, `analyze.py` -> `results_tables.md`, `results.json`, `raw/`, `logs/`.

## Short answer
1. **LIFtest's protocol exactly as written (one simultaneous forced volley per presentation) stores nothing usable on the grown graphs: 0 of 32 75%-cue tests complete (2 models x 2 neuron arms x 2 patterns x 4 cues), also 0 for 50%, and for LIFtest's own 50% cue.** The cause is mechanical and new: NES updates neurons in index order and STDP only looks at the pre cell's last spike at a post spike, so a simultaneous volley potentiates only lower-index -> higher-index pairs. Measured: forward pattern pairs 0.2 -> 1.000 (97/97 pairs), backward pairs stay at 0.200 (101 pairs). Half of every pattern's recurrent connections never learn. This is a **method failure of the protocol on NES**, not a model limit (LIFtest's own 16-cell network has the same asymmetry; it is hidden there because its cue cells happen to be the lowest-index cells).
2. **With a doublet (each training volley repeated 3 ms later) both directions saturate (all pattern pairs 1.000) and the denser pattern of each model is stored: 75% cues complete 4/4 in both models and both neuron arms, events end within 7-27 ms (no reverberation, 1.3-4.6 spikes per member in 450 ms), blank windows and unrelated cues stay silent, 25% cues never complete.** The second, weaker pattern completes only 0-1/4. 50% cues complete 0/4 (uniform) or 1-2/4 (distribution arm). No condition meets the preregistered PASS (both patterns 3/4) - the second pattern is the binding failure.
3. **Random 8-cell patterns (LIFtest's "any pattern") cannot be stored: 0/16 75%-cue completions in the sims; offline, 0 completions in all 10 grown E4 graphs even with saturated weights in both directions.** An arbitrary 8-cell set has only 3-26 of 56 possible pairs (median 12.5 over 20 random sets) and its weakest member has 0 nS in-pattern input. This is a **model limit** (connectivity), confirmed independently of the method.
4. **Caps.** STDP saturates at the grown pair conductance G (weight 1), which NES does not cap: 1-5 learned pattern pairs per model end above 6.86 nS (max 9.8 nS s66666, 12.7 nS s77777). Pattern members above the 49.5 nS per-cell input cap: 3-4 before training (grown hubs) -> 6-7 after. So **the learned network violates both caps**; nothing in NES enforces them during STDP.
5. **Neuron parameter distribution (arm V, same means, per-cell spread) does not change 75%-cue completion (identical counts in all 6 V-vs-U comparisons), but it adds 50%-cue completions (3/16 vs 0/16 in the doublet arms), doubles event length (median 9.7 -> 21.6 ms s66666, 7.6 -> 12.2 ms s77777) and spikes per member, and brings 1 non-pattern spike into 8 of 16 75%-cue events.** Heterogeneity moves the most excitable cells over threshold: a bit more completion and a bit less selectivity.
6. **morph_tests2 x3_dm01 / x3_dm09 (s66666): not simulated** (their NES model files were not kept; only viz dumps). Offline, the sparser larger tissue is worse: densest 8-cell sets complete 0/56 (dm 0.1) and 1-2/56 (dm 0.9) 75% cues with saturated weights both ways. Lowering connection probability toward the literature band makes 8-cell STDP patterns impossible at the grown pair ceilings (mean connected G 1.2 nS at dm 0.1).

## Results (test sim, STDP off, learned weights transferred; k/n)
| model | arm | patterns | protocol | 75% complete (p0, p1) | 50% complete | LIFtest 50% cue | 25% recruit / complete | 1-cell recruit | events with a non-pattern spike (75%) | median last spike, completing (max) ms | spikes/member 450 ms (completing) | blank / unrelated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s66666 | U | PA | S (LIFtest) | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s66666 | V | PA | S | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s66666 | U | PR | S | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s66666 | V | PR | S | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s66666 | U | PA | D (doublet) | **5/8 (4, 1)** | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | 9.7 (12.9) | 1.6 | silent |
| s66666 | V | PA | D | **5/8 (4, 1)** | 2/8 | 0/2 | 0/8 / 0 | 0/4 | 4 | 21.6 (26.4) | 4.6 | silent |
| s77777 | U | PA | S | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s77777 | V | PA | S | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s77777 | U | PR | S | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s77777 | V | PR | S | 0/8 | 0/8 | 0/2 | 0/8 / 0 | 0/4 | 0 | - | - | silent |
| s77777 | U | PA | D | **4/8 (4, 0)** | 0/8 | 0/2 | 3/8 / 0 | 0/4 | 0 | 7.6 (9.0) | 1.4 | silent |
| s77777 | V | PA | D | **4/8 (4, 0)** | 1/8 | 0/2 | 2/8 / 0 | 0/4 | 4 | 12.2 (13.7) | 2.5 | silent |
"recruit" = >= 1 non-cue member fires within 30 ms; 25% recruitment in s77777 is 1 of 6 non-cue cells, never completion. "non-pattern spike" = always exactly 1 cell. Full cues: no reverberation anywhere (1.0-3.1 spikes per member in 450 ms). Full tables incl. weights: `results_tables.md`.

**Weights and caps (training sim)**
| | S (LIFtest) | D (doublet) |
|---|---|---|
| forward pattern pairs (lower -> higher index) | 0.2 -> 1.000 (all 97) | 1.000 (all 97) |
| backward pattern pairs | 0.200-0.215 (101) | 1.000 (101) |
| Pyr->Int pairs potentiated | 0 (interneurons never fired) | 16 / 32 |
| weight decreases | 0 | 0, except 1 Pyr->Int pair by 0.0056 (s77777 V) |
| learned pairs > 6.86 nS (max) | 1 / 1 (9.8, 7.8 nS) | 1 / 5 (9.8, 12.7 nS) |
| pattern members > 49.5 nS input, before -> after | 3 -> 6, 4 -> 6 | 3 -> 7, 4 -> 7 (max 109, 162 nS) |
Training-phase readout (LIFtest's own 50% cue batches, STDP on): no completion in any job; >= 1 non-cue member fired in 10 of the last 80 cue events in s77777 U-PA-S only.

## Preregistered predictions
| | prediction (confidence) | observed | score |
|---|---|---|---|
| P1 | no decrease > 0.001 anywhere (85%) | one pair -0.0056 (s77777 V-PA-D, Pyr 87 -> Int 107, 0.200 -> 0.194; cause not identified, like the rare decreases in stdp_k) | MISS (strict) |
| P2 | S: fwd >= 0.95, bwd < 0.5; D: both >= 0.95 (80%) | 1.000 / 0.200-0.215; 1.000 / 1.000 | HIT |
| P3 | random patterns 0/8 everywhere, no PASS (85%) | 0/8 in all 4 | HIT |
| P4 | U-PA-S 75% <= 2/8 per model (65%) | 0/8, 0/8 | HIT |
| P5 | D completes more 75% cues than S (60%) | 18 vs 0 | HIT |
| P6 | 25% cues recruit nothing everywhere (80%) | s77777 D: 3/8 (U), 2/8 (V) recruit 1 cell | MISS |
| P7 | blank and unrelated silent (90%) | silent in all 12 | HIT |
| P8 | median event length <= 50 ms where 75% completes (60%) | 7.6-21.6 ms (max 26.4) | HIT |
| P9 | >= 1 learned pair > 6.86 nS in a model (70%); >= 1 member > 49.5 nS per model (85%) | 1-5 per model; 6-7 per model | HIT / HIT |
| P10 | V vs U 75% completion differs <= 1/8 (60%) | identical in all 6 comparisons | HIT |
| P11 | PA-S training cues recruit in >= 50% of last 10 repeats (50%) | max 10/80 | MISS |
| P12 | no condition PASSes (70%) | none | HIT |
12 predictions (P9 two clauses): 11 HIT, 3 MISS (P1, P6, P11).

## Model limit vs method failure (honest split)
- **Method (fixable without touching the model):** LIFtest's simultaneous volley learns only forward-index pairs on NES. A 3-ms doublet fixes it (or presenting cells in two opposite orders). This is a property of NES's sequential update + last-spike STDP, worth telling the NES side; not a NES change I made.
- **Model limit (connectivity):** random 8-cell patterns: impossible in all 10 grown graphs, even with every pattern pair at its ceiling. Even allocated dense patterns: each graph has one 8-cell set strong enough (min member ceiling input 13.7-14.7 nS) and the second-best is 8.8-10.8 nS, under the ~14-16.5 nS firing requirement, so 2 patterns are not both storable. Same "about one assembly per graph" verdict as fresh_learn and partial_cue B, now via real STDP and at 8 cells. Sparser growth (morph_tests2 x3) makes it worse.
- **Model limit (caps):** STDP learns up to G; G is above 6.86 nS for some pairs and the hub cells are above 49.5 nS before any learning. Respecting the caps would need either a cap in the learning rule (NES change) or growth that produces fewer, weaker contacts on hubs - which in turn lowers completion.
- **Neuron parameters:** a realistic spread neither rescues nor breaks recall; it trades a little selectivity for a little more completion.

## Limits
Two models, 2 patterns each, 4 cues per size per pattern (deterministic simulator: rates over cue subsets, not trials); one allocation method; doublet interval 3 ms only; test uses transferred weights in a fresh sim (two-sim design, STDP off during test) - the training sim itself is LIFtest-exact including STDP-on cue batches; neuron spreads are mostly ASSUMED (see NEURON_PARAM_DISTRIBUTION.md), means kept at build values; event length includes cue cells' own later spikes; NMDA/GABA at grown defaults (r 0.56 build ratio).

## Possible next steps (not started)
1. Doublet training on the other 8 grown graphs: offline (BOTH, T 16.5) every graph has a first storable 8-cell set (3-15 of 28 75% cues) but the second set completes in only 3 of 10 graphs (1-3 of 28), so expect one pattern per graph again.
2. Patterns of 8 cells inside a 12-16-cell dense region (overlapping cue pools) to test whether two patterns can share strong cells.
3. A cap on STDP (weight max = 6.86/G per pair) would need a NES change; ask Randal/NES team before.
