# STEP1_ASSUMPTIONS_c03 v1 (Atlas #03 Barlow-Levick, point-neuron surrogate)

Draft by the c03 worker; no reviewer has seen it, so every entry is provisional or open. Values were fixed in PREREG.md / PREREG_design.md / design.json / DEVIATIONS.md before the first sim; this file collects them.

| id | title | value or rule | role | status | source |
|---|---|---|---|---|---|
| BL-GEN-01 | model class | LIFC point neurons (NES master dee7ee406, ExpEulerCm, ResetMethod Onset, refractory 2 ms, AHP/ADP off); stamped per-pair onset delays; NO cable | declaration | provisional-assumed-by-us | Atlas id 3 build.mode 'stamp only - same as #2'; Atlas scoring.falsifier; John 2026-12-12 decision |
| BL-GEN-02 | build mode | stamp; builds V, V12, Vh, E0, ARR (U1+U2), Vc, V12c, ARRc side by side in one network per seed; shared arms A, B, C and interneurons IN_B, IN_C | declaration | provisional-assumed-by-us | PREREG.md builds; DEVIATIONS D1 |
| BL-GEN-03 | output and interneuron cell | Vrest -70, Vth -50, Vreset -55 mV, R 25 MOhm, C 100 pF (tau_m 2.5 ms) | declaration | provisional-assumed-by-us | inherited from c02 (D1 there); design.json |
| BL-GEN-04 | AMPA receptor | rise 0.5 ms, decay 3 ms, E 0 mV; G_E (A -> output) 28 nS; G_IN (arm -> IN) 30 nS; onset delays dE = dIN = 1 ms | declaration | provisional-assumed-by-us | design.json; offline/scan1.py, scan3.py |
| BL-GEN-05 | GABA_A receptor | rise 0.5 ms, decay 10 ms, E_GABA -75 mV; G_I 40 nS (V, V12, Vc, V12c, U1, U2); G_MOD 15 nS (Vh) | declaration | provisional-assumed-by-us | design.json; offline/scan2.py (G_I x E_GABA grid); PREREG 'E_GABA in [-80,-70]' |
| BL-GEN-06 | stamped inhibitory delays | IN -> output GABA onset: dI8 6 ms (V, Vh, ARR), dI12 10 ms (V12), dIc 3 ms (Vc, ARRc), dI12c 7 ms (V12c); D_eff = IN latency 2.96 + dI - 1 | declaration | provisional-assumed-by-us | design.json; DEVIATIONS D1 (dIc rule) |
| BL-GEN-07 | Dale's law | B and C are excitatory; inhibition reaches the output only through interneurons IN_B, IN_C | declaration | provisional-assumed-by-us | PREREG.md |
| BL-GEN-08 | NES receptor merge | merge per (source, target, neurotransmitter); median OnsetDelay per group; g = min(g_peak sum, w g_peak sum g_norm); per-receptor reversal potential | declaration | provisional-assumed-by-us | NES LIFCNeuron.cpp:396-403, Neuron.cpp:58 (read 2026-12-12) |
| BL-GEN-09 | fatigue | FatigueThreshold 0 (off) | declaration | provisional-assumed-by-us | c02; LEARNINGS Dec 8 |
| BL-F-01 | C1 directional veto (V) | (a) R_pref >= 0.5 and mean pref >= 0.8 rA; (b) r <= 0.10 R_pref on [-10,-7]; (c) rate <= 0.10 on [-10,-7]; (d) DSI(+-8) >= 0.8; (e) rB, blank <= 0.05; (f) b-d per seed | gate | provisional-assumed-by-us | Atlas id 3 build.pathwayTarget 'veto not just modulate'; PREREG C1 |
| BL-F-02 | C2 speed regimes | veto set, fast/slow edges, high- and low-speed failure | report | provisional-assumed-by-us | Atlas proposal 'low/high-speed failure regimes'; PREREG C2 |
| BL-F-03 | C3 held-out delay (V12) | r <= 0.10 R_pref and rate <= 0.10 on [-14,-11]; r(-8) >= 0.5 R_pref | gate | provisional-assumed-by-us | PREREG C3 |
| BL-F-04 | C4 interrupted null motion (ARR) | (a) arr_null <= 0.10 arr_pref; (b) arr_null_int >= 0.8 ARR(A) | gate | provisional-assumed-by-us | Atlas proposal 'null-motion interruptions'; Barlow & Levick 1965 sequential stimulation; PREREG C4 |
| BL-F-05 | C5 controls must fail | E0 fails C1b; Vh fails C1c; scorer discriminates | gate | provisional-assumed-by-us | PREREG C5 |
| BL-F-06 | D1 veto-centred builds | C1, C3, C4 scored on Vc, V12c, ARRc | gate | provisional-assumed-by-us | DEVIATIONS D1 (before any sim) |
| BL-F-07 | C6 Vm point-neuron signature | IPSP latency shifts by the stamped delay; rise and amplitude unchanged (0.1 ms, 5 %) | report | provisional-assumed-by-us | Atlas scoring.expected 'dendritic low pass'; PREREG C6 |
| BL-F-08 | Criterion 2 (cable, strict) | 7 items: latency vs distance, attenuation vs distance, branch low-pass, length/diameter interventions, joint Rm/Ri/Cm fit with no free delay, shunt location, multi-site dendritic Vm | report | OPEN | Atlas id 3 identifying_data, falsifier, optimizer_plan; PREREG Criterion 2 |
| BL-P-01 | trial protocol | dt -20..+20 x 30; 30 A, B, C-only; 60 blank; 4 array conditions x 30; 120 ms trials; jitter sd 1 ms; window [15,105] ms; 3 seeds; dt 0.1 ms | declaration | provisional-assumed-by-us | PREREG.md; protocol.py (607cabc9c523) |
| BL-P-02 | background noise | 4 x 100 Hz Poisson x 2 nS AMPA, 3 ms dead time, per output cell; none on interneurons; off in the Vm sim | declaration | OPEN | PREREG.md; c02 |

Changelog: v1 2026-12-12: first version, written after the runs from the pre-sim files; no value changed.
