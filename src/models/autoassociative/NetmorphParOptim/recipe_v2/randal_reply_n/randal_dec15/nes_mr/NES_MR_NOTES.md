# John's BrainGenix-NES changes not in upstream master: MR-ready notes

Prepared 2026-12-15 for Randal's Dec 15 reply, item A2. **No MRs have been opened and nothing has been pushed.** Each branch below already exists on `origin` (pushed earlier); an MR only needs to be opened from it, after a rebase where noted.

Base checked against: NES `origin/master` **ba758ff6a** ("Merge branch 'rkoene-20261215-netmorph-delay-units'"). "Applies" means `git merge-tree --write-tree origin/master <branch>` gave no conflict. Update 2026-12-17 (task E): each of #1–#4 is now a **local** branch off ba758ff6a, built and tested against master. #5 is rebased onto master. See **Evidence (task E)** below. Still local only: nothing pushed, no MR opened.

Already upstream, so no MR is needed:
- `nes-receptor-strength` 0ce673cf3 (optional Neurotransmitter argument on the pair-strength routes): merged as ed5973c8f.
- `fix/vsda-dangling-shapeptr`, `bugfix/71-igneous-silent-failure`, `bugfix/mesh-output-world-writable`: in master.
- The NetMorph line-379 fix (NetmorphCMake `fix-synapse-fraction-tx-over-PQ` 5eee0c2): in NetmorphCMake main. Master's submodule 4797b7b contains it.

---

## 1. Netmorph→NES conversion: build dendrite and axon compartments once each

- **Branch:** `nes-conversion-neurite-fix` (1 commit, **59d5b5d76**), on origin.
- **Applies to master:** yes, cleanly (1 file, +12/−1, `Source/Core/Netmorph/NetmorphManagerThread.cpp`).
- **Still needed:** yes. Verified 2026-12-15 on a master (ba758ff6a) grow: in the A2 smoke model `a2smoke-grow-20261215-111650`, all 35/35 neurons have dendrite and axon compartment lists of identical length (506,678 neurite compartments, twice the real geometry).

**Suggested MR title:** Netmorph→NES conversion: build each neurite once, keep axon/dendrite labels

