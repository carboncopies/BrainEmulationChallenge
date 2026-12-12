# PROTOCOL: building an Atlas circuit by design, not by search

Version 0.1, 2026-12-11. Written from what we did on CA3 (Nov–Dec 2026), Pong, the double pendulum and the NetMorph head-to-head. No new runs were made for this document. Paths are absolute, or relative to `~/cos/netmorph_work/recipe_v2/randal_reply_n/` (shortened `RN/`).

**The method in one sentence.** Write down what the circuit must do and what biology allows, before building. Then derive the configuration and the weights from a model of the mechanism, check them offline, and spend simulator time only to confirm.

The alternative it competes with is the optimization method (Marianna Gabrielyan, Illia, Tiffany). That method samples many growths, fits random forests and proposes settings with DiCE (`NetmorphParOptim/multi_target_optim.py`).

**Status labels used below**
- **PROVEN:** worked end to end on at least one circuit, with files.
- **PARTLY:** worked for some sub-goals and failed or was untested for others.
- **NEW:** not yet done; proposed here.

## Step overview

| # | Step | Output | Status | Typical cost |
|---|---|---|---|---|
| 0 | Open the cost log and preregistration | `COST_LOG.csv`, `PREREG_<step>.md` | PROVEN (prereg), NEW (cost log) | minutes |
| 1 | Circuit spec | `SPEC_<id>.md` | NEW for Atlas circuits (CA3 had an equivalent in pieces) | 0 sims, ~1 h agent time |
| 2 | Biological reference values | literature table with verification status | PROVEN (CA3) | 0 sims; 0.5–1 day of agents for a large circuit |
| 3 | Assumptions file and tester profile | `STEP1_ASSUMPTIONS_vN.json` and a profile JSON | PROVEN (CA3 v1→v2; Randal checked) | 0 sims, hours |
| 4 | Choose the build mode: stamp, hybrid or grow | a line in the spec | NEW as an explicit step (the Atlas gives a mode per circuit) | minutes |
| 5 | Configuration design (grow/hybrid) or circuit instantiation (stamp) | config and recipe, with predictions | PROVEN for growth statistics; PARTLY for morphology targets | 0–60 growths |
| 6 | Grow or build, then check against the profile | tester report and step-1 PASS/FAIL table | PROVEN | 15–30 min per 116-cell growth; tester 8–20 s |
| 7 | Weight-space programming, offline first | weight design and offline feasibility | PROVEN (pendulum, Pong); PARTLY (CA3) | seconds to minutes per design |
| 8 | Functional test in the simulator | preregistered result, with nulls and the falsifier | PROVEN (Pong, pendulum); PARTLY (CA3) | from 1 min (stamp) to 5 h (pendulum 180 s) per run |
| 9 | Scorecard and hand-off | `SCORECARD.md` and the Atlas hand-off checklist | PROVEN (scorecards); NEW (Atlas checklist) | ~1 h |

Iterate between steps only with a new preregistration and a new version of the assumptions file. Never change a target after seeing a result without a recorded reason and a version bump (Randal, Dec 6).

---

## Step 0. Cost log and preregistration (runs across all steps)

- **Inputs:** the step about to start.
- **Outputs:**
  - Before any run: a preregistration with numeric predictions, pass rules, budget, stop rule and the analysis script. Examples: `RN/combo_h/PREREG.md`, `RN/design_i/PREREG.md`, `RN/calib_g/PREREG.md`.
  - After the run: hits and misses scored against the preregistration, and every deviation listed (`DEVIATIONS.md`).
  - One row per job in the cost log (format at the end).
- **Pass:** the preregistration has a timestamp earlier than the first run. Any change after that is a logged deviation.
- **Why:** this is what let Randal trust our numbers. It also caught our own errors:
  - the 75 %-cue triviality (Dec 5);
  - the withdrawn 40 nS calibration, which turned out to be the fatigue cap (Dec 8).

## Step 1. Circuit spec

