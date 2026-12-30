# O-2 results: offline multi-memory estimate, P = 1, 3 and 5, with the H-cap arms (2026-12-15)

Scored against the frozen `PREREG_O2.md` (sha 74592f83c69c, frozen 19:26:27Z, commit 21c9cda9).

What this is and isn't:
- Offline only: no NES, nothing emailed or pushed.
- A **preview**: the main G_needed is 19 nS, measured (M) with build-strength GABA. With COMP-09's inhibition it is not yet measured; that is R2's job.
- Method, arms and verdict rules are John's proposals, not approved. The minimum engram of 13 cells (K/N ≥ 0.10) is Randal provisional.

## Bottom line
**No arm makes P ≥ 3 look feasible, and none even reaches P = 2.**
- Across all 600 jobs (5 base graphs × 4 E_max × 3 networks × 4 conditions × 3 trim draws), the largest capacity on any network is **1 memory**.
- Overall verdict by the PREREG rule: **no**.

**Per-arm verdicts, main condition** (cue 75 %, G 19 nS; capacity per network H1/H2/H3; "holds P" = capacity ≥ P on at least 2 of 3 networks):

| arm | P = 1 | P = 3 | P = 5 | Randal needed? |
|---|---|---|---|---|
| grown (inside A-08), any E_max | no (0/0/0) | no | no | — |
| COMP-06 ×1.5, untrimmed or E_max 240 | yes (0/1/1) | no | no | yes (stronger pairs) |
| COMP-06 ×2, untrimmed or E_max 240 | yes (1/1/1, engram 25–27) | no | no | yes |
| fair (b) p ≈ 0.17–0.20 (D_PP 0.03) | no (0/1/0) | no | no | yes (higher p, regrowth) |
| fair (b) p ≈ 0.22–0.25 (D_PP 0.05), untrimmed or E_max 240 | yes (1/1/1, engram 35–40) | no | no | yes |
| any arm at E_max 150 or 100 | no | no | no | — |

