# STEP1_ASSUMPTIONS_c02 v1 (Atlas #02 Reichardt)

Draft by the c02 worker; no reviewer has seen it, so every entry is provisional or open. Values were fixed in PREREG.md / PREREG_design.md / DEVIATIONS.md before the first sim; this file collects them.

| id | title | value or rule | role | status | source |
|---|---|---|---|---|---|
| RD-GEN-01 | model class | LIFC point neurons (NES master dee7ee406, ExpEulerCm, ResetMethod Onset, refractory 2 ms, AHP/ADP off); per-pair onset delay; threshold coincidence node | declaration | provisional-assumed-by-us | Atlas id 2 scoring model class 'Point with per-edge delay and multiplicative node'; NES source |
| RD-GEN-02 | build mode | stamp: OnsetDelay_ms per (arm, detector) pair via SetLIFCAbstractedFunctional; builds R, L, S, N, N2, R12 side by side in one network per seed | declaration | provisional-assumed-by-us | Atlas id 2 build.modeKind stamp; PROTOCOL step 4 |
| RD-GEN-03 | detector cell | Vrest -70, Vth -50, Vreset -55 mV, R 25 MOhm, C 100 pF (tau_m 2.5 ms) | declaration | provisional-assumed-by-us | PREREG_design.md; DEVIATIONS D1 (PREREG listed R 100 MOhm) |
| RD-GEN-04 | receptor | AMPA E 0 mV, rise 0.5 ms, decay 3 ms; arm G 13.75 nS per pair (R, L, S, R12); G_N 28 nS (N, N2); noise 4 x 100 Hz Poisson x 2 nS, 3 ms dead time, per detector cell | declaration | provisional-assumed-by-us | PREREG_design.md (stand-in scans) |
| RD-GEN-05 | fatigue | FatigueThreshold 0 (off) | declaration | provisional-assumed-by-us | PREREG.md; LEARNINGS Dec 8 (300-spike cap) |
| RD-GEN-06 | NES receptor merge | receptors merged per (source, target) pair; median OnsetDelay per pair; summed g capped at g_peak per pair | declaration | provisional-assumed-by-us | NES Neuron.cpp:84-104, 150-157 (read 2026-12-12) |
| RD-S-01 | delay asymmetry stamped | R: A 9 ms, B 1 ms (d = 8); R12: A 13 ms (d = 12, held out); L mirror; S both 1 ms | gate | provisional-assumed-by-us | Atlas id 2 build.pathwayTarget 'delay difference must land in coincidence window' |
| RD-F-01 | C1 signed-delay tuning | R peak in [6,10]; null side (dt<=0) < 10 % of peak; null <= max single arm + 2 SE; peak >= 0.5; (a),(b) on each seed | gate | provisional-assumed-by-us | Atlas id 2 success criteria; PREREG C1 |
| RD-F-02 | C2 non-additivity (declared margin) | X(peak) >= 0.5 and r(peak) >= 2 P(peak); X(dt) <= 0.10 for dt <= -2; P = rA + rB - r0 | gate | provisional-assumed-by-us | Atlas proposal (excess over linear summation); PREREG C2 |
| RD-F-03 | C3(b) held-out delay | R12 peak in [10,14], null < 10 %, C2a | gate | provisional-assumed-by-us | Atlas proposal; PREREG C3 |
| RD-F-04 | C3(c-e) spatial separation, reverse-phi, filter ablation | NOT TESTED | report | OPEN | PREREG C3 |
| RD-F-05 | C4(a) symmetric falsifier S | S responds on both sides (R_S(+-2) >= 0.5 peak) and fails C1b | gate | provisional-assumed-by-us | Atlas falsifier 'symmetric coincidence'; PREREG C4a |
| RD-F-06 | C4(b) linear-sum falsifier N (as preregistered) | one LIFC cell, each arm suprathreshold; |X_N| <= 0.25 for |dt| >= 4 and N fails C2a | gate | provisional-assumed-by-us | Atlas falsifier 'simple sum'; PREREG C4b |
| RD-F-07 | D2 linear-sum falsifier N2 (deviation) | two independent cells, one per arm, summed; |X| <= 0.25 all dt; fails C2a | gate | provisional-assumed-by-us | DEVIATIONS D2 (before any sim) |
| RD-F-08 | C5 mirror + opponent (optional) | L peak in [-10,-6], dt >= 0 < 10 %; DSI(+8) >= 0.8, DSI(-8) <= -0.8 | report | provisional-assumed-by-us | Atlas item 5; PREREG C5 |
| RD-P-01 | trial protocol | dt -20..+20 ms x 30 reps, 30 A-only, 30 B-only, 60 blank per seed; 120 ms spacing; jitter sd 1 ms; window [15,105] ms; 3 seeds; dt 0.1 ms | declaration | provisional-assumed-by-us | PREREG.md; DEVIATIONS D3 |
| RD-P-02 | baseline activity | PREREG asked for a small nonzero blank rate; design gives 0 / 180 blank trials | report | OPEN | PREREG.md protocol; PREREG_design Q4 |

Changelog: v1 2026-12-12: first version, written after the runs from the pre-sim files; no value changed.