- **Inputs:** `circuits.json` (the Atlas record: `description`, `success_criteria`, `build`, `papers`, `state_handed_on`) and the parents' scorecards.
- **Outputs:** `SPEC_<id>.md` with:
  - the function, written as a test: inputs, outputs, decision window, number of trials;
  - the Atlas falsifier, turned into a matched-null build;
  - released and withheld data;
  - the model class;
  - what the circuit inherits from its parents, and what it hands on;
  - a cost estimate.
- **Tools:** `../atlas_tools/build.py` regenerates `circuits.json` from a new Atlas copy.
- **Pass:** every success statement is measurable with a named statistic and threshold, or is marked "open, needs a decision".
- **Status:** NEW for Atlas circuits. On CA3 the same information grew piece by piece through Randal's decisions (Dec 4–11), which cost several email rounds. Writing it first should save those rounds.

## Step 2. Biological reference values

- **Inputs:** the spec, the Atlas papers, and literature searches.
- **Outputs:** a table of quantities. Each row has a value or range, species and preparation, source with page or figure, and `verified` true or false with the reason.
  - Examples: `RN/realism_tester/profiles/VERIFICATION_NOTES.md` (33 CA3 entries checked: 21 verified after correction) and `RN/lit_gaps/`.
- **Pass:**
  - Every gate value has a source.
  - Values read from a WebFetch paraphrase or an abstract only are `verified: false`.
  - Each full-tissue value has a note on how it scales to the model (Randal, Dec 4: our model is a scaled-down CA3-like patch, so full-size numbers are not absolute targets).
- **Status:** PROVEN on CA3.
- **Lessons:**
  - Measurement method often explains most of the spread in published values (CA3 p 0.5–9 %).
  - Parallel literature agents hit rate limits; resume them with SendMessage.
- **Cost:** 0 sims. Five parallel agents for the CA3 gaps (`lit_gaps`, Nov 26) took about half a day. The Intro circuits need few values (see their specs).

## Step 3. Assumptions file and realism-tester profile

- **Inputs:** steps 1–2 and the reviewer's decisions.
- **Outputs:**
  - **Assumptions file.** `STEP1_ASSUMPTIONS_vN.json` plus a readable `.md`, versioned with a changelog. Each entry has:
    - `id`, `title`, `value_or_rule`;
    - `role` (gate or report);
    - `status` (decided, provisional or open);
    - `source` and `reason`;
    - an optional `tester` block (metric, stat, threshold or band, tolerance, extra stats to report).
    - Example: `RN/randal_dec6/STEP1_ASSUMPTIONS_v2.json` (55 entries).
  - **Profile.** A per-circuit tester profile JSON (`RN/realism_tester/profiles/*.json`: `type_map`, `defaults`, `literature`). The per-circuit profile protocol Randal wants is this pair of files. It does not depend on how the circuit is built.
- **Tools:** `RN/realism_tester/realism_tester.py --model <NetMorph dir or NES model> --profile <profile> --step1 <assumptions.json> --out <dir>`. It is pushed to the BrainEmulationChallenge repo on branch `realism-tester-step1-2026-12-11`. The tester reads every target from the file and has no defaults of its own (Randal decision (j)).
- **Pass:** no gate is left open; provisional entries are listed as such; the reviewer has accepted the version.
- **Status:** PROVEN on CA3 for morphology and connectivity.
- **Gap:** the tester has no functional or electrophysiology metrics yet. The Intro circuits are all functional (see step 8), so the tester needs a functional block or a separate scorer.
- **Cost:** 0 sims, a few hours, plus one review round.

## Step 4. Choose the build mode

- **Inputs:** the Atlas `build.modeKind` and the spec.
- **Output:** stamp, hybrid or grow, with the reason.
- **Rule:**
  - **stamp:** structure is not under test. Instantiate a deterministic NES circuit (examples: `pong_handwired.py`; `xor_bs`/`xor_sc` in BEC `src/models/`).
  - **hybrid:** grow where structure is part of the challenge, and stamp the rest (Pong step 4: grown g2 connectome, weights written blind).
  - **grow:** connectivity statistics are gated (CA3).
