# c02 Reichardt detector: result of the Atlas pilot #02

Task tmxk47ollpu, run 2026-12-12 following `../PROTOCOL.md` v0.1 for `../SPEC_02.md`. The full table is in `SCORECARD.md`. The main question of the pilot is whether the protocol is a repeatable, cheap process; that is answered in sections 3 and 4.

## 1. Verdict

| criterion | verdict | key number |
|---|---|---|
| C1 signed-delay tuning (a–e) | **PASS** | R peaks at +7 (pooled) and at +7/+8/+8 per seed; the null side is at most 0.7 % of the peak |
| C2 non-additivity, declared margin (a, b) | **PASS**, but a weak test | excess 1.61 spikes over a linear prediction of 0 |
| C3(b) held-out delay d = 12 | **PASS** | R12 peaks at +12 (1.61 spikes); the null side is 0 |
| C3(c–e) | NOT TESTED | stated in PREREG |
| C4(a) symmetric falsifier S | **PASS** (S fails as required) | S at ±2 is 0.83/0.78 of its peak, so it fails C1b |
| C4(b) linear-sum falsifier N, as preregistered | **FAIL** | N is not linear: X_N = −0.72 at Δt = +8 (limit ±0.25) |
| C4(c) discrimination with identical code | **PASS** | R passes; S fails C1b; N fails C2a |
| D2: linear null N2, a deviation logged before any sim | PASS on pooled data | max \|X\| 0.12; N2 fails C2a. Seed 1 alone: −0.33 |
| C5 mirror and opponent (optional) | PASS | L peaks at −8; DSI +1.0 / −1.0 |

**Overall:**
- **As preregistered: FAIL.** The only failing item is C4b. The falsifier the preregistration chose, one LIFC cell with each arm strong enough to fire it alone, is not a linear sum: it is sublinear by 0.6–0.7 spikes where the two arms coincide (Δt = +6 to +9). The stand-in model predicted this before the first sim (Q7, deviation D2).
- **With the two-cell null N2** (logged as D2 before any sim): PASS.
- **Detector and controls:** the detector itself, R, R12 and L, met every criterion on every seed. All 10 numeric predictions hit.

**What the result does and does not show:**
- **C2 is weak.** Single arms and blank trials gave 0 spikes, so the linear prediction is 0, and any response at all counts as excess. The preregistration asked for a small nonzero baseline. The design did not deliver one, because noise broadened the tuning; this was predicted as Q4 and is stated, not hidden.
- **Threshold, not a multiplier.** The response follows the overlap of the two stamped input conductances (Pearson r 0.98 for R and 0.99 for R12; `analysis/mult_fit.json`). That is the threshold-coincidence mechanism. It is not a test of multiplication, which a point LIFC cell cannot perform (SPEC risk line).
- **Simulator vs stand-in:** NES agreed with the Python stand-in on 98.6 % of (build, trial) spike counts. Step 7, "offline first", worked here: the whole design was settled without spending a single sim on it.

## 2. Cost (from COST_LOG.csv)
- **Sims:** 4 (1 smoke run and 3 full runs), against a planned 6–10 and a cap of 10. Every build ran side by side in one network per seed, so one sim covered all 6 builds.
- **Time:**
  - NES wall time 0.57 h (11 min per full seed, 162 s simulated at dt 0.1 ms);
  - agent time about 2.2 h, of which about 1 h was design and preregistration.
- **Compute:** 1.24 core-h useful. **6.06 core-h were wasted** by my idle NES instance, which ran for 6.3 h after the job ended because nothing stopped it until I was re-briefed. This is the biggest cost item, and a protocol gap (F11).
- **5 h usage %:** not visible to the agent (n/a), as c01 also found.

## 3. Where PROTOCOL.md was wrong or missing a step
Numbered as in `PROTOCOL_FEEDBACK_c02.md`, which has the proposed text for each.

1. **F1, step 0:** the 5-hour usage % cannot be logged. It reaches only the status-line script, not the agent. The cost log columns and the stop rule ("stop at 90 %") cannot be followed as written.
2. **F2, step 6/8:** "the existing NES API stack" is not defined. The only NES running belonged to Randal (ports 8000/8001, not to be touched). The protocol should say to start an own instance from a named build on its own ports and cores, as c01 and c02 both did independently.
3. **F3, step 0:** the protocol shows one prereg per step (`PREREG_<step>.md`). A design circuit needs two stages:
   - the criteria, written before design, so the design cannot shape them;
   - the design values and numeric predictions, written after the offline design and before the first sim.

   c02 did this as `PREREG.md` plus `PREREG_design.md`.
