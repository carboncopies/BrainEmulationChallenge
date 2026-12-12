# c02 deviations from PREREG.md

All D1–D4 were made during the offline design (step 7), before the first NES sim.

- **D1 Detector cell membrane.** PREREG listed the pong_handwired cell (R 100 MΩ, τm 10 ms). The design uses R 25 MΩ (τm 2.5 ms). Reason: with τm 10 ms the coincidence window is a knife edge in G (±1.5 ms at 7 nS, ±6 ms at 8 nS), and noise widens it past Δt = 0 (`offline/dscan.py` output in PREREG_design.md). PREREG said the cell parameters were the pong ones without saying they were open to design; they should have been listed as design values.
- **D2 Extra falsifier build N2.** PREREG's linear-sum null N (one LIFC cell, suprathreshold arms) is not linear in the stand-in at any G_N in 28–40 nS: each arm alone gives a ~2-spike burst, and a second EPSP on the first's tail adds spikes (|X| up to 0.3–0.8; `offline/nscan_lin.py`). N is kept unchanged and scored literally. N2 is added: two independent cells, one per arm, readout = summed count. This is the Atlas's "simple sum" by construction. Criteria `D2_*` in `criteria.json`. The overall verdict is given both ways.
- **D3 Count window.** PREREG gave the window as [t_A − 5, max(t_A, t_B) + 40] ms. The count-sum linear prediction needs the same window for paired, single-arm and blank trials, so one fixed window [15, 105] ms from trial start is used for all (t_A = 40 ms nominal). Every arrival and its EPSP falls inside it.
- **D4 SE in C1(c).** PREREG said SE "from the per-seed means" (3 values). The scorer uses the trial SE of each condition (n = 90). With 3 seeds a per-seed SE is too noisy to be a fair bound.
- **Noted, not changed.** C4(b)'s exclusion "|Δt| < 4" assumed the coincidence zone of N is at Δt ≈ 0. For N (delays as R) it is at Δt ≈ +8. Scored literally (|Δt| ≥ 4); RESULT.md also reports the values in the zone.

Recorded after the runs (the change itself was made before the first sim):

- **D5 Analysis script name.** PREREG said `score_c02.py`. No such file was written; the analysis is the shared `../c00_shared/fscore_curve.py` (sha256 prefix e2f501910493, on `fscore.py` 1bf7afe93f4b) with `criteria.json`, both written before the smoke sim. Per the brief, the shared scorer was extended rather than a second one written. PREREG did not pin the scorer hash (the c00 README convention); `score.json` records both hashes.
- **Noted.** PREREG's protocol asked for noise "so that blank trials give a small nonzero spike rate". The design gave 0 spikes in 180 blank trials per build (predicted in PREREG_design Q4). This makes C2 a weak test; see RESULT.md.
