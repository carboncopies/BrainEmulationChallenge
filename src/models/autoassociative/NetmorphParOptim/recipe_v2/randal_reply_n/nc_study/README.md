# nc_study: non-cooperative slow variables in the REDUCED model (2026-11-25)
Reduced model only (rn_nc.py = copy of loopedwsp_scout/stability/rn.py, 17 members, no non-members, no fast GABA). No NES, no sims, no NES code change. Preregistration: PREREGISTRATION_nc.md (written before the sweeps). Literature: lit_nc.md (mostly abstract-level; U, GABA-B nS, sAHP amplitude, mV/spike are NOT verified).
Files: nclib.py, sweep.py (Stage 1; res_M0..M5.json), stage2.py + analyze.py (held-out; stage2.json, stage2_summary.json, finalists.json), robust.py (robust.json, 60 new cues/class, seed 903).

## Results
Stage 1 (training, 8 cues/class): baseline 0 passes; STD alone 39 configs pass both assemblies; sAHP alone 0 (best 4/8 and 3/8 on 50%); delayed GABA-B alone 0 (no 50% completion at all); threshold adaptation alone 0 (best 4/8, 3/8); 924 of 1500 random combos pass (screen-pass counts per design/r).
Stage 2 (369 finalists fixed from Stage 1 only; held-out 6/class seed 901 = the preregistered PASS test): STD alone 39/39 pass, STD+GABA-B 38/38, STD+sAHP 34/46, sAHP+GABA-B 10/17, sAHP+tha 12/21, nothing from sAHP/GABA-B/tha alone. 63 of 269 training passes failed held-out (P8 true).
Every passing config is E20 at f = 1.0 or 0.9 (rho 20.5/20.6, weights up to 1.0 G = box edge, max pair 5.9 nS, member-input column sum <= 32 nS): the slow variable does not remove the need for rho ~20 (C3), it only ends the event.
Strict check, 30 held-out cues/class (zero tolerance for non-silent 25%/single cues): 0 STD-alone configs pass; 2+2 combos (sAHP+GABA-B, STD+sAHP+GABA-B) pass. Robust run (60/class, STD alone, E20, r 1.0, f 1.0): 75% 100% complete-and-end; 50% 40/60 (s66666) and 50/60 (s77777) = 67-83%; 25% cues recruit an uncued member in 2/60 and 5/60 (3-8%); single cells 0/60. At f = 0.95 50% completion falls to 30-48%, at f = 0.9 to 2-15%; at r 0.56 it is 37-63% at f = 1.
So STD passes the preregistered small-sample test, but the verdict "pass" is fragile: it needs the box-edge design, and it fails zero-tolerance silence on larger sets because 25% cues sometimes recruit one uncued member (without completing).

## Ranking (by held-out pass, then robustness; reduced model)
1. STD (+ optional sAHP and/or GABA-B): only mechanism with a region at all on its own. Window in STD params is broad: U 0.2-0.6, tau_rec 100-800 ms, AMPA-only or AMPA+NMDA, r 0.56-1.0, but ONLY for E20 f>=0.95. U 0.2 with r 1.0 fails (75% events do not end).
2. Combos with sAHP + GABA-B (very few strict passes; need sAHP (4,8) nS or (3,6) with reset AFTER: at the edge or outside the literature range that C11 already flagged).
3. sAHP alone, threshold adaptation alone, GABA-B alone: no pass (sAHP and tha get 50% completion 3-4/8 at E20 but not both assemblies; GABA-B arrives after completion and cannot create completion).
Predictions: P1 true; P2 (STD alone passes, 30%) TRUE on the small test, false on the strict one; P3 true (no sAHP alone); P4 (GABA-B alone, 35%) false; P5 (tha alone) false; P6 true (combos pass, contain STD and/or GABA-B); P7 (inside literature) UNRESOLVED/partly: timescales fine, U unverified; P8 true; P9 rank order wrong (STD best, combos not above); P10 largely true (passes are found on both by construction).

## Within biological limits and literature?
Biological limits: per-pair <= 6.86 nS OK (max 5.9), AMPA/G in [0.1, 1.0] OK but AT the edge, NMDA r <= 1 OK, input cap OK (member sum <= 32 nS before background). GABA x1-x2 not used (no fast inhibition in this model; GABA-B k, gmax 6 nS, rise 30 ms are my choices, UNVERIFIED). Literature (lit_nc.md): tau_rec 0.2-5 s supported by timescales (Debanne 1996, abstract), so STD tau_rec 200-800 inside, 100 ms outside; U not verified (0.2-0.6 is recall, UNV). GABA-B peak ~140 ms, decay 0.1-0.7 s (Davies 1990, Otis 1993, abstract): delay 20-60 ms is only the onset, fine. sAHP: only "a few seconds, Ca-dependent"; amplitudes 3-6 nS UNVERIFIED and (4,8) outside.

## What an NES-copy build would need (nothing built)
- Short-term depression: NES has none. Needs a per-presynaptic-neuron resource variable x scaling the synaptic event (U, tau_rec) in the spike-to-synapse delivery, on AMPA (and optionally NMDA) of pyramid outputs; defaults off = identical. This is C++ change in a COPY of NES; the E20 f=1.0 matrix is programmable through the API with pair weights (per-pair <= 6.86 nS), but in NES the total input also includes non-members and the real interneuron GABA, which the reduced model lacks, so the window may shift.
- GABA-B: needs a slow K+ conductance (new synapse type or a neuron-level slow inhibitory current driven by pooled interneuron firing), delay 20-60 ms. Not available.
- sAHP / threshold adaptation: neuron parameters, already exist (sAHP g/gmax, adaptive threshold), no code change.
- First NES test (needs John's approval): E20 f=1.0 with STD alone, 6 cues/class, 2 assemblies; expected completion 50% only ~65-80% and 3-8% 25%-cue recruitment (reduced-model numbers).

## Limits
Reduced model only (94% categorical agreement with the simulator in earlier work, not tested with STD). No interneurons: 25% silence and ending may differ with real inhibition (which also could add termination). Unrelated-cue silence not tested. 17 members of two assemblies only. Cue sets finite; held-out sets are random draws of subsets (not exhaustive). lean_proof/DESIGN_CONDITIONS.md did not exist when I worked, so it was not used.