4. **F4, step 5b:** "Set `OnsetDelay_ms`" is not enough. NES merges receptors per (source, target) pair and takes the **median** onset delay, with a per-pair conductance cap. Two delays on one pair silently become one, so each delayed arm needs its own source neuron. This was not in the protocol or in LEARNINGS.
5. **F5, step 5b:** "neuron parameters from step 2" treats cell parameters as fixed. For a timing circuit, τm sets the coincidence window and is a design value: D1 changed it from 10 to 2.5 ms. The protocol should say which cell parameters are design values.
6. **F6, steps 1 and 8:** the falsifier must be checked as buildable in the model class before it is preregistered. "Linear sum" cannot be built as one LIFC cell, because each suprathreshold arm fires a burst. The stand-in showed this offline, but only after the criteria were fixed. A 5-minute offline check of the null belongs before the criteria are frozen.
7. **F7, step 8:** a count-based non-additivity test is trivial when single arms are silent. The protocol should require either a nonzero baseline (single-arm response > 0) or a subthreshold readout (Vm, which the Atlas withholds) whenever "exceeds linear" is a criterion.
8. **F8, step 8 NES traps:** two more traps belong in the list:
   - the simulation dt must be no coarser than the Δt resolution being scored (Pong used 1 ms);
   - SetSpecificAPTimes inputs are checked only after the refractory period, so forced inputs closer than 2 ms apart are dropped. The noise sources used a 3 ms dead time for this reason.
9. **F9, step 3:** the profile is defined for NetMorph structure (`type_map`, `defaults`, `literature`), and `realism_tester.py` needs a NetMorph directory or NES model. A stamp circuit has no structure to test. Two things are missing:
   - a stated "functional-only" profile variant;
   - a rule for where the functional gates live: in the assumptions file `tester` blocks pointing at the shared scorer, as c01 and c02 both did.
10. **F10, step 8:** there is no shared functional scorer in the protocol. c01 wrote `c00_shared/fscore.py`; c02 needed tuning-curve statistics and added `fscore_curve.py` without editing `fscore.py`, whose hash is pinned. The protocol should name the scorer and the rule "extend, do not fork; pin the hash in PREREG". c02's PREREG named a script that was never written (D5).
11. **F11, step 6:** "stop idle instances" needs to be automatic. My `run_all.sh` did not stop NES at the end, so the instance idled for 6.3 h at about 1 core (6 core-h, five times the useful compute). The smoke-time reading of 0.13 core idle was wrong; idle after a load is about 1 core, which matches the protocol's 1.4. The protocol should require every batch script to stop its instance when it finishes.
12. **F12, step 8:** building all variants side by side in one network per seed (design, mirror, nulls, held-out) is cheaper than one sim per build, and the protocol should recommend it for stamp circuits. Without it, 6 builds × 3 seeds would have been 18 sims.
13. **F13, step 0:** duplicate dispatch. My previous task (tmxjx0u8dxi) was sent to two workers. A step-0 check ("is another worker's PREREG or job already in this folder?") would have caught it before any work.
14. **F14, step 5b:** "Read every value back" was not done through GetConnectome. Delays and conductances were verified indirectly instead: stamped lists in `run_meta.json`, input times exact, and first-spike times within 0.1 ms of the stand-in. The protocol should say whether an indirect check is acceptable for a stamp.
15. **F15, cost log file name:** the protocol says `COST_LOG_<id>.csv`; the brief said `COST_LOG.csv`, and c01 used `COST_LOG.csv`.
16. **F16, step 2:** for a designed rung-1 circuit, step 2 (biological reference values) produced only the two Atlas paper cards, unverified and unused in any gate. The protocol should allow "step 2 not applicable; analogy sources listed" for designed circuits, instead of implying a literature table.

## 4. Is this a repeatable, cheap process? (pilot answer)
- **Yes for a stamp circuit:**
  - 4 sims, under 1 h of NES time and about 2 h of agent time from reading to scored result;
  - every numeric prediction hit;
  - the one FAIL came from the preregistered falsifier, and it was predicted.
- **What made it cheap:**
  - the offline stand-in, copied from NES source rules and confirmed by one smoke sim;
  - all builds in one network.
- **What would make the next circuit cheaper:**
  - F3 and F6 (check the falsifier offline before freezing the criteria);
  - F11 (auto-stop), which here cost more than everything else together.
- **Not shown by this pilot:**
  - whether the process holds for grown or hybrid circuits, where step 5a dominates the cost;
  - whether a reviewer accepts the deviations (D2 in particular).

## Files
- **Preregistration and deviations:** `PREREG.md`, `PREREG_design.md`, `DEVIATIONS.md`, `criteria.json`.
- **Assumptions and profile:** `step3/STEP1_ASSUMPTIONS_c02_v1.{json,md}`, `step3/profile_c02.json`.
- **Offline design:** `offline/` (the stand-in, scans and predictions).
- **Simulation scripts:** `run_nes.py`, `run_all.sh`, `inst_c02.sh`, `compare_standin.py`, `protocol.py`.
- **Data and scores:** `runs/full_s{1,2,3}/`, `runs/score_pooled/`, `runs/score_s{1,2,3}/`, `analysis/mult_fit.json`.
- **Write-ups and cost:** `SCORECARD.md`, `COST_LOG.csv`, `PROTOCOL_FEEDBACK_c02.md`.
- **Shared scorer:** `../c00_shared/fscore_curve.py`.
