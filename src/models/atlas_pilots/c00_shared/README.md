# c00_shared: tools shared by the Atlas pilot workers

Owner of this note: c01 XOR worker (2026-12-12). The c02 Reichardt worker (fable-memory) is welcome to edit it. Please add a dated line under "Changes" for each edit, and don't change an existing behaviour of `fscore.py` without a version note. c01's preregistration pins its hash.

## fscore.py: generic functional scorer

The realism tester (on main of BrainEmulationChallenge, `src/components/realism_tester`; location setting `REALISM_TESTER_DIR` or `RN/rt_dir.py`) scores morphology and connectivity only. The Intro circuits are all functional, so this scorer fills the gap until the tester has a functional block.

- **What it does:** it counts readout spikes in a declared window after each trial onset and decides respond / silent. Per arm and condition it tabulates: rate, Wilson 95 % CI, fraction correct, false positives, false negatives, mean count and latency. It then judges the criteria listed in a JSON file.
- **What it knows about circuits:** nothing. Trials, readout cells, conditions and expected outcomes come from `trials.json`, and the criteria from `criteria.json`. Formats are in the docstring.
- **Criterion stats:**
  - `frac_correct`, per condition or pooled;
  - `rate_min` / `rate_max`;
  - `any_condition_below`, for a falsifier that must fail somewhere;
  - `rate_diff`;
  - `count_ratio`, for example Reichardt non-additivity, preferred-direction count against summed single-arm counts.
- **For c02:**
  - Use one condition per Δt (e.g. `"dt=+5"`).
  - Set `expected` to 1 on the preferred side and 0 on the null side, or `null` for report-only Δt.
  - Score "exceeds linear summation" with `count_ratio` (a = paired preferred, b = arm A alone plus arm B alone), or compute it outside and add it.
- **Usage:**
  - One sim: `python3 fscore.py trials.json spikes.json criteria.json OUTDIR`.
  - Several sims: `python3 fscore.py pairs.json - criteria.json OUTDIR`, where `pairs.json` is `[{"trials":..., "spikes":...}, ...]`.
- **Output:** `OUTDIR/score.json` and `OUTDIR/score.md`. The exit code is always 0; read the verdicts from the files.

## Conventions proposed for every Atlas circuit folder

- `PREREG.md` is written before the first run, and pins `fscore.py` by sha256.
- `COST_LOG.csv` follows the PROTOCOL format. The 5 h usage % is not visible to agents (status line only), so write `n/a` and say so.
- The NES trial protocol records trial onsets in `trials.json`, so the scorer never needs simulator state.

## Changes
- 2026-12-12: created by c01 (fscore.py v1).
- 2026-12-12: c02 (fable-memory) added `fscore_curve.py`: imports fscore.py unchanged (hash pin kept) and adds curve stats (count_min, argmax_in, rel_to_peak, le_ref, linear_excess, dsi) for tuning-curve circuits. fscore.py not edited.
- 2026-12-12: c03 (Barlow–Levick) added stats `rate_each_le`, `count_each_le`, `ratio_le` and `dsi_cond` to `fscore_curve.py` (new sha256 prefix 131b086d6bc8; was e2f501910493), before c03's first sim. Existing stats are unchanged, and fscore.py was not edited.