## H-cap arms (CAP-03b trims): they do not help
- **E_max 240 nS** (the v4 CAP-03 value, John's proposal) changes nothing at the main condition: capacity is unchanged in 15 of 15 (base, network) pairs.
  - It trims 1–4 cells and 1–10 % of the excitation on the grown graph.
  - It trims more on the ×2 graph: 7–9 cells, 14–26 %, because the doubled loads exceed 240 more often.
- **E_max 150 and 100** remove 8–51 % of the excitation, all of it from the hub cells. That takes away the only attractor each network has:
  - single engrams collapse (×2: 26 → 4–7 cells at E_max 100; p 0.24: 36 → 2 cells);
  - the arms lose even P = 1;
  - no second memory appears.
- The H-cap hypothesis ("removing hub excess separates memories") is **not supported**.
- A trim value can still be chosen; the choice is about safety, not about holding more memories. At E_max 240 the trim costs nothing.

## G_needed sensitivity (preview)

| G_needed | arms that hold P = 1 (of 20) | best capacity |
|---|---|---|
| 16 nS (M, median G90) | 11: also fair (b) D_PP 0.03, and the E_max 150 trims of ×1.5, ×2 and fair (b) D_PP 0.05 | 1 |
| 19 nS (M, all members) | 6 | 1 |
| 23 nS (E, +20 %) | 1: COMP-06 ×2, untrimmed | 1 |

- Capacity never rose when G went up, nor fell when G went down (0 violations).
- The cue-50 % condition is never better than 75 % (0 violations). There, only COMP-06 ×2 holds P = 1.
- **So if R2 finds that COMP-09's inhibition raises G_needed toward 23 nS, even P = 1 needs COMP-06 ×2.**

Full table (every arm × condition): `tables_o2.md`.

## Why a second memory never fits (post hoc, `posthoc_second.py`, untrimmed ×2 and D_PP 0.05 arms, main condition)
- **There is one attractor per network.** Every passing single memory, from any seed, shares a median **74–96 %** of its cells with the first memory.
- **Most passing seeds already overlap the first seed:**
  - ×2: 44 of 48, 375 of 388 and 84 of 254 (H1/H2/H3);
  - D_PP 0.05: 4 of 8, 39 of 193 and 3 of 3.
  - In 59 of the 140 runs that hold one memory, no second seed could even be tried.
- **When a second memory is tried, it is recruited into the first.** It shares 14–39 cells with it, and both memories then fail the unrelated-cue check: a cue from the other memory retrieves this one. Every attempt failed this way (38 attempts, 0 by size or consistency).
- This is the same "single dense core" that engram_j found. The core is the hub cluster, the axon ball (CAP-03 table: median 4–9 nS of input, maximum 277–436 nS).
- More memories need more than one core, or an encoding rule that does not recruit into the existing core. Neither pair strength nor p, nor trimming the core, provides that.

## Prediction scorecard (PREREG §5, none rewritten): 9 HIT, 1 MISS

| # | prediction (confidence) | result | |
|---|---|---|---|
| 1a | grown, untrimmed, capacity 0 on 3 of 3 (85 %) | 0/0/0 | HIT |
| 1b | ×2, untrimmed, capacity 1 on 3 of 3 (75 %) | 1/1/1 | HIT |
| 1c | D_PP 0.05, capacity ≥ 1 on 3 of 3 (70 %) | 1/1/1 | HIT |
| 2 | no arm holds P = 3 at main (75 %) | none | HIT |
| 3 | no arm holds P = 5 anywhere (90 %) | none | HIT |
| 4 | E_max 240 leaves capacity unchanged in ≥ 80 % (65 %) | 15 of 15 | HIT |
| 5 | E_max 100 shrinks the best single engram by ≥ 20 % for ×2 and D_PP 0.05 (60 %) | yes | HIT |
| 6 | some trimmed arm reaches capacity ≥ 2 (25 %) | max 1 | MISS (the expected outcome, 75 %) |
| 7 | capacity ordered G 23 ≤ G 19 ≤ G 16 everywhere (85 %) | 0 violations | HIT |
| 8 | cue 50 % ≤ cue 75 % everywhere (85 %) | 0 violations | HIT |

## New context, folded in (the frozen predictions are unchanged)
- **(a) AMPA unitary check** (`randal_dec15/ampa_unitary/REPORT.md`):
  - At conversion weight 0.2, NES gives the CA3 unitary EPSP (0.61 vs 0.66 mV). Weight 1, which every potentiated pair in O-2 uses, is therefore about **5× potentiation**. G_needed 16–19 nS equals 44–52 unpotentiated pairs.
  - So the arms that hold P = 1 already assume strong LTP on every pair inside the memory. COMP-06 ×2 is about 10× the unitary EPSP.
  - None of this changes O-2's verdicts. It does make the COMP-06 arms less realistic than they looked.
- **(b) Literature** (`randal_dec15/LIT_RANDAL_DEC15.md`): CA3 pairs have 1–2 contacts, so A-08's upper bound should be 2.0.
  - The fair (b) arms keep the grown 1.6–1.8 synapses per pair, inside 2.0.
  - COMP-06 ×1.5 and ×2 correspond to 2.6–3.4 synapses per pair, above both 2.5 and 2.0.
  - So with the corrected A-08, **fair (b) D_PP 0.05 is the only arm that holds P = 1 without breaking A-08.** It still needs Randal's OK for the higher p (COMP-03) and a regrowth, and it fails at G 23.
- **(c) R0 smoke:**
  - Per-pair GABA weight works.
  - `SaveModel` drops edited weights, so a patched model copy is the workaround.
  - There is no per-pair STDP block, and pruned pairs revive under STDP.
  - So CAP-03b as written in v4 (API prune, or weight 0 with STDP blocked) cannot be done through the API. The remaining route is removing the receptor records in a declared, patched model copy.
  - This is a v5 change to CAP-03b and to R1 §1, not made here. Since the trims give no memory benefit at E_max 240, the stop-gap matters only for safety.

## What this means for the plan (John's reading, not approved)
- **The single memory is still the reachable target** on H-type graphs: fair (b) D_PP 0.05, or COMP-06 ×2. Both need Randal. R1 and R2 stay useful for it, and R2's G_needed decides whether P = 1 survives at all (it fails at 23 nS for the fair (b) arm).
- **"Several memories" (Randal's C.1) is not reachable on these graphs** under recruitment encoding, at any p, pair strength or trim we tried. Options to put to Randal:
  1. an encoding rule that keeps a new memory out of the existing core (his pending theta/ACh answer);
  2. growth without a single central hub cluster: the axon ball is the core;
  3. a larger N with p kept, so that more than one core can form.

  Each needs its own preregistered offline estimate before any NES time.

## Files
- `PREREG_O2.md` / `.sha` and `FROZEN_O2.sha256`;
- `o2lib.py`, `run_o2.py`, `run_o2.log`, `results_o2.json`;
- `analyze_o2.py` → `analysis_o2.json` and `tables_o2.md`;
- `posthoc_second.py` → `posthoc_second.json`;
- `DEVIATIONS.md`.

**Erratum (2026-12-30):** line 3 first cited PREREG_O2's sha as 2735328adc78, which is PREREG_R1's sha. The correct sha is 74592f83c69c, matching `PREREG_O2.sha` and `FROZEN_O2.sha256`. This was a citation typo only: the frozen file, the scoring and every result are unchanged (DEVIATIONS O2-E2).
