# PREREGISTRATION nc_study (written 2026-11-25 BEFORE any sweep; reduced model only, no NES, no sims)

Disclosure: before writing this I ran ONE smoke test (`t0.py`: BASE design, s66666, 24 events, cue seed 1, one setting per mechanism) to check that the code runs and that default settings reproduce `rn.sim` bit-for-bit (they do). It was not used to choose anything below.

## Question
Which non-cooperative slow variable lets the grown A17 assemblies of s66666 and s77777 (alloc_b.json) complete from 75% AND 50% cues with the event ending within 100 ms, stay silent for 25% and single-cell cues, on held-out cues? Background: PHASE1 C3/C11 (no 50% window from weights alone, rho 20.4-21.3 needed vs ignition 16.5-17.4) and lean_proof Theorem A (one threshold: completion implies ignition; hysteresis or a slow non-cooperative variable is required).

## Model
`rn_nc.py` = COPY of loopedwsp_scout/stability/rn.py (original untouched), 17 members only, no interneuron cells, no fast GABA (as C11). Additions, all off by default:
1. `std=(U, tau_rec, on_NMDA)`: Tsodyks-Markram depression per presynaptic pyramid, release factor x (efficacy normalised so the first spike at rest delivers the programmed weight; x -> x(1-U) per spike, recovery tau_rec). AMPA only unless on_NMDA.
2. `sahp=(rise, decay, g, gmax)` + `reset` (existing parameters, wider range).
3. `gabab=(k, delay, rise, decay, gmax)`: pooled slow K+ (E=-90 mV) conductance on every member, k nS per member spike, delayed by `delay`, capped at gmax nS. Stands in for interneuron-mediated GABA-B; NES has no GABA-B (see end).
4. `tha=(a_mV, tau_ms)`: additive spike-threshold adaptation (added to the existing h / floor adaptive threshold).
Designs: stored BASE (rho 16.5 + W13-style boosts), CASC (rho ~16.5, cascade-minimal), E20 scaled by f in {0.8, 0.9, 1.0} (E20 = rho ~20 matrix inside the box; weights from lo=0.1G to hi=min(G, 6.86)). NMDA ratio r in {0.56, 1.0} (NMDA = min(r*AMPA, 0.5612 G)).

## Metrics (per event; 300 ms, dt 0.1)
complete = every uncued member spikes within 31 ms; end = last member spike <= 100 ms; silent = NO uncued member spikes in 300 ms. "Unrelated cues" cannot be tested in a 17-member model (a non-member cue has no pathway); only single-cell (p1) and 25% (p25) are tested, and unrelated-cue silence is NOT claimed.
**PASS (per assembly)** = p75 completes-with-end >= 5/6, p50 completes-with-end >= 3/6, p25 and p1 silent (0 events with an uncued member spiking), measured on HELD-OUT cues (6 per class, cue seed 901, never used in screening). **PASS overall** = both s66666 and s77777 pass. A config is also required to be inside biological limits: per-pair <= 6.86 nS, AMPA weight in [0.1, 1.0] G, NMDA r <= 1, input cap 49.5 nS (column sums checked), and (for "inside literature range") parameters within the verified ranges in lit_nc.md.

## Procedure
Stage 1 screening on training cues (8 per class, seed 101; scaled threshold p75 >= 7/8, p50 >= 4/8, silence). Sweeps (full grids unless stated; each x designs {BASE, CASC, E20 f0.8/0.9/1.0} x r {0.56, 1.0}):
- M1 STD: U {0.2,0.3,0.4,0.5,0.6} x tau_rec {100,200,400,800} x NMDA-too {no,yes}
- M2 sAHP/reset: (g,gmax) {(2,4),(3,6),(4,8)} x decay {300,600,1000,1500} x reset {TOVM, AFTER}   [(4,8) is outside the literature range already in C11: flagged]
- M3 GABA-B: k {0.05,0.1,0.2,0.4} x delay {20,40,60} x decay {100,200,300}, rise 30 ms, gmax 6 nS (rise and gmax UNVERIFIED choices)
- M4 threshold adaptation: a {1,2,4,6} mV x tau {50,100,200,400} ms
- M5 combinations: 1500 random draws from the product of the grids above (each mechanism on with prob 0.5, >=2 on).
Stage 2: the top configs per mechanism family on training (up to 30 each, ranked by number of passed criteria, then margin) are re-run on the held-out set (6/class, seed 901) = the PASS test, and on a larger held-out set (30/class, seed 902) for finalists. No parameter chosen on held-out data; the finalists list is fixed after Stage 1.
Cores: at most 16 processes. Seeds: cue sets fixed above; model is deterministic.

## Predictions (probability that the statement is true; made before the sweeps)
- P1 No mechanism-free baseline (BASE/CASC/E20, any f, r) passes: 92%.
- P2 STD alone has a PASS overall region: 30%. (Depletion can end a cascade, but 25% silence needs rho below ignition for 4-cell cues while 50% needs rho ~20; STD only acts after the first spikes.)
- P3 stronger sAHP alone (inside literature range): 8%.
- P4 delayed GABA-B alone has a PASS region: 35%. (It arrives after completion, which is at <= 31 ms, so it is the best timed to end events without blocking completion.)
- P5 threshold adaptation alone: 12%.
- P6 some combination has a PASS region: 60%; if so it contains GABA-B and/or STD: 90%.
- P7 PASS regions, if any, are inside the verified literature ranges: 50% (rise, gmax, GABA-B k are not verified anywhere).
- P8 at least one Stage-1-passing config fails on held-out cues (overfitting to the 8 training cues per class): 75%.
- P9 ranking by number of passing held-out configs: combos > GABA-B > STD > threshold adaptation > sAHP (rank-order correct on all five: 20%).
- P10 any passing config on s66666 also passes on s77777 without change: 40%.

## Not claimed
Reduced-model results are not NES results. NES lacks short-term depression and GABA-B; a pass here says what an NES-copy would have to implement, not that NES will behave the same. Only the 17 members are simulated; background drive and non-member pyramids are not.
