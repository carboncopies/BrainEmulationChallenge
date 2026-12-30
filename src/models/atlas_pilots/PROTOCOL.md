# PROTOCOL: building an Atlas circuit by design, not by search

**Version 2.0.2, 2026-12-30** (2.0.2 adds one step-6 rule, sequential Netmorph growth per NES instance; details in `PROTOCOL_ADDENDUM_2.0.2_sequential_growth.md`). **2.0.1, 2026-12-15,** changed only the realism-tester path in steps 2, 3 and 6; see the changelog. **v2.0, 2026-12-13,** folds in the protocol feedback from the Atlas pilots c02 (Reichardt, `c02_reichardt/PROTOCOL_FEEDBACK_c02.md`, F1–F16) and c03 (Barlow–Levick, `c03_barlow_levick/PROTOCOL_FEEDBACK_c03.md`, G1–G10), plus the c03 strict cable builds (`c03_barlow_levick/cable/RESULT_strict*.md`). c01 (XOR) had no feedback file on 2026-12-13; it goes into v2.1. v1 (0.1, 2026-12-11) is kept unchanged as `PROTOCOL_v1.md`. Each v2 rule cites its source item in brackets, e.g. [c02 F11]. The changelog is at the end.

Version 0.1 was written from what we did on CA3 (Nov–Dec 2026), Pong, the double pendulum and the NetMorph head-to-head. No new runs were made for this document. Paths are absolute, or relative to `~/cos/netmorph_work/recipe_v2/randal_reply_n/` (shortened `RN/`). `RT/` is the realism tester on main of BrainEmulationChallenge, `src/components/realism_tester` (Randal, Dec 15: use the tester on main). Scripts find it through one setting: the environment variable `REALISM_TESTER_DIR`, else `RN/rt_dir.py` (default: the bec-netmorph worktree, which has origin/main merged). The old copy `RN/realism_tester/` holds only a pointer (`MOVED.md`).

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

- **First action: check for duplicate dispatch** [c02 F13]. Before writing anything, check the circuit folder and the job registry for another worker's PREREG or running job on the same task. If there is one, stop and report a duplicate.
- **Inputs:** the step about to start.
- **Outputs:**
  - Before any run: a preregistration with numeric predictions, pass rules, budget, stop rule and the analysis script. Examples: `RN/combo_h/PREREG.md`, `RN/design_i/PREREG.md`, `RN/calib_g/PREREG.md`.
  - After the run: hits and misses scored against the preregistration, and every deviation listed (`DEVIATIONS.md`).
  - One row per job in the cost log (format at the end).
- **Pass:** the preregistration has a timestamp earlier than the first run. Any change after that is a logged deviation.

### v2 rules for preregistration

- **Two stages for designed circuits** [c02 F3], with feasibility moved into stage 1 [c03 G1]:
  1. Draft `PREREG.md`: criteria, falsifiers, protocol, budget and stop rule.
  2. **Feasibility check, offline, before freezing (G1).** Run the offline model once with provisional design values. Confirm that some design passes every gate *jointly*, and that each falsifier shows the property it stands for (step 1). Record the check in PREREG.md. Criteria that no design can pass jointly are fixed *before* freezing, never by a deviation. (c02 and c03 both ended in preregistered FAILs that the stand-in had predicted exactly: the criteria, not the builds, were infeasible.)
  3. Freeze `PREREG.md`, timestamped and hashed.
  4. Design (step 7) and write `PREREG_design.md`: the design values, and numeric predictions scored with the same scorer, before the first sim.
