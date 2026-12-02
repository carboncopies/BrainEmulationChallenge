# score_goal.py test (2026-11-27 ~02:30)
Usage: `python3 score_goal.py --net NAME --on raw_on.json [--off raw_off.json] [--tag T]` (new W2 format, uses cards/NAME.json + viz dump + tester); `--legacy` for inhib_c rawI_* files. Output: `scores_goal/<tag>/{score.json,report.md,events.json,audit_cells.csv}`.

## inhib_c C77 / C77x and C66 / C66x (legacy path; items 3-4 and the flag-level caps)
| run | 75 % ce | 50 % ce | recruit 25 / single / unrel / blank | median / max last spike | GABA-on chain | GABA-off still active 100-450 ms | W2/inhib_c published |
|---|---|---|---|---|---|---|---|
| C77 | 6/6 | 5/6 | 0/6, 0/4, 0/4, 0/2 | 18.1 / 96.9 ms | 13/13 | 13/13 | same (6/6, 5/6, 18.1, 96.9, 13/13 off); their chain 12/13 uses a different definition |
| C66 | 6/6 | 6/6 | 0, 0, 0, 0 | see events.json | 13/13 | 13/13 | 6/6, 6/6, off 13/13: same |
Items 3, 4, 5 PASS on both; items 1-2 "not evaluable" (E4 networks, no card). Strict all-member completion: C77 13/13, C66 7/13 (weak tail, consistent with 75 % completion only).

## New-format path, item-5 audit (G128_D017 tuning sims, counted as tuning only)
- **t1 (EQ1, ints 0 and 25 not programmed):** cells over 49.5 nS: **interneuron 0 = 171.5, interneuron 25 = 136.6** (AMPA + NMDA, programmed record over the as-built connectome). W2's "127 / 105 nS" are the non-member AMPA only; the cell totals including member inputs are 171.5 / 136.6. The 4 G128 tuning sims therefore broke the cap on 2 of 27 interneurons, as the addendum says. FAIL on item 5.
- **e3 (EQ2):** 0 cells above 49.5 (tolerance 0.05 nS); max exceedance 0.0013 nS; 23 cells are strictly above 49.5 by <= 0.0015 nS (rounding of programmed nS to 1e-4 and float32 read-back). PASS on item 5.
- The audit agrees with W2's recorded member / interneuron totals (0 mismatches > 0.2 nS).
- Item 1 on G128_D017 from the tester: length 51,257, reach 362.6, interneuron ball 8.9 -> FAIL (reach < 380), item 2 p 0.130 fallback. Verdict is "not evaluable" because no GABA-off file was supplied.

## Limits (stated plainly)
- As-built strength = min(1, weight_sum) x g_peak_sum from the grown-model dump (reproduces W2's 127.4 / 105.4); the programmed record is W2's (what was sent). The scorer does **not** re-read weights from a live NES model after programming (the sim is deleted after each run); the NES read-back mismatch counts are W2's and are labelled so in the report. A truly independent read-back needs W2 to save the programmed model or a probe in the run: not available tonight.
- The chain definition is mine (first interneuron spike between the first member spike and the last pyramidal spike of the event); W2's rc_score adds a 2 ms slack and a <= 30 ms interneuron burst limit.
- Item 3 verdict needs a confirm-sized run (6 x 75 %, 6 x 50 %); tuning runs get the numbers but "confirm_sized false" and no pass.
