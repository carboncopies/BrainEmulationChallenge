# PREREGISTRATION (task C): delayed feedback inhibition, not short-term depression, as the stopping mechanism

Written 2026-11-26, **before any NES simulation of this task**. Not edited after the first NES sim; changes go in DEVIATIONS.md.

## What was already done (offline only, disclosed)
- Reduced-model screens (`ic_model.py`, `screen0/1/2.py`, no NES): `std_nes/c_cap/rnt_c.sim3` (= B_timing `rnt` + the real 20 interneurons, ids 96–115, file conductances, NES per-pair caps), stress 1.15 (the NES-like calibration from c_cap), STD OFF. They used the cue key `M2025b-` and random cues. So the **NES runs below use a new, never-used cue key `M2026i-`** (held out from design choice).
- Reading of earlier work: STD gave 50 % completion on s77777 but has no CA3 evidence (std_nes, c_cap); GABA at the grown strength (0.2·G, 0.6–0.8 nS) arrives too late/weak (gaba_check_l, nmda_gaba_exp); the toy proof says one threshold plus weights cannot give 50 % and fast stopping, a slow/delayed variable is needed (lean_proof).

## Mechanism
Excitation: the c_cap flat member block **F(T4 = 11 nS, c = 2.6 nS)** (cap-compliant, ρ ≈ 22, completes from 50 % and, with no stopping variable, reverberates ~400 ms; s77777 memory = 16 cells, hub cell 3 dropped, as c_cap). **No STD** (`Simulation/SetSTD` is never sent).
Stopping variable = **delay + gain of the feedback loop through the grown interneurons**: members recruit interneurons (Pyr→Int AMPA, summating over a few ms, so the first interneuron spike comes after the memory has started), and the interneurons shunt the members (Int→Pyr GABA). The interneuron's integration time and the GABA kinetics (grown 0.5/10 ms, not changed) are the slow variable; Randal's point (impact may come after the memory fires; what matters is that inhibition stops it) is the design target: members complete first, inhibition ends the event.

## Parameters varied (only per-pair strengths through `BatchSetPrePostStrength`, the NES !268 per-receptor build; the std build = !268 + line-379 fix with STD off, bit-identical when off)
| knob | range | how |
|---|---|---|
| a: Pyr→Int AMPA | weight × G_pair, a ∈ [0.2, 1.0]; pair ≤ min(G, 6.86) nS | member → selected interneurons only; non-member → interneuron left as built (0.2·G) |
| b: Int→Pyr GABA | b ∈ [0.35, 1.0] × G_pair (weight ≤ 1 is the API maximum; larger is clipped); pair ≤ 6.86 nS | selected interneurons → every pyramid |
| interneuron subset | by rank of member drive Σ_member G(Pyr→Int); 3–10 of 20 | |
| GABA time constants, rise/decay, GABA-B | **not exposed by the NES API, not varied** (would need model-file edits) | |
| GABA on/off | ablation | all GABA pairs weight 0 (incl. Int→Int) |
Not changed: Pyr→Pyr design, NMDA (r 1.0), neuron parameters, Int→Int (as built, 0.2·G), non-selected interneurons (as built).

## Caps (all checked at runtime, asserted before any spike is recorded)
- Every pair ≤ 6.86 nS (Pyr→Pyr, Pyr→Int, Int→Pyr programmed values).
- **Per-cell input cap 49.5 nS** (the "3T" rule, not the D1 rule) applied to: every member's total Pyr→Pyr input (programmed + as-built background); every selected interneuron's total AMPA input (member part scaled down if needed; non-member part as built); every pyramid's total GABA input (my own symmetric choice; there is no stated GABA cap).
- Dale: AMPA ≥ 0, GABA ≥ 0; contacts only (no new synapses).

