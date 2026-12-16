# O-2 deviations and notes (2026-12-15)

1. **No deviation from the method in PREREG_O2 §4.** The run is `run_o2.py`, 600 of 600 jobs, 673 s, 16 workers, BLAS threads 1, nice 10 (`run_o2.log`).
2. **The analysis script was written after the run**, as PREREG §7 says. It applies only the §4 verdict rules and the §5 predictions.
3. **Post hoc, not preregistered:** `posthoc_second.py` (6 jobs) shows which check fails when a second memory is added. It is labelled post hoc wherever it is used.
4. **Prediction 6 is worded as an event at 25 % confidence.** "Did not happen" is therefore scored MISS, but it is the outcome we expected (75 %).
5. **Note:** `../dscan_ip_h.py` (an input to R1, frozen) imports the old tester copy `realism_tester/`. It ran at 11:09 on 2026-12-15, before the copy was replaced by MOVED.md. It must be pointed to `rt_dir.py` before any rerun; that change goes in a new file version, not an edit to the frozen one.
