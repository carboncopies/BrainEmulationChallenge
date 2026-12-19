# O-2 deviations and notes (2026-12-15)

1. **No deviation from the method in PREREG_O2 §4.** The run is `run_o2.py`, 600 of 600 jobs, 673 s, 16 workers, BLAS threads 1, nice 10 (`run_o2.log`).
2. **The analysis script was written after the run**, as PREREG §7 says. It applies only the §4 verdict rules and the §5 predictions.
3. **Post hoc, not preregistered:** `posthoc_second.py` (6 jobs) shows which check fails when a second memory is added. It is labelled post hoc wherever it is used.
4. **Prediction 6 is worded as an event at 25 % confidence.** "Did not happen" is therefore scored MISS, but it is the outcome we expected (75 %).
5. **Note:** `../dscan_ip_h.py` (an input to R1, frozen) imports the old tester copy `realism_tester/`. It ran at 11:09 on 2026-12-15, before the copy was replaced by MOVED.md. It must be pointed to `rt_dir.py` before any rerun; that change goes in a new file version, not an edit to the frozen one.
6. **Post hoc, exploratory (E), 2026-12-18 (J1, John approved): rerun at R2's measured G_needed.** The frozen PREREG_O2 assumed G 19 nS (main) and 16/23 nS (sensitivity). R2 measured 13.72 nS (H′1) and ≤ 14.7 nS (H′2/H′3). New files `run_o2_gneeded.py`/`.sh` reuse the frozen `run_o2.job`/`o2lib` unchanged (FROZEN_O2.sha256 checked OK before the run). G 13.72 and 14.7 nS, cue 0.75 only, all 20 arms × 3 networks × draws = 300 jobs, 801 s, 8 workers (cores 16–23). Scored by `analyze_o2_gneeded.py` with the §4 verdict rule; not a confirmatory result, and the frozen predictions are not rescored. Results: `RESULTS_O2_GNEEDED.md`.