- **Development seed** [c03 strict]. Seed 0, or a named dev seed, is used for every offline and dev check. Scoring seeds (default 1–3) are never used before the freeze.
- **Held-out rule (G2)** [c03 G2; c03 strict v1/v2]:
  - A held-out check either shifts the parameter by more than the tuning width (measured offline), or tests the shift of a *feature* (peak, edge, best value) within a stated tolerance. Never a fixed probe point.
  - Choose held-out values from the model's prediction alone, without simulating them. State the selection rule before screening.
  - Calibrate any shift predictor on *every* dev intervention, including the ones that look off-pattern. Predict each feature separately: a window has two edges that can move differently (strict #03 v1 failed with one number for two edges; v2 passed with a predictor per edge).
  - The predicted shift must exceed the tolerance by enough that a no-shift null fails. If it cannot (for example, under a cap), say so before scoring, and report whether the null would pass.
- **Scope of every gate (G3)** [c03 G3]: each gate states *pooled* or *per seed*. Default: pooled, with per-seed values reported. Core gates that must hold on each seed say so.
- **Name and pin the scorer** [c02 F10, c03 G9]: `c00_shared/fscore.py`, or an extension that imports it unchanged (`fscore_curve.py`, …), plus `criteria.json`. PREREG pins the sha256 of each. Extend the shared scorer, never fork it. Add a dated line to `c00_shared/README.md`, and rerun the earlier circuits' scoring to show their verdicts are unchanged.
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
- **v2: the falsifier must be buildable and checked offline** [c02 F6]. Build each falsifier in the declared model class and run it in the offline model before freezing. Confirm it shows the property it stands for (for example, linearity for a "linear sum" null). If it cannot, write the null as a construction that has the property by definition (for example, independent channels summed), and say so.
- **v2: a Feasibility section** [c03 G7]. Check the Atlas `modelClass` against the NES facts in step 5b. If NES cannot represent it (for example, "Vm along the dendrite" or a passive cable), mark the strict row BLOCKED in NES and name the alternative (step 5c).
- **Status:** NEW for Atlas circuits. On CA3 the same information grew piece by piece through Randal's decisions (Dec 4–11), which cost several email rounds. Writing it first should save those rounds.

## Step 2. Biological reference values

- **Inputs:** the spec, the Atlas papers, and literature searches.
- **Outputs:** a table of quantities. Each row has a value or range, species and preparation, source with page or figure, and `verified` true or false with the reason.
  - Examples: `RT/profiles/VERIFICATION_NOTES.md` (33 CA3 entries checked: 21 verified after correction) and `RN/lit_gaps/`.
- **Pass:**
  - Every gate value has a source.
  - Values read from a WebFetch paraphrase or an abstract only are `verified: false`.
  - Each full-tissue value has a note on how it scales to the model (Randal, Dec 4: our model is a scaled-down CA3-like patch, so full-size numbers are not absolute targets).
- **Status:** PROVEN on CA3.
- **Lessons:**
  - Measurement method often explains most of the spread in published values (CA3 p 0.5–9 %).
  - Parallel literature agents hit rate limits; resume them with SendMessage.
- **Cost:** 0 sims. Five parallel agents for the CA3 gaps (`lit_gaps`, Nov 26) took about half a day. The Intro circuits need few values (see their specs).
- **v2: designed rung-1 circuits** [c02 F16]. If a circuit's gates are functional only, step 2 may be "not applicable". List the Atlas paper cards as analogy sources with `verified: false`, and state that no value from them is gated.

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
  - **Profile.** A per-circuit tester profile JSON (`RT/profiles/*.json`: `type_map`, `defaults`, `literature`). The per-circuit profile protocol Randal wants is this pair of files. It does not depend on how the circuit is built.
- **Tools:** `RT/realism_tester.py --model <NetMorph dir or NES model> --profile <profile> --step1 <assumptions.json> --out <dir>`, on main of BrainEmulationChallenge (`src/components/realism_tester`; it includes `--step1`, compressed input, the conductance measures `g_in`/`g_inh`, the pathway table and the reach and pile-up measures). Propose tester changes as merge requests against main. The tester reads every target from the file and has no defaults of its own (Randal decision (j)).
- **Pass:** no gate is left open; provisional entries are listed as such; the reviewer has accepted the version.
- **Status:** PROVEN on CA3 for morphology and connectivity.
- **Gap:** the tester has no functional or electrophysiology metrics yet. The Intro circuits are all functional (see step 8), so the tester needs a functional block or a separate scorer.
- **v2: functional-only profile for stamp and designed circuits** [c02 F9, c03 G4]:
  - `step3/profile_<id>.json` has an empty or analogy-only `literature[]` (each with `verified` and `used_for`), plus `parameters` with their verification status (source read, or simulator matched).
  - Functional gates live in the assumptions file `tester` blocks, which point to the shared scorer and the criterion ids in `criteria.json`.
  - The step 3 pass is then: every gate has a scorer criterion.
  - Examples: `c01_xor/step3/`, `c02_reichardt/step3/`, `c03_barlow_levick/step3/`.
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
- **v2 NES facts to apply** (NES master dee7ee406, read in source and confirmed by sims) [c02 F4, c03 G7]:
  - **Per-pair merge.** NES merges abstracted receptors per (source, target, neurotransmitter). The onset delay is the **median** of the merged receptors, and the summed conductance is capped at g_peak per pair (`Neuron.cpp:84-104, 150-157`; `LIFCNeuron.cpp:396-403`). Two delays on one pair become one, so give each delayed pathway its own source neuron.
  - Each receptor keeps its own reversal potential (`Neuron.cpp:58`), so E_GABA is set per receptor.
  - LIFC cells record `Vm_mV` per step through `GetRecording()`. It is cheap: a 25-trial Vm sim took 8 s.
  - NES has no axial coupling between compartments, so cable or dendritic-Vm model classes are BLOCKED in NES (see 5c).
- **Cell parameters can be design values** [c02 F5]. List which neuron parameters biology fixes (step 2) and which are design values. In timing circuits, τm (R·C) sets the coincidence window and is a design value.
- **Read-back** [c02 F14]. "Read every value back" means GetConnectome after load, or an equivalent check named in PREREG, for example forced-input timing plus first-spike agreement with the offline model within 0.1 ms.
- **Dale's law** [c03 G8]. When an Atlas arm changes sign, build it through an inhibitory relay neuron, and include the relay's latency in the delay budget.
- **Status:** PROVEN.
  - Pong hand-wired controller.
  - The pendulum NES build: 222 LIFC neurons and 1,998 receptors from a formula.
  - BEC XOR examples.

### 5c. When NES lacks the model class: a standalone validated model (new in v2)

- **Source:** #03 strict cable (`c03_barlow_levick/cable/`), in tasks tmxknn6yv5k, tmxknnyavx5 and tmxkv2c03cable.
- **Procedure:**
  1. Write the solver.
  2. Validate it against analytic solutions, as gates written before the runs.
  3. Cross-check it against a reference simulator, for example NEURON (cable: 5 analytic gates, NEURON within 0.9 % of peak).
  4. Then preregister and score exactly as for NES builds, with the same scorer conventions.
- **Hybrid route to NES:** run the network in NES and only the cell NES cannot represent in the external model, coupled by spike events. Record what NES would need for the cell to move inside it.
- **Status:** PROVEN once (#03 strict v2 PASS, 19/19 gates).

## Step 6. Grow or build, then check against the profile

- **Tools:**
  - **Parallel runs:** nesfarm (`RN/multi_instance/nesfarm.py`; config `~/.config/nesfarm.json`). Pin each instance with `taskset`. Check machine load first, and stop idle instances, which burn about 1.4 cores each.
  - **Morphology and connectivity:** `RT/realism_tester.py --step1` (the tester on main). Conductance gates such as B-05 (`g_in.pyramidal.from.interneuron`) need the saved NES model (`--format nes --cell-types <Netmorph folder>`); Netmorph-folder gates need the Netmorph folder.
  - **Labels:** `RN/bars.py`.
  - **Memory feasibility:** `RN/scale_a/capacity.py`.
- **Procedure:**
  1. Run at least 3 seeds.
  2. Confirm each growth finished from its files (`.synapses`, `.neurons`, report), not from the return code. nesfarm reported "0 failed" while 6 batches were incomplete (Dec 8).
  3. Run the tester and record PASS, FAIL or REPORT for each entry.
- **Pass:** every gate passes on every seed (or on the declared k of n), with the tester output archived.

### v2 run infrastructure (all circuits)

- **Own simulator stack** [c02 F2]. Start your own NES + API instance from a named build, on your own ports and pinned cores. Examples: `c03_barlow_levick/inst_c03.sh` and `c01_xor/inst_x.sh`. Never use or stop another user's instance or processes. Avoid the ports reserved by others (7999–8001 and 8790 on this machine). Record the build commit in PREREG.
- **NES started and stopped by a trap** [c02 F11, c03 G5]. Every batch script that uses an instance starts it itself, and stops it as its last action with `trap '<inst> stop' EXIT`, unless the next job is already queued. An NES that has loaded a sim idles at about 1 core: c02 lost 6.06 core-h this way, and c03 lost none with the trap. Log any idle core-h as a cost row.
- **Machine etiquette:** at most 8 cores per job unless the brief says otherwise; BLAS/OMP threads = 1; `nice`. Register any job longer than about 5 min with the orchestrator's job runner, and end the turn while it runs.
- **Follow-ups: check for yourself that a job has ended.** A notification or exit code is not proof. Check:
  - the log's end marker (for example `ALL DONE` or `end <timestamp>`);
  - that the processes are gone;
  - that every expected output file exists.

  Then score. nesfarm once reported "0 failed" while 6 batches were incomplete (Dec 8).
- **One Netmorph growth at a time per NES instance** (2.0.2; `PROTOCOL_ADDENDUM_2.0.2_sequential_growth.md`). On stack a4, 3 growths at once on one NES did not repeat (0/3 seeds; R1A4), while growths one at a time were byte-identical (3/3, and 2/2 in the SEQ check). Launchers use `D15/a4_stack/growth_order.py`. Concurrent growth is opt-in only (`--concurrent-growth` or `BGX_GROWTH_ORDER=concurrent`); it logs a NONDETERMINISTIC warning and tags its saved items `nondeterministic`. Separate instances may still run in parallel.
- **Only stop processes you started**, by their own pid or the instance's pid file. Check the pid's cwd before killing (`inst_c03.sh stop`).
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
- **v2: stand-in for stamp circuits** [c02 step-7 note, c03 G10]:
  - Copy the simulator's update rules into a Python stand-in: neuron update, reset, refractory period, receptor kernel, per-pair merge and cap.
  - Validate it with one smoke sim against a threshold stated in PREREG, for example ≥ 90 % per-trial count agreement.
  - Then design entirely offline.
  - **Score the stand-in's predicted outcome with the same scorer and criteria before the first sim.** After the runs, report verdict agreement per criterion. c02 agreed with NES on 98.6 % of trials, and c03 matched all 30 criterion verdicts.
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
- **v2 test design:**
  - **Build variants side by side** [c02 F12]. For stamp circuits, put the design, the mirror, every null and every held-out variant in one network per seed, driven by the same inputs. One sim then scores all of them under identical stimuli (c02: 4 sims instead of 18).
  - **Non-additivity needs a nonzero baseline** [c02 F7]. If a criterion compares with a linear sum of spike counts, the single-arm responses must be above zero (background drive or weakly firing arms). Otherwise the linear prediction is 0 and the test is trivial.
- **NES traps:**
  - **Fatigue cap:** LIFC `FatigueThreshold` (300 in our models) silences cells under sustained driving. Space trials or declare the value.
  - **Forced volleys:** NES updates neurons in index order, so STDP in a same-step volley learns only low→high index pairs.
  - **STDP:** NES STDP only potentiates.
  - **API timeout:** set `Timeout_ms` to 600000 in API.cfg for long loads.
  - **dt** [c02 F8]: the integration step must be no coarser than the timing resolution being scored.
  - **Forced inputs** [c02 F8]: SetSpecificAPTimes events are applied only outside the source's refractory period. Forced trains with intervals under 2 ms lose spikes; use a dead time of 3 ms or more, or several source cells.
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

One CSV per circuit, `COST_LOG.csv` in the circuit folder [c02 F15; v1 said `COST_LOG_<id>.csv`], with one row per job. Append rows; never edit them. Notes contain no commas (18 fields per row).

```
date,circuit,step,job_id,kind,n_growths,n_sims,n_cells,wall_h,core_h,agent_model,usage_5h_start_pct,usage_5h_end_pct,tokens_in,tokens_out,outcome,prereg,notes
2026-12-12,01,6,x01_build_s1,sim,0,8,7,0.05,0.1,sonnet,12,13,,,PASS,PREREG_8.md,
```

- **kind:** growth, sim, offline, literature or review.
- **wall_h:** elapsed time of the job, excluding time spent waiting on a human.
- **core_h:** from `/proc` or `ps` (NES and API CPU time). Idle instances count.
- **usage_5h_*:** the 5-hour usage % from the status line. This is the number John budgets by. Tokens are optional, if the harness reports them.
  - **v2** [c02 F1, c03 G6]: the usage % is not visible to workers. Write `n/a` unless the orchestrator supplies it in the brief. The orchestrator enforces the 90 % stop rule.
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
  - Any Atlas circuit other than #17. (v2: superseded. #01–#03 have been piloted; #03 has a strict cable PASS.)
  - Any cost comparison with the optimization method on the same circuit.

## Changelog

- **v2.0.2 (2026-12-30).** Step 6: one Netmorph growth at a time per NES instance is the default; concurrent growth is opt-in and tagged nondeterministic. Evidence: R1A4 (concurrent 0/3, sequential 3/3 identical) and the SEQ check (2/2). Details and tools are in `PROTOCOL_ADDENDUM_2.0.2_sequential_growth.md`. No other method change.
- **v2.0.1 (2026-12-15).** Steps 2, 3 and 6 point to the realism tester on main (`RT/` = `src/components/realism_tester`), found through `REALISM_TESTER_DIR` or `RN/rt_dir.py`, per Randal's Dec 15 reply (A1). No method change.
- **v2.0 (2026-12-13).**
  - **Added:**
    - Step 0: duplicate check; two-stage preregistration with the offline feasibility check (G1) before freezing; dev seed; held-out rule (G2); pooled vs per-seed scope for every gate (G3); pinned scorer.
    - Step 1: falsifier checked offline; Feasibility section.
    - Step 2: rule for designed rung-1 circuits.
    - Step 3: functional-only profile.
    - Step 5b: NES facts; design-value cell parameters; read-back; Dale relay.
    - New step 5c: standalone validated model when NES lacks the model class.
    - Step 6: own stack; trap stop; machine etiquette; check for yourself that a job has ended; stop only your own processes.
    - Step 7: stand-in plus predicted scorecard.
    - Step 8: side-by-side variants; nonzero baseline; dt and forced-input traps.
    - Cost log: file name `COST_LOG.csv`; usage % logged as n/a.
  - **Sources:** c02 F1–F16 and c03 G1–G10; c03 strict cable v1 (FAIL on held-out C3) and v2 (PASS).
  - **Not yet folded in:** c01 XOR feedback (no file yet). It goes into v2.1.
- **v0.1 (2026-12-11).** First version. Kept as `PROTOCOL_v1.md`.

