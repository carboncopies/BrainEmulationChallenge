# Proposed edits to PROTOCOL.md v0.1, from pilot c02 (Reichardt, stamp)

These are proposals only; PROTOCOL.md has not been edited. Each item gives:
- where the change goes;
- what happened in c02;
- the proposed text.

Evidence is in `RESULT.md` §3, `DEVIATIONS.md` and `COST_LOG.csv`. Items marked **(c01 too)** were also found by the c01 XOR pilot.

## Step 0. Cost log and preregistration

**F1. Usage % is not visible to agents (c01 too).**
- Where: step 0 and the cost log format.
- What happened: the 5-hour usage % is passed only to the status-line script, so the agent cannot log it or apply the 90 % stop rule.
- Proposed text: "`usage_5h_*_pct`: write `n/a` unless the orchestrator supplies the value in the brief. The 90 % stop rule is enforced by the orchestrator, not the worker."
- Alternative: expose the value to agents, for example by having the status line write it to a file.

**F3. Two preregistration stages for designed circuits.**
- Where: step 0, Outputs.
- What happened: c02 wrote `PREREG.md` (criteria, at 07:53Z) and then `PREREG_design.md` (design values and predictions, 08:07Z), both before the first sim at 08:10Z.
- Proposed text: "For a designed circuit, preregister twice:
  - (1) `PREREG.md`: criteria, falsifiers, protocol, budget and stop rule, written before any design computation;
  - (2) `PREREG_design.md`: design values and numeric predictions from the step 7 offline model, written before the first sim.

  Each must be timestamped before what it constrains."

**F10. Name the scorer and pin it.**
- Where: step 0 ("the analysis script") and step 8.
- What happened: c02's PREREG named `score_c02.py`, which was never written; the analysis used the shared scorer instead (logged as D5).
- Proposed text: "The analysis script is `c00_shared/fscore.py`, or an extension that imports it unchanged (for example `fscore_curve.py` for tuning curves), plus a per-circuit `criteria.json`. PREREG pins the sha256 of each. Extend the shared scorer; do not fork it."

**F13. Check for duplicate dispatch before starting.**
- Where: step 0, first line.
- Proposed text: "Before writing anything, check the circuit folder and the job registry for another worker's PREREG or a running job for the same task. If there is one, stop and report a duplicate."
- Why: task tmxjx0u8dxi was dispatched to two workers.

**F15. Cost log file name.**
- Where: the cost log format.
- Proposed text: "`COST_LOG.csv` in the circuit folder (one file per circuit)."
- Why: c01, c02 and the briefs all use this name; the protocol says `COST_LOG_<id>.csv`.

## Steps 1–2. Spec and reference values

**F6. Check the falsifier offline before freezing the criteria.**
- Where: step 1, the falsifier line; also step 8.
- What happened:
  - the Atlas falsifier "simple sum" was preregistered as one LIFC cell with suprathreshold arms;
  - the stand-in then showed this cell is not linear (2-spike bursts, X down to −0.7), so the preregistered verdict was a FAIL on the null and not on the circuit;
  - N2 (two cells, summed) was added as D2.
- Proposed text: "Each falsifier must be buildable in the declared model class. Before freezing the criteria, run the falsifier in the offline model (minutes) and confirm it shows the property it stands for (for example, linearity for a 'linear sum' null). If it cannot, write the null as a construction that is the property by definition (for example, independent channels summed), and say so."

**F16. Step 2 for designed rung-1 circuits.**
- Where: step 2.
- Proposed text: "For a designed circuit whose gates are functional only, step 2 may be 'not applicable'. List the Atlas paper cards as analogy sources with `verified: false` and state that no value from them is gated."

## Step 3. Assumptions file and profile

