# Proposed edits to PROTOCOL.md v0.1, from pilot c03 (Barlow–Levick, point-neuron surrogate)

These are proposals only; PROTOCOL.md has not been edited. The evidence is in RESULT.md, SCORECARD.md, DEVIATIONS.md and COST_LOG.csv. "(c02 Fn)" marks an item c02 already raised; c03 adds evidence for it.

## Step 0. Preregistration

**G1. Check criterion feasibility offline before the criteria are frozen (c02 F6, again).**
- What happened:
  - PREREG.md set the veto band [−10, −7] and D_eff = 8 ms. The offline stand-in then showed the band's fast edge sits on the veto slope (jitter spreads it over about 3 ms), so the preregistered build was predicted to fail C1b and C1c.
  - The fix (D1, an earlier veto) makes a second criterion, the held-out "moved by 4 ms" check, infeasible, because the veto is 10 ms wide.
  - Both FAILs were predicted before the first sim and occurred exactly as predicted.
- Proposed text: "Before PREREG.md is frozen, run the offline model once with provisional design values and check that some design can pass all gates together. Record that check in PREREG.md. Criteria that no design can pass jointly are fixed before freezing, not by a deviation."
- This needs a short loop of PREREG draft → offline feasibility → PREREG frozen → design → PREREG_design. It keeps the two-stage preregistration (c02 F3) and moves feasibility into stage 1.

**G2. Held-out parameter checks must exceed the tuning width.**
- What happened: C3 "moved" asks that a 4 ms held-out delay shift free Δt = −8. With a 10 ms veto set, a 4 ms shift cannot do that; both V12 and V12c show the veto did shift (by 3–5 ms).
- Proposed text: "A held-out check either shifts the parameter by more than the tuning width (measured offline), or tests the shift of a feature (peak, edge) within a stated tolerance, not a fixed probe point."

**G3. Say which gates are per-seed.**
- What happened: PREREG made C1 per-seed (C1f) and left C4a pooled. C4a passes pooled (0.077) and fails on seed 3 alone (0.115). This is the same ambiguity c02 met for D2.
- Proposed text: "Each gate states pooled or per-seed. Default: pooled, and per-seed results are reported."

## Step 3. Assumptions file and profile

**G4. Functional-only profiles for designed circuits.** c03, like c02, has no tissue statistics to gate. The profile carries functional tester pointers (scorer + criteria ids), and its literature entries are `verified: false` with "no value used".
- Proposed text: "For a designed rung-1 circuit, `profile_<id>.json` may be functional-only; `literature[]` then lists analogy sources with `verified` and `used_for`."

## Step 6. Build and run infrastructure

**G5. Auto-stop of own NES instance works (c02 F11 confirmed).**
- What happened: `run_all.sh` used `trap './inst_c03.sh stop' EXIT`. It stopped NES and the API after each of the 3 runs: smoke, Vm and the 3-seed job. Ports were free afterwards, and no idle core-hours were lost (c02 lost 6.06 core-h).
- Proposed text (as c02 F11): "The run script starts its own instance and stops it in an EXIT trap."

**G6. Usage % still not visible (c02 F1).** No change. `usage_5h_*_pct` is logged as n/a, and the 90 % stop rule could not be applied by the worker.

**G7. NES facts that circuit specs should state.** These were read in NES master dee7ee406 source on 2026-12-12 and confirmed by sims:
- Receptors merge per (source, target, neurotransmitter), with the median OnsetDelay per group (`LIFCNeuron.cpp:396-403`). Each stamped delay needs its own source cell.
- Each receptor keeps its own reversal potential (`Neuron.cpp:58`), so E_GABA is set per receptor.
- LIFC cells record `Vm_mV` per step through `GetRecording()`. A 25-trial Vm sim took 8 s. This makes Vm criteria cheap at the point-neuron level.
- NES has no axial coupling, so any Atlas row with a "Vm along the dendrite" or "Passive multicompartmental cable" model class is BLOCKED on NES today.
- Proposed text: put these in the NES notes that PROTOCOL step 5 points to. Each SPEC should check its Atlas modelClass against them in its "Feasibility" section; SPEC_03 already did.

**G8. Dale's law needs explicit interneurons.** An inhibitory "arm" from an excitatory input means an added relay cell (IN_B). It adds a latency (2.96 ms here) that must be counted in D_eff.
- Proposed text (step 5b): "When an Atlas arm changes sign, build it through an inhibitory relay neuron and include the relay's latency in the stamped delay budget."

## Step 8. Functional test

**G9. Extend the shared scorer, and log it in its README.** Four stats were added to `c00_shared/fscore_curve.py` before the first sim, and the new hash was pinned in PREREG_design.md:
- `rate_each_le`, so every condition is ≤ the threshold;
- `count_each_le`;
- `ratio_le`;
- `dsi_cond`.

The existing stats were unchanged, and a dated line was added to `c00_shared/README.md`. This worked as c02 F10 proposed, and no edit is needed beyond F10.

**G10. Report the stand-in vs NES agreement as a standard check.** Count agreement was 98.2–98.3 % per seed, interneuron spikes were exact, and all 30 criterion verdicts matched on pooled data and on each seed. The offline model predicted the whole scorecard. Proposed text (step 7/8): "Score the stand-in prediction with the same scorer and criteria before the first sim. After the runs, report verdict agreement per criterion."

## Status table (c03)

| step | status | note |
|---|---|---|
| 0 preregistration | done | two stages; feasibility check came too late (G1) |
| 1–2 spec and reference values | done | SPEC_03; Atlas card values are not used in gates |
| 3 assumptions and profile | done | step3/, functional-only (G4) |
| 5b stamp | done | 8 builds, one network per seed |
| 6 infrastructure | done | own instance, trap stop worked (G5) |
| 7 offline | done | stand-in with GABA; 4 scans; predictions P1–P12 |
| 8 functional test | done | 5 sims of the 10 cap |
| 9 scorecard | done | prereg FAIL; D1 FAIL (C3 moved only); 12/12 predictions hit |
| strict criterion 2 | NOT TESTED / BLOCKED | needs a cable model (RESULT.md §4b) |
