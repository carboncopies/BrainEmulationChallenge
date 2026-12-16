# Realism tester changes, 2026-12-15 (fscore.py into the dynamic block)

**Why:** Randal's Dec 15 reply (A1) names `fscore.py` as a candidate for the tester's dynamic block. It is the functional half of the per-circuit profile protocol. The Atlas pilots c01 to c04 use it unchanged, directly or through extensions that import it.

1. **`spike_analysis/fscore.py`** is byte-identical to `atlas_pilots/c00_shared/fscore.py` (sha256 prefix `1bf7afe93f4b`). The preregistrations that pin this hash stay valid, and the scorer writes the same hash into every `score.json`. No line was changed.
2. **Docs:**
   - `spike_analysis/README.md` gains a section on input formats, the criterion stats, usage, outputs and the exit-code rule.
   - `README.md` gains a short "Dynamic block" section.
3. **Tests:** `tests/test_fscore.py` (5 tests). 31 tests in all, OK with unittest and pytest.
   - The pinned hash.
   - A golden run: Atlas c01 run D1 (inputs and the stored 2026-12-13 output in `tests/data/fscore_c01_D1/`) gives the same `score.json` (apart from the criteria-file path) and the same `score.md`.
   - A synthetic XOR-like run: the per-condition table, Wilson CI, FP/FN and latency, and every criterion stat with PASS and FAIL.
   - The response window edges and `respond_min_spikes`.
   - Several simulations through a pairs file.
4. **Unchanged:** `realism_tester.py` and `rt/`, so every structural metric and `step1.txt` stay the same. On V2T140 (NES model, STEP1 v3), `step1.txt` is identical to main, with B-05 13.79 nS FAIL.
5. **Not done (possible next step):** wiring `fscore` verdicts into `--step1`, so that one scorecard covers structure and function.