**F9. A functional-only profile for stamp circuits (c01 too).**
- Where: step 3.
- What happened: `realism_tester.py` needs a NetMorph directory or an NES model with structure; a stamp circuit has no structural gate to test, so the tester was not run.
- Proposed text: "For stamp circuits, the profile is functional-only: an empty or analogy-only `literature`, plus `parameters` with verification status (source read, or simulator matched). Functional gates live in the assumptions file `tester` blocks, which point to the shared scorer and the criterion ids in `criteria.json`. The step 3 pass is then: every gate has a scorer criterion."
- Examples: `c01_xor/step3/`, `c02_reichardt/step3/`.

## Step 5b. Stamp

**F4. NES merges receptors per pair.**
- Proposed text: "NES merges abstracted receptors per (source, target) pair: the onset delay is the **median** of the merged receptors, and the summed conductance is capped at g_peak per pair (`Neuron.cpp:84-104, 150-157`). Two different delays on one pair become one. Give each delayed pathway its own source neuron."
- Also add this to LEARNINGS.

**F5. Cell parameters can be design values.**
- What happened: D1 changed τm from 10 to 2.5 ms.
- Proposed text: "List which neuron parameters are fixed by biology (step 2) and which are design values. For timing circuits, τm (R·C) sets the coincidence window and is a design value."

**F14. Read-back.**
- Proposed text: "'Read every value back' means GetConnectome after load, or an equivalent check named in PREREG, such as forced-input timing plus first-spike agreement with the offline model within 0.1 ms."
- Why: c02 used the indirect check; say which is acceptable.

## Step 6. Build and run infrastructure

**F2. Define the simulator stack (c01 too).**
- What happened: the brief said "use the existing NES API stack", but the only running NES was Randal's.
- Proposed text: "Start your own NES + API instance from a named build, on your own ports and pinned cores (example: `c02_reichardt/inst_c02.sh`, `c01_xor/inst_x.sh`). Never use or stop another user's instance. Record the build commit in PREREG."

**F11. Stop instances automatically.**
- What happened: c02's instance idled for 6.3 h after the job ended, burning 6.06 core-h, five times the useful compute.
- Proposed text: "Every batch script that uses an NES instance stops it as its last action (trap on EXIT), unless the next job is already queued. Log idle core-h as a cost row. An NES that has loaded a sim idles at about 1 core."
- Note: this replaces "stop idle instances", which relies on the worker being awake.

## Step 7. Offline first

**Add to Status, as evidence for the step:**
- c02: a Python stand-in copied from the NES LIFC source agreed with NES on 98.6 % of 24,300 per-trial spike counts, with first-spike times within 0.1 ms;
- the whole design (τm, G, noise, nulls) was settled with 0 sims;
- 10 of 10 numeric predictions hit.

**Proposed text:**
- "For stamp circuits, copy the simulator's update rules into a stand-in (neuron update, reset, refractory period, receptor kernel, per-pair merge and cap).
- Validate it with one smoke sim; the PREREG states the acceptance threshold, for example ≥ 90 % per-trial count agreement.
- Then design entirely offline."

## Step 8. Functional test

**F7. Non-additivity needs a nonzero baseline.**
- Proposed text: "If a criterion is 'exceeds the linear sum' scored on spike counts, single-arm responses must be above zero (by design: background drive or subthreshold-but-firing arms). Otherwise the linear prediction is 0 and the test is trivial. If this is not possible, say so in PREREG and add a subthreshold test where the Atlas allows Vm."

**F8. More NES traps.**
- "**dt:** the integration step must be no coarser than the Δt resolution being scored (c02 used 0.1 ms for a 1 ms grid; Pong used 1 ms)."
- "**Forced inputs:** SetSpecificAPTimes events are applied only outside the source's refractory period. Forced trains with intervals under 2 ms lose spikes; use a dead time of 3 ms or more."

**F12. Build variants side by side.**
- Proposed text: "For stamp circuits, put the design, the mirror, every null and every held-out variant in one network per seed, driven by the same inputs. One sim then scores all of them under identical stimuli."
- Why: c02 needed 4 sims instead of 18.

## Status table (step overview)

Proposed status changes:
- **Step 8 for stamp circuits:** PROVEN (Pong, pendulum, Reichardt c02).
- **Step 3 functional-only profile:** NEW, as used in c01 and c02.
