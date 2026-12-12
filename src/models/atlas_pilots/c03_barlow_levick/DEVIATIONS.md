# c03 deviations from PREREG.md

All entries below were made during the offline design (step 7), before the first NES sim (PREREG_design.md, 15:36Z).

- **D1 Veto-centred builds Vc, V12c, ARRc added; V, V12, ARR kept and scored literally.**
  - **Problem:** PREREG defines the stamped inhibition so that the GABA onset at the output lags A's AMPA onset by D_eff = 8 ms. Its veto band, though, is [−10, −7].
  - **Why that fails:** a veto needs the inhibition to be in place before the excitatory spike, which comes about 2 ms after AMPA onset. With D_eff = 8 the fast edge of the veto sits at Δt ≈ −8. The 1 ms input jitter spreads that edge over about 3 ms.
  - **Stand-in result:** rate(−8) ≈ 0.19 and rate(−7) ≈ 0.30 (scans `offline/scan2-4.py`; prediction `offline/pred/`). The preregistered builds are therefore predicted to fail C1(b) and C1(c) on the band's own edge, not on the veto mechanism.
  - **The added builds:** they keep D_eff as a design value instead. dIc is the largest stamped delay with stand-in max rate ≤ 0.05 on [−10, −7]: 3 ms, so D_eff ≈ 4.96 ms. The held-out V12c uses dIc + 4, never tuned.
  - **Scoring:** the same criteria are scored on them as `D1_*` gates. The verdict is given both ways.
  - **Lesson (c02 F6 again):** the criteria were frozen without an offline check of where the veto edge falls.
- **D2 Readout for the array.** PREREG named the readout ARR = U1 + U2. It is implemented as the readout list `['ARR_c0', 'ARR_c1']`, summed by the scorer; this is the same thing, recorded for clarity.
- **Noted, not changed.**
  - PREREG's C5(a) says "r_E0 on [−10, −7] ≥ 0.8 × rA(E0)". It is scored pooled over the band (`count_ratio`), not per Δt.
  - C2 "speed regimes" uses `analysis/speed.py` on the scorer's table.