**Description:**
> `NeuriteBuild` leaves `fibre_tree_op::do_dendrites` and `do_axons` at their default `true`. So `neuron::tree_op()` visits every neurite in both the dendrite pass and the axon pass. Every cylinder and compartment is stored twice, once in `DendriteCompartmentIDs` and once in `AxonCompartmentIDs`. The second (axon) pass also overwrites `fs->cache.i`, so every receptor references the "axon" copy for both source and destination.
>
> Effects: saved models carry twice the geometry and lose the axon/dendrite label of every segment. Tools reading NES models (for example the realism tester's NES adapter) have to de-duplicate and then infer labels from synapse roles.
>
> Fix: in the `NeuriteBuild` constructor, set `do_dendrites = !_IsAxon; do_axons = _IsAxon;`. This is the same pattern Netmorph uses in `Neurites2Obj` / `add_neuron_neurites()`.
>
> Testing: on s66666/s77777 growths the de-duplicated geometry and the recovered labels matched NetMorph's own output exactly. Expected after this MR: about half the compartments and cylinders per converted model, each neuron with distinct dendrite and axon lists, and spikes and connectivity unchanged. Receptors keep the same pre/post cells; only the compartment IDs they point to change.
>
> Compatibility: models saved before this change still load. Their compartment lists simply stay duplicated.

---

## 2. ModelSave: save edited LIFC receptor weights

- **Branch:** `fix/modelsave-edited-weights` (2 commits: **1f2f2b3cf** fix, **b42e137cf** tests), on origin.
- **Applies to master:** yes, cleanly (`Simulation.cpp` +37/−1; new `ModelSave.test.cpp` and a line in `Source/Core/CMakeLists.txt`'s `UNITTEST_SOURCES`).
- **Still needed:** yes. Master has no equivalent; it still writes `LIFCReceptorBase` without runtime weights and does not clear `LIFCReceptorDataVec` on load.

**Suggested MR title:** ModelSave keeps LIFC receptor weights changed after the build

**Description:**
> `SetPrePostStrength` and related routes change only `LIFCReceptorData::weight`. The LIFC saver writes the `LIFCReceptorBase` structs, so `ModelSave` followed by `ModelLoad` silently returns the original weights. This matters for any workflow that tunes weights and then saves, for example the xor_lifcnm "tuned model" step.
>
> Fix: while saving, for every receptor group whose runtime weight differs from the aggregate of its base weights, write the runtime weight into a copy of each base struct. Unedited groups keep their individual per-receptor weights, and the file format is unchanged. `LoadModel` also clears `LIFCReceptorDataVec`, so no stale abstractions point at freed receptors.
>
> Tests: `ModelSave.test.cpp` does a save/load round trip of edited and unedited groups.

---

## 3. GetSpikeTimes: optional time window and neuron subset

- **Branch:** `feature/windowed-getspiketimes` (2 commits: **9a8bdfb92** feature, **5d91103a1** tests), on origin.
- **Applies to master:** yes, cleanly (7 files, +166/−9).
- **Still needed:** yes. Master's `Simulation/GetSpikeTimes` has no `SinceTime_ms` / `NeuronIDs`.

**Suggested MR title:** Simulation/GetSpikeTimes: optional SinceTime_ms and NeuronIDs

**Description:**
> Closed-loop and long runs poll spike times repeatedly. Without a window, every call returns the whole history of every neuron. This adds two optional request fields:
> - `SinceTime_ms`: return only spikes at or after that time.
> - `NeuronIDs`: return only those neurons.
>
> Without either field, the response is byte-for-byte the same as before. Invalid neuron IDs return `BGStatusInvalidParametersPassed`, as in the other NeuronIDs handlers.
>
> Tests: `SimulationSpikeTimes.test.cpp`.
>
> Client: a matching optional-argument change in PythonClient `GetSpikeTimes` is needed to use it. The route name is unchanged, so `_KNOWN_ROUTES` is unaffected.

---

## 4. g_norm: cap the spike lookback per kernel (performance)

- **Branch:** `perf/gnorm-lookback` (**54f0a65fb**, stacked on #3), on origin.
- **Applies to master:** yes, cleanly. Open it after #3, or rebase it onto master alone (it does not depend on #3's code).
- **Still needed:** yes. Master's `g_norm` (Receptor.cpp:20-30) still has the 1000 ms `spike_dt_delta` walk.
- **Not bit-identical**, so the reviewers should decide whether to accept it.

**Suggested MR title:** g_norm: cap spike lookback at 12 time constants per kernel

**Description:**
> `g_norm` walks the whole spike history of a train until `spike_dt > 1000 ms` and the contribution is small. A 3 ms AMPA receptor therefore scans about 1 s of presynaptic spikes at every evaluation. This lowers `spike_dt_delta` per call to `min(spike_dt_delta, max(12 * max(tau_rise, tau_decay), 10 ms))`. The per-spike "contribution < history_delta × norm" test is unchanged. Kernels with 12τ > 1000 ms (sAHP 300 ms, ADP 200 ms) are not affected.
>
> Error bound: a spike older than the cap contributes below e^−12 = 6.1e−6 of its peak. A 1 kHz train drops at most (τ + 0.5) × 6.1e−6 / norm, which is 3.7e−5 of one spike peak for a 0.5/3 ms AMPA kernel.
>
> Effect on results: on the double-pendulum network (3,294 neurons, 700 control ticks), 5 of 290,430 output spikes moved by 1 ms (threshold ties).
>
> Tests: `ReceptorGNorm.test.cpp` compares against a full-sum reference, and the slow kernels against the old cutoff. On master it can join `UNITTEST_SOURCES` (the test target was disabled when the branch was written).

---

## 5. Unit-test and coverage series (dev_frame NT-1 … NT-24, P0-3/P0-4)

- **Branches:** `origin/testing/coverage` (integration, 22 commits ahead of master), built from `feature/p0-3-unit-test-triage`, `feature/p0-4-land-unit-tests`, `feature/nt-1-coverage-tooling`, `feature/nt-3-…`, `nt-5`, `nt-10`, `nt-11`, `nt-13`, `nt-14`, `nt-24`. All are on origin.
- **Applies to master:** **no, it conflicts** in `Source/Core/CMakeLists.txt` (master added 2 test files to `UNITTEST_SOURCES`). Correction (task E): master's unit-test target is **still commented out** on ba758ff6a, so the P0-3 "enable the unit-test target" commit is still needed. It is not superseded.
- **Action before an MR:** rebase onto master. Keep master's `UNITTEST_SOURCES` and add the series' new test files, the `NES_COVERAGE` option / `Tools/Coverage.sh` / `gcovr.cfg`, and the NT-24 per-test 60 s ctest timeout. Drop the duplicate P0-3 enable. Then build and run ctest. The `agent notes/*.md` session files should probably be dropped from the MR.

**Suggested MR title:** NES unit-test coverage: route, simulation-core, geometry and VSDA tests, coverage tooling

**Description (after rebase):**
> Adds unit tests for the RPC dispatch and HandlerData (NT-10), the model and geometry routes (NT-11), the Simulation core API (NT-5), geometry and distributions (NT-3), the VSDA EM data layer (NT-13) and pipeline (NT-14). It also adds an optional `NES_COVERAGE` build with `Tools/Coverage.sh` and `gcovr.cfg` (NT-1), and a 60 s per-test ctest timeout so a hung socket test fails instead of blocking (NT-24). Known open bugs are pinned with a `known_bug` label rather than failing the suite (#72 host binding, #137, #143/#138; #144 test disabled).

---

## 6. (Experimental, ask first) Short-term synaptic depression for LIFC

- **Branch:** `nes-std-local` (**9613ef5df**, on top of 0ce673cf3, which is now upstream). Lives in the separate repo `wt/nes-receptor-strength-repo`; there is also an `origin/nes-std-local`.
- **Applies to master:** yes, cleanly.
- **Status:** research code from the 2026-11-25 STD experiments. Off by default and bit-identical when off (V0 512/512, P2 BASE 247/247). It adds a route, so the PythonClient `_KNOWN_ROUTES` set needs the new route too.
- **Recommendation:** don't open it as a normal MR. Offer it to Randal as a proposal, since NES currently has no STP (`SynTrQuantalRelease` is unused by LIFC) and he may prefer a different design.

**Suggested MR title (if wanted):** LIFC: optional Tsodyks–Markram short-term depression (default off)

> Stores one release factor per presynaptic spike, aligned with `TAct_ms` and set in `LIFCNeuron::spike`. Each spike's kernel in `LIFCReceptorData::Update_Conductance` is weighted by that factor. With the switch off, the old code path runs unchanged (bit-identical).

---

## Evidence (task E, 2026-12-17): local branches, builds, tests

Everything below is **local only**: nothing was pushed, and no MR was opened. Each branch has its own worktree under `~/BrainGenix/wt/mr/`. All were built Release with `Tools/Build.sh 8` on cores 16–23. Scripts, logs and results are in `~/cos/netmorph_work/randal_dec15/mr_e/`; the scripts, the per-build results JSON and these notes are also committed locally in BEC `wt/bec-autoassoc`, branch `autoassoc-prep-2026-12-15`, under `src/models/autoassociative/NetmorphParOptim/recipe_v2/randal_reply_n/randal_dec15/nes_mr/` (logs not committed).

| branch (local, off ba758ff6a) | commits | build | bug on master | fixed on branch | verdict |
|---|---|---|---|---|---|
| `mr/neurite-fix` | 14ec19495 (cherry-pick of 59d5b5d76) | OK 374 s | yes | yes | **PASS** |
| `mr/modelsave-weights` | 0e78ade82, 6b1e61f5b | OK 404 s | yes | yes (incl. STDP) | **PASS** |
| `mr/windowed-getspiketimes` | 66f086f17, 3a1b087d7 | OK 411 s | yes | yes | **PASS** |
| `mr/gnorm-lookback` | 722198e1d (rebased onto master alone, without #3) | OK 335 s | yes (slow) | 2.4× faster; not bit-identical | **PASS, with caveat** |
| `mr/coverage` | 18 commits, ending 969922ce0 | OK | n/a | `ctest -LE known_bug` 521/521 | **PASS after the test update** |
| `mr/integration-check` | coverage + the 4 changes, cfba62ec5 | OK | n/a | `ctest -LE known_bug` 536/536 | **PASS** |

**How it was tested.** `tests_mr.py` ran the same script on master's binary (wt/nes-master-a2) and on each branch's binary. Each ran on its own instance: ports 8750–8754, NES on cores 16–23, default storage `/var/lib/BrainGenix/NES`, with John's own login (the API log shows `Login by user 'johnjose'`). Each test grows Randal's XOR reservoir (35 cells; 4,556 receptors in 579 groups).
- **T1:** parse the saved model, then a fixed 300 ms stimulus.
- **T2:** R0's check (iii), extended to STDP.
- **T3:** a windowed spike-time query.
- **T4:** one source at 200 Hz for 10 s onto 40 stamped AMPA targets (0.5/3 ms).

Results files: `mr_e/runs/<label>_*.json`.

**#1 neurite fix (T1).**
- Master: all 35/35 neurons have dendrite and axon lists of equal length (253,339 each). The file holds 506,713 compartments (59.4 MB). Every receptor's destination is in an *axon* list (dst in dendrite list: 0.0).
- Branch: dendrites 174,460 and axons 78,879, no neuron with equal lists, no overlap. The file holds 253,374 compartments (30.0 MB). Every receptor destination is in a dendrite list (1.0) and every source in an axon list (1.0).
- Nothing else changes: connectivity per (pre, post, type) with receptor counts is identical (sha c51965364e74d972 on all builds), and the 300 ms stimulus spikes are identical to master.

**#2 ModelSave (T2).** GABA was set to weight 1 (`BatchSetPrePostStrength`, NT='GABA', 104 groups). Then 10 pre→post pairings (pair 0→1, +5 ms, STDP on) potentiated that AMPA pair from 0.2 to 0.29597. Then ModelSave, then ModelLoad into a new simulation.
- Master: file W = 0.2 on all receptors. After reload, GABA = 0.2 and the pair = 0.2. Both edited and learned weights are lost, which reproduces R0 (iii).
- Branch: file GABA W = 1.0 and the pair 0.2960. After reload, GABA = 1.0 and the pair = 0.29597 (equal to the live value to about 1e-7). Another AMPA pair that STDP moved during the pairings (0.2016) was also kept. Unedited groups stay 0.2.
- **STDP-learned weights survive a save on the branch; on master they do not.** So encode → save → recall works with this MR. Without it, the autoassoc plan needs the patched model copy (the R0 workaround).

**#3 windowed GetSpikeTimes (T3).** Query: `SinceTime_ms` = 100 and `NeuronIDs` = [0, 1, 2].
- Master: ignores both fields and returns all 35 neurons / 18 spikes (the same as the full query). An invalid ID (10^6) returns status 0.
- Branch: returns 3 neurons / 6 spikes, exactly the full history filtered by hand. The invalid ID gives status 2. With no fields, the response equals the full response.

**#4 g_norm lookback (T4).** RunFor wall time for 10 s of model time:
- master 34.9 s (during the builds), then 30.2 and 33.7 s run alone;
- branch 13.5 s (during the builds), then 13.0 and 12.8 s run alone;
- that is about **2.4× faster**.

Spike counts are identical (6,776 target spikes, the same count per neuron). The output is **not bit-identical**: 440 of 8,776 spike times moved, all in 7 of the 41 neurons (targets near threshold under phase-locked 200 Hz input). The shifts are 0.1–1 ms, or 3–5 ms, i.e. about one input period. This deviation is larger than the double-pendulum figure in the commit message (5 of 290,430), because the test sits on purpose at the firing threshold. Both builds are deterministic: their repeat runs reproduce their own spikes exactly. Reviewers should decide whether to accept it. T1–T3 on this branch match master.

**Unit tests of #2–#4** (in `mr/integration-check`, where the test target is enabled): ModelSaveTest 3/3, SimulationSpikeTimesTest 6/6 and GNormTest 6/6 pass. #1 has no unit test.

**#5 coverage rebase (`mr/coverage`).** The series was cherry-picked linearly onto ba758ff6a, including `feature/nt-14-…` (3 commits) and `feature/nt-24-ctest-timeout`, which were not yet in `origin/testing/coverage`.
- One conflict, in `Source/Core/CMakeLists.txt` (P0-4): kept master's 2 new tests (`SimulationReceptorStrength`, `SimulationNetmorphReceptor`) and dropped the stale `AMPAReceptor.test.cpp`, as P0-4 did.
- P0-3 (enable the test target) kept, since master still has the target commented out.
- Dropped: the agent-note-only commits (P0-4, NT-3) and the series' 3 new `agent notes/*.md` files (master's own notes stay).
- The first ctest (−j8) showed 66 failures out of 592: 62 `known_bug` tests (failing by design) plus 4 real failures, all caused by changes on master since dee7ee406:
  - `RPCManagerTest.BuiltInRoutesAnswerOverLoopback` and `UnknownRpcRouteIsAnRpcError`: since a33e08732 the server serves only after `RPCManager::Start()`, so the fixture timed out;
  - `ModelGenericRouteTest.ValidRequestIsJournaledUnderItsRegisteredRouteName`: since a33e08732, Get*/List* routes are not journaled (`PatchClampADCGetRecordedData`);
  - `HandlerDataTest.AnonymousRequestKeepsExistingOwner` (SEGFAULT): since e1ecdb031 an anonymous change of an owned simulation is refused and `Sim()` is null.
- Fixed in one new commit **969922ce0** "Update 4 tests for master's request-handling changes". It changes tests only: the fixture calls `Start()`, read-only routes expect no journal entry, and the owner test is split into a read case and a refused-change case.
- After it: `ctest -LE known_bug` **521/521 pass**. The full ctest has 62 failures, all `known_bug` (73 labelled, 1 disabled). Unchanged from the series' intent.

**Merge order and conflicts:** #1–#4 each apply to master on their own. Stacked together (`mr/integration-check`), #2 and #3 conflict trivially: both add `#include` lines in `Simulation.cpp`, and both add a line to `UNITTEST_SOURCES`. Whichever merges second needs a one-line rebase.

## Before opening any of these

1. ~~Merge #1–#4 on master and build~~: done locally in task E (see Evidence).
2. ~~Rebase #5~~: done locally as `mr/coverage` (see Evidence). To open the MRs, push the local `mr/*` branches (or force-update the origin branches) only once John approves.
3. MR order: #1 and #2 (bug fixes) first, then #3, then #4 (performance; reviewers decide on non-identical output). #5 separately; #6 only if Randal wants it.
