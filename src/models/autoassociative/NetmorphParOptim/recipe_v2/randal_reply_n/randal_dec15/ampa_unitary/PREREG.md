# PREREG: unitary CA3→CA3 EPSP in NES vs literature (task ampa-unitary-I, option I, approved by John 2026-12-15)

Frozen before any NES run. The SHA-256 is recorded in `PREREG.sha256` and in the cost-log row.

## Question
The literature pass (`randal_dec15/LIT_RANDAL_DEC15.md` §4a) found AMPA 0.98 nS per synapse at weight 1, about 4× the measured CA3→CA3 value (0.1–0.25 nS per synapse; 0.25–0.5 nS per pair). Does NES give a unitary EPSP that matches the measured one (median **0.66 mV**, IQR 0.33–1.08; Sammons 2024, 32–34 °C)? At which weight or PeakConductance?

## Setup (recipe values, read in NES master ba758ff6a `NetmorphManagerThread.cpp`)
- **Stack:** new stack (NES ba758ff6a, API 8c0cd092c, PythonClient 8b3c6f8). Own instance on ports 8730–8734, cores 56–63 (8 cores), default storage `/var/lib/BrainGenix/NES`, shared Admonishing login.
- **Cells:** two LIFC principal cells with the converter's `principal` defaults:
  - Vrest −70, Vreset −55, Vth −50 mV; R 100 MΩ, C 100 pF (τm 10 ms); refractory 2 ms; ExpEulerCm, reset ToVm;
  - fAHP 3/5 nS, sAHP 1/2 nS, ADP 0.3 nS, adaptive threshold 0.2; fatigue 300 / 1000 ms.
  - Soma sphere plus axon cylinder, as in `a2_stack/smoke/nes_lib.py`. The receptor sits on the postsynaptic soma.
- **Synapse = conversion template:** NetmorphLIFCReceptor per synapse, with HillocDistance 100 µm, Velocity 1 m/s and SynapticDelay 1 ms (delay 1.1 ms).
  - AMPA: 49 × 20 pS = 0.98 nS, rise 0.5 ms, decay 3 ms, E 0 mV.
  - NMDA: 11 × 50 pS = 0.55 nS, rise 2 ms, decay 100 ms, voltage-gated (B_NMDA, Mg 1 mM).
  - STDP off. Conversion weight 0.2.
- **Sim settings as in recipe runs (calib_g):** SetLIFCAbstractedFunctional(True), PreciseSpikeTimes(True), STDP off, Dt 0.1 ms. Receptors merge per (pre, post, transmitter).
- **Drive:** one forced presynaptic spike at t = 20 ms, from rest. Run 300 ms. Postsynaptic Vm recorded every step.
- **Pairs, each with its own pre and post cell, all in one simulation:**
  - n synapses ∈ {1, 2} × weight ∈ {0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0} × {AMPA+NMDA (recipe), AMPA only} = 36 pairs.
  - Plus 2 PeakConductance-equivalence pairs: n = 1, weight 1, ReceptorPeakConductance 4 pS (AMPA 0.196 nS) and NMDA 10 pS (0.11 nS). This should equal weight 0.2.
- **Measures per pair:** EPSP amplitude (peak Vm − Vrest), time to peak from spike + delay, 10–90 % rise, decay to 1/e of peak. Also the postsynaptic spike count (must be 0).
- Also, from the saved model: g_peak per receptor and its weight (readback).

## Predictions (stand-in `standin.py`, same equations, dt 0.1 ms; `prereg_predictions.json`)

| pair | EPSP mV | t_peak ms | rise 10–90 ms | decay 1/e ms |
|---|---|---|---|---|
| n1 w0.2 (recipe build) | 0.358 | 5.8 | 3.2 | 15.1 |
| n1 w1.0 | 1.772 | 5.8 | 3.2 | 15.2 |
| n2 w0.2 | 0.715 | 5.8 | 3.2 | 15.1 |
| n2 w1.0 | 3.497 | 5.8 | 3.2 | 15.3 |
| AMPA only, n1 w0.2 / w1.0 | 0.349 / 1.721 | 5.6–5.7 | 3.1 | 13.5 |

- **P1.** NES amplitudes are within ±5 % of the stand-in for all 4 main pairs. Times are within ±0.3 ms, and decay within ±10 %.
- **P2.** Amplitude scales with n × w: n2/n1 = 1.95–2.02, and w1/w0.2 = 4.8–5.05. No pair spikes.
- **P3.** NMDA adds 2–5 % to the peak at rest.
- **P4.** The PeakConductance-equivalence pairs equal the n1 w0.2 pair within 1 %. So weight and PeakConductance are interchangeable below the cap.
- **P5 (main).** At the recipe's build weight 0.2 the unitary EPSP is inside the measured IQR:
  - about 0.36 mV for 1 synapse;
  - about 0.61 mV for the grown mean of 1.71 synapses per pair (interpolated);
  - about 0.72 mV for 2 synapses.
  - At weight 1 it is 2.7–5.3× the median (1.77–3.50 mV), and above the IQR for n = 2.
- **P6.** Matching weight for 0.66 mV:
  - n = 1: 0.37 (IQR 0.19–0.61);
  - n = 1.71: 0.22 (0.11–0.36);
  - n = 2: 0.19 (0.09–0.31).
  - Equivalently, at weight 1 the AMPA per synapse that matches the grown mean pair is about 0.21 nS: 0.98 × 0.22, i.e. a scale factor of about 0.22.
- **P7.** The NES EPSP is faster than measured. t_peak is about 6 ms against 6–12 ms measured (Debanne 1995: 6.2; Miles & Wong 1986: 7–12). Decay is about 15 ms against a 61 ms duration in Debanne 1995. This is because τm = 10 ms, while measured CA3 τm is 50–61 ms (LIT_GAPS 4a). It is reported, not gated.

## Decision rules (before running)
- If P1 fails: report the NES numbers as the result, and explain the mismatch from the source before anything is concluded.
- **If the n1 w0.2 EPSP is 0.25–0.5 mV and the n2 w0.2 EPSP is 0.5–1.0 mV:** the recipe at weight 0.2 matches the CA3 unitary data. The 4× gap is then a statement about weight 1 only.
  - The consequence is that "weight 1 = maximum after early LTP" puts a pair at 5× its build strength. Measured LTP of CA3 unitary synapses is well below that; to be checked when writing up.
  - The CAP-03, G_needed and B-05 arguments that use weight-1 g are then stated in units of "build-strength synapses", divided by 5.
- If the n1 w0.2 EPSP is above 0.5 mV: the recipe's AMPA is above the data even at build weight. The scale factor that matches is reported from P6.
- **Consequence estimates (E, no extra runs):**
  - G_needed in "synapses at w = 1" and in measured-unitary units;
  - B-05/CAP-03 with excitatory g scaled to data;
  - the E/I balance with g_E at 0.21 nS per synapse at weight 1.

## Cost cap
1 simulation of 76 cells (plus a rerun if the first fails for a technical reason). ≤ 8 cores. Expected wall time < 10 min, < 0.5 core-h. The instance is stopped by a trap on exit.
