# c02 Reichardt detector: scorecard (PROTOCOL step 9)

- **Scorer:** `../c00_shared/fscore_curve.py` (sha256 prefix e2f501910493) on top of `fscore.py` (1bf7afe93f4b), with `criteria.json` (3b0d11b5fbb2).
- **Window and scope:** one fixed window [15, 105] ms. 3 seeds, 90 trials per Δt when pooled.
- **Where the numbers are:**
  - pooled: `runs/score_pooled/score.{json,md}`;
  - per seed: `runs/score_s{1,2,3}/`;
  - raw data: `runs/full_s{1,2,3}/{trials,spikes,run_meta}.json`.
- **To rerun:** `python3 ../c00_shared/fscore_curve.py runs/pairs.json - criteria.json OUT`.
- **Order of the files:** PREREG.md was written at 07:53Z, criteria.json at 08:05Z, PREREG_design.md at 08:07Z, and the first sim ran at 08:10Z.

## Gates (pooled; per-seed results in the last column)

| # | criterion | value (pooled) | verdict | per seed (s1 / s2 / s3) |
|---|---|---|---|---|
| C1a | R peak in [6, 10] | +7 (1.61 spikes per trial; +8 is also 1.61) | PASS | +7 / +8 / +8 |
| C1b | R on Δt ≤ 0 below 10 % of peak | max 0.7 % (Δt = 0) | PASS | 0 / 0 / 2 % |
| C1c | R on Δt ≤ 0 at most max(rA, rB) + 2 SE | rA = rB = 0, no violations | PASS | PASS ×3 |
| C1d | R peak ≥ 0.5 | 1.61 | PASS | 1.67 / 1.60 / 1.67 |
| C1e | (a) and (b) on each seed | see the per-seed column | PASS | |
| C2a | X(peak) ≥ 0.5 and r ≥ 2P | X = 1.61, P = 0 | PASS (trivial, see RESULT) | PASS ×3 |
| C2b | X ≤ 0.10 for Δt ≤ −2 | max X = 0 | PASS | PASS ×3 |
| C3b | R12 peak in [10, 14], null side < 10 %, C2a | +12 (1.61), null 0 %, X = 1.61 | PASS | +13 / +12 / +12 |
| C4a | S fires on both sides (±2 ≥ 0.5 of peak) and fails C1b | 0.83 / 0.78; C1b fails | PASS | 0.94/0.76, 0.70/0.70, 0.85/0.88 |
| C4b (prereg N) | \|X_N\| ≤ 0.25 for \|Δt\| ≥ 4, and N fails C2a | X_N = −0.72 at +8; fails C2a (X = 0.27) | **FAIL** (the linearity half fails) | linearity FAIL ×3 |
| C4c | identical code gives R PASS, S and N FAIL | R passes C1 and C2; S fails C1b; N fails C2a | PASS | |
| D2 (N2) | \|X_N2\| ≤ 0.25 at every Δt, and N2 fails C2a | max \|X\| = 0.12; fails C2a (X = 0.11) | PASS | linearity FAIL (−0.33) / PASS / PASS |
| C5 | L peak in [−10, −6], null side < 10 %; DSI ±8 | −8 (1.67), 1.3 %; DSI +1.0 / −1.0 | PASS (optional) | −7 / −8 / −8 |
| C3c–e | spatial separation, reverse-phi, filter ablation | not tested (stated in PREREG) | n/a | |

**Overall verdict:**
- **As preregistered: FAIL.** C4b fails, because the one-cell linear-sum null N is not linear.
- **With deviation D2** (the two-channel null N2 in place of N): PASS on pooled data. N2's linearity check fails on seed 1 alone (−0.33 at Δt = +10 and +14, 30 trials per cell).

The preregistration did not say whether D2 is scored pooled or per seed. "Pooled unless noted" applies, so the pooled verdict stands, and the seed-1 result is reported here.

## Reported, not gated
- **Multiplicative fit** (`analysis/mult_fit.json`): we computed the overlap of the two stamped AMPA kernels, with input jitter included, and compared it with the measured response, R(Δt).
  - R: Pearson r = 0.984. The overlap peaks at +8 and the response at +7; both curves are 7 ms wide at half maximum.
  - R12: r = 0.990. Both peak at +12.
  - So the response follows the product-like overlap of the two inputs. This is supralinearity from a threshold, not a multiplier.
- **Stand-in vs NES:** spike counts agree on 98.6 % of (build, trial) pairs per seed (7984, 7995 and 7980 of 8100). First-spike times for R differ by at most 0.08 ms.
- **Blank and single-arm trials:** 0 spikes in 180 blank, 90 A-only and 90 B-only trials for every build except N and N2.

## Predictions (PREREG_design.md): 10 of 10 hit
| Q | prediction | observed | |
|---|---|---|---|
| Q1 | R peak at +7 or +8, 1.4–1.9 spikes | +7, 1.61 | HIT |
| Q2 | R null side ≤ 3 % of peak | 0.7 % | HIT |
| Q3 | C1 passes on all 3 seeds | yes | HIT |
| Q4 | rA, rB and blank ≤ 0.02, so C2a is trivial | all 0 | HIT |
| Q5 | R12 peak at +11 to +13 | +12 | HIT |
| Q6 | S peak in [−1, +1], ±2 ≥ 0.6 of peak | peak 0; 0.83 / 0.78 | HIT |
| Q7 | N fails C4b (sublinear by ≥ 0.4 near +8) | X = −0.72 at +8 | HIT |
| Q8 | N2 linear (\|X\| ≤ 0.25) and fails C2a | pooled 0.12; fails C2a | HIT (pooled; seed 1 alone misses) |
| Q9 | L peak at −8, DSI ≥ 0.95 | −8; DSI 1.0 | HIT |
| Q10 | wall time under 15 min per full run | 11.0–11.5 min | HIT |

## Cost (COST_LOG.csv)
- **Sims:** 4 of the planned 4 (cap 10): 1 smoke run and 3 full runs.
- **Wall time:** NES sim time was 0.57 h. Active agent time was about 2.2 h.
- **Core-hours:** 1.24 core-h of useful compute. A further **6.06 core-h was wasted**: my NES instance idled for 6.3 h between the end of the job and my re-brief.
- **5 h usage %:** n/a. It is not visible to the agent.

## Hand-off (Atlas list; stamp build, so items 4 and 7 are mostly n/a)
1. **Diagram:** the build table in PREREG.md and the network in PREREG_design.md.
2. **Per-pathway targets:** the stamped delays and G in `step3/STEP1_ASSUMPTIONS_c02_v1.json` (RD-S-01 and RD-GEN-04).
3. **Versioned NES config:** stock NES master dee7ee406; build in `run_nes.py`; `run_meta.json` for each seed.
4. **NetMorph directives:** n/a (no growth).
5. **Seeds, versions and warnings:** seeds 1–3; noise generator RandomState(100 + seed); `logs/run_all.log`.
6. **Target vs achieved:** the table above.
7. **Known deviations:** D1–D5 in `DEVIATIONS.md`.

**State handed on** (`state_handed_on`): a calibrated delay-line coincidence cell.
- Cell: τm 2.5 ms; G 13.75 nS per arm; firing edge 13.25 nS.
- Window: about 7 ms wide at half maximum.
- Delay: the peak tracks the stamped delay to within 1 ms (d = 8 gives a peak at +7 or +8; d = 12 gives +12).