## Runs (NES, own instances k0 = 9400–9404 / k1 = 9410–9414, std build, ≤ 4 cores each pinned = 8 cores, one sim at a time per instance)
Events per sim (as c_cap + blanks): 1 full, 6 × 75 %, 6 × 50 %, 6 × 25 %, 4 single-cell, 4 unrelated (8 non-member cue cells), **2 blank (no cue)**; 9 s spacing; shuffled; cue key `M2026i-`.
Round 1 (4 sims): I77 and I77x on s77777; I66 and I66x on s66666 (`x` = GABA off).
- I77: a 0.3, b 0.75, interneurons rank 3–10 (8 cells: idx 2,4,5,7,12,15,16,19). I66: a 0.8, b 0.75, rank 0–9 (10 cells).
- Choice from the reduced-model screen: s77777 passes over a 0.2–0.5 × b 0.5–1.0; s66666 only at a ≈ 0.8, and there 50 % completion is ~30 % (the strong early inhibition that stops it also vetoes the cascade).
Round 2 (≤ 6 sims, only if a gap shows): one recalibration of the failing network from round 1 (reduced-model stress re-fitted on the round-1 NES run, new a/b/subset), its GABA-off ablation, and a robustness repeat (all inhibition weights ×0.8) on the best s77777 design.
Hard budget: **≤ 12 NES sims**, each deleted in `finally`.

## Scoring (per run; script `analyze_ic.py`)
- Pyramidal spikes only for "activity"; members = the memory; cue cells excluded from "recruit".
- **complete75** = ≥ 75 % of the memory's members (cue + recruited) spike within 30 ms of onset. (Also reported: strict "all members".)
- **end** = no pyramidal spike 100–450 ms after onset AND last pyramidal spike ≤ 50 ms after onset.
- **recruit** = any uncued member spikes in 0–450 ms (25 %, single); for unrelated cues: any pyramid other than the 8 cue cells; blank: any pyramidal spike.
- **inhibition arrives and stops it** (GABA-on, completing events): an interneuron spike occurs after the first member spike and before the last member spike, and last − first interneuron spike ≤ 30 ms.
- **Ablation** (GABA off, same design, same cues): "fails to stop" = ≥ 80 % of completing events still have pyramidal spikes at 100–450 ms.

## Pass criteria (per network)
1. 75 % cues: ≥ 5/6 complete75 AND end. 2. **50 % cues: ≥ 3/6 complete75 AND end** (the task's headline). 3. 25 %: 0/6 recruit; single 0/4; unrelated 0/4; blank 0/2. 4. Median end time of completing events ≤ 50 ms. 5. Ablation fails to stop (as defined) while its completion is similar (±2 of 12 events). 6. All caps hold, `SetSTD` count = 0. 7. Inhibition causal chain holds in ≥ 80 % of completing events.
Stricter reading (reported, not required): 0 events with non-member pyramidal spikes.

## Predictions (probability true)
- P1: ablation fails to stop on both networks (≥ 80 % events reverberate): 90 %.
- P2: I77 meets criteria 1–7 on the held-out cues: 55 %. (Reduced model gave 26/26, 24/26 end ≤ 25 ms; NES transfer for s77777 was good in c_cap; the risk is NES being ~15 % hotter than rnt and the 25 % cues recruiting.)
- P3: I66 meets 1–7: 15 % (50 % completion is the weak point; rnt itself says 8/26; rnt was optimistic on s66666 in c_cap). Most likely outcome: 75 % cues end, 50 % cues partly complete or partly fail to end.
- P4: ≥ 1 of the two networks passes after round 2: 65 %; both: 25 %.
- P5: first interneuron spike after the first member spike in every I77 event (delay present): 95 %; latency 4–9 ms (rnt: 5–7 ms).
- P6: ×0.8 inhibition on s77777 still ends events (robustness): 50 %.

## Stop rules
- Stop and report if the first s77777 active run completes < 50 % of its 75 % cues or leaves ≥ 80 % of events reverberating **and** one recalibration round (≤ 2 sims) fails the same way.
- Stop if a model load fails twice in a row on one instance (restart once, then stop that instance).
- Restart an instance when its NES RSS > 10 GB (only when idle). Never touch ports 7999–8001, NES 3156209, API 1972355, or any process I did not start.
- Hard design questions (e.g. a different excitatory design for s66666, GABA kinetics via model-file edits) are written into README "open questions", not guessed.