- **Pass:** the mode covers every gate in the assumptions file. A morphology gate cannot be met by stamping.
- **Status:** NEW as an explicit step. The Atlas sets 13 circuits as stamp, 8 as hybrid and 4 as grow, so most circuits skip the expensive part of step 5.

## Step 5. Configuration design

### 5a. Grow or hybrid: NetMorph config-space programming (mechanistic)

- **Inputs:** gates on structure (p, synapses per pair, lengths, reach and so on), NetMorph hard limits (`bio_ranges.json` plus `bio_check.py`), and stored growths.
- **Procedure (what worked):**
  1. **Map knobs to pathways from stored growths before growing new ones.** Volume and geometry set p for every pathway. Axon dm and B_inf set arbor size. Per-pathway D_synmax moves only its own pathway. Pyramidal and interneuron dendrite B_inf set dendrite length. `days` is a strong knob. Source: `RN/faster_path/C_samples`, LEARNINGS 2026-11-25.
  2. **Write a small scaling law per pathway**, calibrate it on few runs, and invert it for the target. This was the mechanistic arm (`~/cos/netmorph_work/headtohead/mech_arm.py`).
  3. **Get synapse counts offline wherever possible.** A NetMorph contact counter scans D_synmax on fixed arbors: one 8 s pass, then 23 ms per value, within 2 % of real regrowth (`RN/faster_path/B_hybrid/common.py`, `val.py`). Only arbor changes need new growth.
  4. **For more than 2–3 free inputs, use sequential GP sampling.** It reached a 2–5 % target in a median of 5–9 growths, against 18–38 for random or LHS sampling (`RN/faster_path/C_samples`, `RN/e2e/surrogate.py`).
  5. **Screen arbor shape cheaply with `sample_growth.py`** (Randal's, branch `rkoene-20261104-schema-tree`). It gives arbor shape only; connectivity needs full growth.
- **Outputs:** a config file, the predicted value with an interval for every gated metric, and the preregistration.
- **Pass:** every gated prediction lies inside its band, with the seed SD taken into account. Seed noise on E4: Pyr→Pyr p CV 12 %, other pathways 11–34 %.
- **Status:**
  - **PROVEN on growth statistics.**
    - Head-to-head (Nov 11), equal budget of 62 growths: the mechanistic arm had 6 target hits in 9 nomination runs, against 1 for the RF+DiCE arm. It also ranked held-out configs better (Spearman 0.89 against −0.66 on the nominated J).
    - End-to-end pipeline (Nov 26): 60 growths in total. The counter matched 55 of 57 growths, and 3 of 3 picked settings landed in the target region. Randal's plan budgeted 700–2,200 growths per pathway (`RN/e2e/SCORECARD.md`).
    - Combined recipe (Dec 8, `RN/combo_h`): 6 of 7 morphology gates on 3 seeds.
  - **PARTLY on morphology targets.**
    - Interneuron reach and the axon ball could not be reached by any growth setting (e2e).
    - B-05 (inhibitory synapses per pyramid) is out of reach at our cell counts and went back to Randal for a decision.
    - The method shows quickly when a target cannot be met, but it cannot meet it.
- **NetMorph gotchas** (check every time):
  - A chained direction model is ignored unless `direction_model=` is also set in that subset. Verify this in the `*_report`.
  - NetMorph line 379 has a synapse-fraction bug. Use the fixed build only where that is agreed (MR !7).
  - The same seed is not the same arbor: about 70 % node agreement. Grow once and reuse.

### 5b. Stamp: instantiate the circuit

- **Inputs:** the spec, plus the neuron and receptor parameters from step 2.
- **Procedure:** build neurons and receptors directly in NES through the Python client. Set signs, `OnsetDelay_ms`, conductances and weights. Read every value back.
- **Status:** PROVEN.
  - Pong hand-wired controller.
  - The pendulum NES build: 222 LIFC neurons and 1,998 receptors from a formula.
  - BEC XOR examples.

## Step 6. Grow or build, then check against the profile

- **Tools:**
  - **Parallel runs:** nesfarm (`RN/multi_instance/nesfarm.py`; config `~/.config/nesfarm.json`). Pin each instance with `taskset`. Check machine load first, and stop idle instances, which burn about 1.4 cores each.
  - **Morphology and connectivity:** `RN/realism_tester/realism_tester.py --step1`.
  - **Labels:** `RN/bars.py`.
  - **Memory feasibility:** `RN/scale_a/capacity.py`.
- **Procedure:**
  1. Run at least 3 seeds.
  2. Confirm each growth finished from its files (`.synapses`, `.neurons`, report), not from the return code. nesfarm reported "0 failed" while 6 batches were incomplete (Dec 8).
  3. Run the tester and record PASS, FAIL or REPORT for each entry.
- **Pass:** every gate passes on every seed (or on the declared k of n), with the tester output archived.
- **Cost:**
  - Growth time is about 0.106·N^2.14 s under load: 15–30 min for 116 cells contended, 7.7 h for 348 cells.
  - Tester 8–20 s per growth; capacity.py 1–127 s.
  - NES RSS up to about 7 GB per instance for large models.

## Step 7. Weight-space programming, offline first

- **Inputs:** the built connectome (grown or stamped), the function, the neuron model, and the caps (CAP-02: no weight above the grown conductance; CAP-03 per-cell input, value still open).
- **Procedure:**
  1. **Derive the weights from a model of the function. Do not search.**
     - Pendulum: LQR gain K, then encoder ranges, operating point Ge0, slope S, per-variable synapse budget and output size. Everything follows from formulas (`bec-dpend src/models/double_pendulum/dp_derive.py`).
     - Pong: a recipe from the connectome only, written blind (`bec-pong src/models/pong_netmorph/pong_transplant.py`, `transplant_recipe.json`).
     - CA3 memories: eigenvalue (ρ) and per-member input designs, LP under caps (`RN/math_tests`, `RN/design_i/dlib.py`).
  2. **Calibrate the one number you cannot derive, with a preregistered calibration run.**
     - CA3: the cued conductance needed to fire a member, about 16 nS (`RN/calib_g`).
     - Pendulum: the decoder constant, a one-parameter regression.
  3. **Check feasibility offline on the real graph before any sim.** `RN/design_i` showed on the grown synapse lists alone that no memory can complete at p 0.13. That saved a full round of NES runs.
     - Use worst-member bounds, not mean-field guides. The mean-field guide passed at K 15–30 where the real complete-rate was 1–7 %.
  4. **Pre-filter with a reduced model only if it was calibrated against the simulator.**
     - `RN/faster_path/B_timing/rnt.py` matches 16 stored NES runs within 10–25 % once it includes NES's per-pair conductance cap.
     - Add a stress margin (recurrent excitation ×1.15), and verify 2–3 candidates in NES after every tuning round. Optimizers settle exactly where the surrogate is biased.
- **Outputs:** the weight file, its derivation, and the offline feasibility result.
- **Pass:** offline feasibility at the target, on worst-case members or cases.
- **Status:**
  - PROVEN for the controllers. Pendulum: 8 of 8 NES 30 s runs and 3 of 3 180 s runs upright. Pong: 64/64 truth table and play 0.964 with blind weights on the grown connectome.
  - PARTLY for CA3. Hand-set designs reached partial completion; designs within the grown ceiling were found infeasible at p 0.13 and are now Randal's decision (Dec 11).

## Step 8. Functional test in the simulator

- **Inputs:** the spec's test and falsifier, and the weights from step 7.
- **Procedure:** preregister, then run:
  - all cases (the full truth table, both directions, every cue class), with held-out repetitions: at least 30 per class where it is cheap;
  - the matched null: the Atlas falsifier built and run under the same protocol;
  - controls (for example GABA off, a shuffled connectome).
- **NES traps:**
  - **Fatigue cap:** LIFC `FatigueThreshold` (300 in our models) silences cells under sustained driving. Space trials or declare the value.
  - **Forced volleys:** NES updates neurons in index order, so STDP in a same-step volley learns only low→high index pairs.
  - **STDP:** NES STDP only potentiates.
  - **API timeout:** set `Timeout_ms` to 600000 in API.cfg for long loads.
- **Outputs:** a results file scored against the preregistration.
- **Pass:** the spec's criteria on the held-out set, and the falsifier fails where the spec says it must.
- **Status:** PROVEN for Pong and the pendulum. PARTLY for CA3 (no complete recall within caps yet).
- **Cost:**
  - Stamp circuits with a few neurons: seconds to minutes per run.
  - Pendulum closed loop: about 1 s of wall time per 10 ms tick, so 180 s took 5.1–5.2 h.
  - CA3 recall runs: minutes each.

## Step 9. Scorecard and hand-off

- **Outputs:**
  - `SCORECARD.md`: every gate and functional criterion as PASS or FAIL, with seeds and the file that holds each number.
  - Prediction hits and misses.
  - Deviations.
  - Cost totals from the log.
  - The Atlas hand-off list:
    1. diagram;
    2. per-pathway targets;
    3. versioned NES and NetMorph config;
    4. effective NetMorph directives (`.nibr.clp`);
    5. reports, warnings, versions and seeds;
    6. a target-versus-achieved report;
    7. the tuned state, acquisition manifest and known deviations.
  - What the circuit hands to its children (`circuits.json` `state_handed_on`).
- **Pass:** a reviewer can rerun the tester and reproduce every gated number. Randal did this for V2T140 and B_inf 10.5 on Dec 7.
- **Status:** PROVEN for the scorecards. The Atlas hand-off list is NEW.

---

## Cost log format

One CSV per circuit, `COST_LOG_<id>.csv`, with one row per job. Append rows; never edit them.

```
date,circuit,step,job_id,kind,n_growths,n_sims,n_cells,wall_h,core_h,agent_model,usage_5h_start_pct,usage_5h_end_pct,tokens_in,tokens_out,outcome,prereg,notes
2026-12-12,01,6,x01_build_s1,sim,0,8,7,0.05,0.1,sonnet,12,13,,,PASS,PREREG_8.md,
```

- **kind:** growth, sim, offline, literature or review.
- **wall_h:** elapsed time of the job, excluding time spent waiting on a human.
- **core_h:** from `/proc` or `ps` (NES and API CPU time). Idle instances count.
- **usage_5h_*:** the 5-hour usage % from the status line. This is the number John budgets by. Tokens are optional, if the harness reports them.
- **outcome:** PASS, FAIL, PARTIAL, VOID (void runs stay in the log).

Per-circuit totals for the comparison:
- growths and sims to the first full PASS;
- wall hours and core hours;
- usage % summed over the 5-hour windows;
- human decision rounds (for example, emails to Randal).

**Comparing with the optimization method needs the same totals from that method.** We know only Randal's plan figure (700–2,200 growths per pathway) and our equal-budget head-to-head (62 growths each). We have no measured wall-time or usage figure for their method. Ask for one, or run their pipeline on one Intro or Core circuit under the same log.

## What is proven, in short

- **Proven:**
  - Assumptions-first gating with a tester that only reads targets.
  - Mechanistic config design for connectivity statistics, which beat RF+DiCE at equal budget.
  - Offline contact counting.
  - Formula-derived weights for controllers (Pong, pendulum).
  - Offline feasibility before sims.
  - Preregistration with scored predictions.
- **Not proven:**
  - Reaching morphology targets that growth cannot produce (reach, axon ball, B-05).
  - Complete memory recall within biological caps.
  - Any functional-metric support in the tester.
  - Any Atlas circuit other than #17.
  - Any cost comparison with the optimization method on the same circuit.
