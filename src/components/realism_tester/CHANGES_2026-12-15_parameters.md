# Realism tester changes, 2026-12-15 (profile parameters; Atlas c01 feedback F10)

**Why:** the per-circuit profiles of the Atlas pilots (c01–c04) keep the model parameters they rely on in a `parameters` field, with a source and a `verified` flag, but the tester read only `literature`. Randal's Dec 15 reply (B2) also asks that a value set to reach a function be declared in the profile with its range and reason. Such declared compensations now appear in every report.

1. **`rt/compare.py`:**
   - `load_profile` normalises `parameters` into a list of entries. It accepts the list form (c01–c03) and the dict form `{name: value}` (c04).
   - New functions: `parameters_of`, `parameter_status` (in range / outside / declared), `parameter_counts` and `parameter_lines`.
2. **Output:**
   - `summary.txt` has a "profile parameters" block after the header line, then "declared compensations".
   - `results.json` has `profile_parameters` and `profile_parameter_counts`.
   - `report.html` has a "Profile parameters" table on the checks tab.

   Parameters are reported, never gated: gates stay in the step-1 file.
3. **No change without parameters:**
   - On V2T140 (NES model, `--cell-types` its Netmorph folder, `ca3_verified`, `--step1 STEP1_ASSUMPTIONS_v3.json`), `step1.txt` is identical to main e9ac3221 (B-05 13.79 nS FAIL) and `summary.txt` is byte-identical.
   - `results.json` gains only the two new keys; `meta.seconds` differs as timing.
   - With a demo copy of `ca3_verified` plus 3 parameters, `step1.txt` is still identical, and `summary.txt` differs only by the new block.
4. **Tests:** `tests/test_parameters.py` (6 tests): list form, dict form, no parameters, summary lines, summary unchanged without parameters, report payload. 32 tests in all, OK with unittest and pytest.
