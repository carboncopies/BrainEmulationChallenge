Golden fixture for `tests/test_fscore.py`: Atlas pilot c01 (XOR), run D1, scored on 2026-12-13 by `fscore.py` sha256 `1bf7afe93f4b` (the version pinned in the c01, c03 and c04 preregistrations).
- `trials.json`, `spikes.json`, `criteria.json`: the inputs as used.
- `expected_score.json` and `expected_score.md`: the output. `criteria_file` was set to `criteria.json` here; it was an absolute path.

The verdicts are TT FAIL, NULL PASS and SEL FAIL: D1 was the first design, which failed truth table TT. That gives the test a mix of verdicts.
