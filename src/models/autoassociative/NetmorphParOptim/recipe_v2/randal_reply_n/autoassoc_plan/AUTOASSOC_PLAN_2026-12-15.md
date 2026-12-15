# Autoassociative example: plan and profile rewrites (2026-12-15)

Draft by John's AI for John. Not sent, not pushed. Answers Randal's Dec 15 reply, sections B and C (`randal_dec15/RANDAL_REPLY_2026-12-15.txt`). No NES was run for this plan.

Offline work done for this plan (all in `autoassoc_plan/`):
- `dscan_ip_h.py`: Int→Pyr contacts against D_IP on the three H growths (logs `dscan_H*.log`).
- an excitatory-load table from engram_j's grown Pyr→Pyr matrices (`G_H*.npy`);
- `meanfield.py`: the mean-field multi-memory table;
- reads of the NES source at dee7ee406: the receptor cap, STDP and the conversion weight.

Labels: **M** = measured, **E** = estimated. **[Randal, provisional]** = approved by Randal on Dec 15. **[John's proposal, not approved]** = everything new here.

What Randal approved on Dec 15, all provisional:
- the B-05 band;
- COMP-09 in its new form (structure first);
- GEN-04's minimum engram, K/N ≥ 0.10 (13 of 128 cells).

Everything else in this plan is John's proposal until Randal answers.

## 0. Where we start

**Recipe.** The current recipe is H (`combo_h`):
- 128 pyramids and 18 interneurons, R200/T50, 22 days;
- pyramidal tuft B_inf 10.5 and interneuron dendrite B_inf 5.5;
- D_synmax: PP 0.017, PI 0.03, IP 0.15, II 0.03.

It passes 6 of 7 static gates on 3 seeds. B-05 fails.

**Inhibition is about 2.5× too low (M).**
- Mean Int→Pyr contacts per pyramid: 45.4 (p 0.786 × 3.21 contacts per pair × 18 interneurons).
- Each GABA contact is 0.16 nS: 10 receptors × 80 pS × weight 0.2. NES conversion hard-codes `C.Weight = 0.2` for every receptor (`NetmorphManagerThread.cpp:457`).
- So inhibition is about 7.3 nS per pyramid, against the 84–140 nS gate.

**No memory passes (M, offline, engram_j).**
- On the grown H networks, no memory reaches the 13-cell minimum.
- One memory per network is possible only with stronger pairs (COMP-06 ×2) or p of about 0.24.
- A second memory is always recruited into the first one's dense core.
- G_needed is 16 nS (19 nS for all members). It was measured at build-strength GABA on V2T140.

**Other limits.**
- H1–H3 have no saved NES model, so every NES step starts with regrowth on the new stack.
- Prerequisites, handled by the other two workers and not touched here:
  - the tester on BEC main;
  - NES and API at current master, with the delay fix (`rkoene-20261215-netmorph-delay-units`);
  - John's own login, with default storage under `/var/lib/BrainGenix/NES`. No `Output_BasePath` rewrite in any instance script.

---

## 1. COMP-09 rewritten in Randal's form, together with B-05 and CAP-03

### 1.1 Entry text for STEP1 v4 (replaces the v3 COMP-09)

> **COMP-09: inhibition per pyramidal cell reached through structure first** [rule: Randal, Dec 15, provisional; values: John's proposal]
> - **Principle.** PeakConductance is set at conversion from the grown synapses (receptor count × conductance per receptor) and is not changed afterwards.
> - **Weights.** After conversion, function is adjusted only through weights (0–1; 1 = maximum after early LTP). CAP-02 holds.
> - **The B-05 gate is reached in this order:**
>   1. **GABA weights set to 1** on all Int→Pyr (and Int→Int) receptor groups after conversion. Per contact: 10 × 80 pS × 1 = 0.8 nS, which is the B-09 tissue reference and inside the 0.2–2 nS platform-paper range (Table 2).
>   2. **More Int→Pyr contacts through growth.** Raise Int→Pyr D_synmax so that the mean number of contacts per connected Int→Pyr pair stays inside A-09's 2–12. Recipe value: **D_IP 0.40** (John's proposal; see 1.2).
>   3. **Only if steps 1 and 2 cannot reach the needed function:**
>      - make a declared profile change, with its reason: a new range for the per-contact GABA conductance (B-09), with the reason "18 interneurons in a 146-cell patch, so fewer converging interneurons per pyramid than in tissue";
>      - then set the conductance inside that range as a declared compensation.
>
>     A structure-derived value changed in a model-file copy without this declaration is not allowed.
> - **Withdrawn:** v3's PeakConductance ×15.4 in a model-file copy (2.47 nS per contact at weight 0.2).

### 1.2 What steps 1 and 2 give (E, offline candidate scan on H1–H3; M for the grown D_IP 0.15 row)

The D_IP 0.15 row reproduces the grown networks: 46.6 / 46.6 / 43.9 contacts per pyramid, against the tester's 46.3 / 46.3 / 43.7. That is the loader cross-check.

All B-05 values are at weight 1 (0.8 nS per contact).

| D_IP | contacts per pyramid, mean (H1/H2/H3) | B-05 mean nS | B-05 p10 nS | Int→Pyr p | contacts per pair, mean (A-09 2–12) | pairs above 12 contacts | pyramids ≥ 84 nS |
|---|---|---|---|---|---|---|---|
| 0.15 (grown) | 47 / 47 / 44 | 35–37 | 13–14 | 0.79 | 3.1–3.3 | 0–1 % | 2–5 % |
| 0.30 | 93 / 92 / 89 | 71–75 | 25–30 | 0.90–0.91 | 5.5–5.7 | 7–9 % | 31–38 % |
| 0.35 | 109 / 108 / 104 | 83–87 (H3 below 84) | 32–36 | 0.92–0.93 | 6.3–6.6 | 11–12 % | 45–46 % |
| **0.40** | **125 / 123 / 118** | **95–100** | **34–42** | **0.94** | **7.0–7.4** | **15–17 %** | **52–55 %** |
| 0.45 | 141 / 140 / 133 | 107–112 (reference 112) | 40–46 | 0.94–0.95 | 7.8–8.3 | 19–21 % | 61–62 % |
| 0.50 | 157 / 156 / 149 | 119–125 | 45–53 | 0.95–0.96 | 8.7–9.1 | 23–25 % | 68–70 % |

**Weight 1 alone is not enough.** The H recipe gives only 35–37 nS. Randal's 18 × 6 × 0.8 ≈ 86 nS assumes every interneuron contacts every pyramid. The grown p is 0.79, which rises to 0.94 at D_IP 0.40.

**Recommendation: D_IP 0.40** [John's proposal, not approved]. It is the smallest value that puts the B-05 mean inside 84–140 nS on all 3 seeds with some margin. D_IP 0.45 is the fallback; it sits at the 112 nS reference.

Three things Randal should see with it:
- **D_IP 0.40 is above the old team maximum of 0.15** that inhib_count respected (Dec 8). His Dec 15 reply points to the D_synmax knob within A-09's 2–12. We read that as permission to go above 0.15, as long as the per-pair mean stays inside 2–12. Ask him to confirm.
- **The A-09 mean stays inside 2–12, but the tail does not:** at D_IP 0.40, 15–17 % of connected pairs have more than 12 contacts (p90 is 15). We will report the tail, since A-09 is a report entry.
- **The p10 stays low:** 34–42 nS, about 0.35 of the mean. B-05 gates the mean and reports the p10, so this passes. But half of the pyramids stay below 84 nS, and those cells are the ones most at risk of runaway (see 1.4).

Why the scan is only an estimate: it counts synapse candidates from the grown geometry at a larger D_synmax. Lowering D_synmax was predictable to about 2 % (LEARNINGS, Nov 15). Raising it is an extrapolation, and the same seed can grow a slightly different arbor (Nov 18). Growth run R1 checks it.

### 1.3 How weight 1 changes the dynamics (M, NES source)

NES computes each receptor group's conductance as `g = min(g_peak_sum, w · g_peak_sum · Σ kernels)` (`Neuron.cpp:155`), and receptors are merged per pre→post pair.

At w = 0.2, up to 5 overlapping GABA events can add up. **At w = 1, one spike already reaches the cap.** So an interneuron burst gives no more inhibition per pair than a single spike: summation inside the 10 ms decay is removed. That resembles strong short-term depression, but it is a side effect of the cap, not a declared mechanism.

Randal should know this when he approves "weights up to 1". The stop test in R2 measures whether the event still ends. If it does not, weights between 0.2 and 1 combined with a higher D_IP are the next option, still structural. For example, w 0.5 needs about 2× the contacts: D_IP of about 0.7, with the A-09 mean of about 12 at the limit.

### 1.4 B-05 and CAP-03 together: the balance

Randal: the inhibition needed depends on the excitatory conductance in the pyramidal cells.

**The excitatory side is very uneven (M, engram_j matrices, grown, weight 1, 0.98 nS per synapse).**

| | H1 | H2 | H3 |
|---|---|---|---|
| grown excitatory input per pyramid, median / mean | 4.4 / 24.9 nS | 5.4 / 30.6 nS | 9.3 / 28.4 nS |
| p95 / p99 / max | 144 / 257 / 357 | 135 / 332 / 436 | 144 / 213 / 277 |
| cells above 49.5 nS (share of all grown excitatory g) | 18 (44 %) | 23 (51 %) | 19 (41 %) |
| cells above 100 nS (excess share) | 8 (27 %) | 11 (31 %) | 11 (20 %) |
| cells above 240 nS (excess share) | 2 (5 %) | 4 (10 %) | 1 (1 %) |

The excitation sits in a few hub cells, the "axon ball" core. Those hubs are also where every engram found offline lives, and where a second memory gets pulled into the first.

**CAP-03 value** [John's proposal, not approved]: derive it from the inhibition the cell has, at the balance of Randal's hand-built LIFtest.py.

LIFtest.py, our reading:
- 3 interneurons × 10 receptors × 80 pS × 20 "supersynapses" × weight 0.5 = 24 nS of GABA per pyramid;
- maximum AMPA per pyramid, one pattern: 7 inputs × 60 × 20 pS × 7 = 58.8 nS;
- so E_max / I = 2.45.

For H′ (B-05 mean of about 97 nS at D_IP 0.40) that gives **E_max of about 240 nS**. That is inside the 130–300 nS that the passing designs put on their members.

Rules:
- CAP-03 counts summed AMPA g_peak_sum × weight 1 over all excitatory inputs of the cell, with NMDA reported, as in CAP-01.
- One network-wide value is gated, fixed from the recipe's B-05 mean before any encoding. The per-cell E/I ratio is reported.
- Second check, in simulation: the event stops with GABA on, and no runaway happens in blank or unrelated-cue trials (R2, R5).
- If the offline memory estimate (O-2) needs more than E_max, that is a conflict for Randal, and we will not change the value quietly.

**Alternative:** a per-cell cap, E_max,i = 2.45 × I_i. That is closer to "balance per cell", but cells with low inhibition (p10 of about 35 nS) would be capped at about 86 nS, which removes 20–30 % of the grown excitation. We keep it as a report column, not the rule.

## 2. CAP-03 stop-gap: a declared balancing step [John's proposal; principle from Randal, Dec 15]

> **CAP-03b: balancing step for excess excitatory input** (declared, no explicit mechanism, like the hand-made balance in LIFtest.py; it postpones changes to the neuron class)
> - **Where it applies:** any pyramid whose grown excitatory input at weight 1 is above E_max (CAP-03).
> - **When:** after conversion and before any encoding, decided from structure alone. It never looks at memories, cues or activity.
> - **What is removed:** whole pre→post pairs, because NES merges receptors per pair, so a weight belongs to a pair. Each removed pair gets weight 0 with STDP blocked, or it is pruned.
> - **Which pairs:** the cell's excitatory input pairs in a seeded random order (seed recorded). Remove pairs until the remaining input is ≤ E_max ("never over"; the last pair removed may overshoot below).
> - **Records:** the list (pre, post, synapses, nS removed) is saved with the model and listed in the results note. The tester scores the network both as grown and after balancing; B-02 p and A-08 change slightly and both values are reported.

**Why random selection:**
- **Largest pairs first** touches the fewest pairs, but it removes the multi-synapse pairs that carry memories. That biases function in a way the data cannot explain.
- **Most distal first** has no functional meaning in NES, which has no axial coupling (Randal, B.6). It also can't act inside a pair, because NES merges per pair.
- **Memory-aware choice** is not allowed. It would be a hidden design, the COMP-01 search in disguise. If it is ever used, it must be labelled as COMP-01.
- **Uniform down-scaling** of all the cell's weights would be undone by STDP, which raises weights back up to 1. A per-cell ceiling would need the neuron-class change that this step postpones.

Sensitivity: 3 random draws per network. Report the spread in the memory estimate (O-2).

**Implementation (M, read on dee7ee406; re-check on the new master in R0):**
- STDP is additive, clamped to [0, 1] (`Neuron.cpp:188`). So **weight 0 alone is not enough**: a pre-before-post pairing raises it again. STDP must be blocked on those pairs.
- The Python client has only a global `SetSTDP(bool)`. `STDP_Method` is per receptor (`Receptor.h:105`) and comes from the model.
- The client has no per-pair delete. `DeleteResidentByID` deletes the whole simulation.
- **Preferred route:** prune through the API, if the new master has a route for it.
- **Otherwise:** prune the receptor records in a model-file copy. This step is declared, and the removal list bridges the Netmorph data and the function. In NES, pruning is equivalent to weight 0 plus no STDP, and it is cheaper, since every receptor group costs a `g_norm` scan.

## 3. Fatigue (DYN-03, DYN-04): a safety guard that must never act

> **DYN-03: spiking-fatigue guard** [role and status: Randal's rule, Dec 15; value: John's proposal]
> - **Value:** FatigueThreshold 300, FatigueRecoveryTime_ms 1000 (counter falls 1 per s, linearly), all cells. These are the NES Netmorph-build defaults.
> - **Basis:** **model protection parameter.** The mechanism has a rationale in the BrainGenix platform paper (sodium-channel availability, saturated Ca-activated K⁺ channels, pump depletion). The values 300 and 1 s have no measured basis. We know of no CA3 data showing fatigue that ends reverberation, and an effect after about 75 s at 4 Hz is too slow to matter here.
> - **Role:** a safety guard against runaway activity. It **must never act in a valid run.**
>
> **DYN-04: proof that the guard never acted** [John's proposal, not approved; replaces the v3 rule]
> - Every NES run, including encoding, gets an offline replay of the counter from the recorded spikes. Interneurons and forced cue spikes count too, since forced spikes still add to the counter.
> - **Validity rule:** no cell's replayed counter reaches the threshold at any of its spikes. This replaces v3's "≤ 200 at trial onset", which allowed a cell to reach the cap during a trial block.
> - **Planning margin:** a protocol is designed so that its replayed maximum stays ≤ 150 (half the threshold). Then one extra trial or theta block cannot reach the cap.
> - **Trial spacing:** inter-trial interval ≥ max(3 s, s_max × 1 s), as before. s_max is measured in a pilot trial.

**Flagged risk (Randal's point).** A theta-paced encoding or recall block does not fit under a 300 / 1 s guard:
- At about 8 Hz and 4–6 spikes per cycle, a member gains 30–50 counts per second. It reaches 200 in 4–7 s and 300 in 6–10 s.
- A cell shut down by the guard stays shut for seconds (1 count per second), so it misses the next theta cycle's recall or encoding.
- The Dec 4–5 STDP encoding (180–380 volleys) may already have crossed the cap. Replay it before any of it is reused.

Options for Randal (we recommend asking him rather than choosing):
1. **(a) Spaced, not theta-paced** [our default until he answers]. Encoding volleys are spaced by s_max seconds. Slow, but the guard can't act.
2. **(b) Guard set out of reach for theta protocols.** Raise FatigueThreshold for that protocol to a value the replay shows is never reached, declared as a model protection parameter with that reason.
3. **(c) Guard off (0) during encoding**, with a separate offline runaway check: the run is invalid if any pyramid fires above X Hz for more than Y s, with X and Y to be stated.

His theta/ACh answer, still pending, decides which fits.

**Restarts:** if long simulations are split into restarts (the #04 `g_norm` slowdown), the counter resets at each reload. The replay must then follow the protocol across restarts, not each simulation alone. That needs R0 to confirm whether `SaveModel` keeps the STDP weights.

## 4. Several memories

### 4.1 Order (Randal's B.5)
1. Apply COMP-09 as above (R1).
2. **Re-measure G_needed** on H′ with GABA at weight 1 (R2).
   - The 16 / 19 nS values were measured at about 7–14 nS of GABA per pyramid. With about 97 nS, and the first spike arriving at a median 3.1 ms, inhibition may now arrive in time to veto late recruits.
   - **Prediction (E):** G_needed rises by 0–30 %, to 16–25 nS. Below that range the old numbers stand; above it the designs get harder.
3. Redo the memory estimate (O-2) with the new value for P = 1, 3 and 5.

### 4.2 Mean-field preview (E, `meanfield.py`; random graph, no hubs; real estimate in O-2)

Requirement B-01: p · c · (K − 1) · G_pair ≥ G_needed. A-08 allows about 1–2.5 synapses per pair, about 1.0–2.5 nS. The grown mean is 1.71, about 1.7 nS.

| K/N (K) | cue c | p | G_pair needed at G 19 / 25 nS | synapses per pair needed | inside A-08? |
|---|---|---|---|---|---|
| 0.10 (13) | 0.75 | 0.131 (grown) | 16 / 21 | 16 / 22 | no |
| 0.10 (13) | 0.75 | 0.24 (fair b) | 8.8 / 11.6 | 9 / 12 | no |
| 0.20 (26) | 0.75 | 0.131 | 7.7 / 10.2 | 8 / 10 | no |
| 0.20 (26) | 0.75 | 0.24 | 4.2 / 5.6 | 4.3 / 5.7 | no (about 2×) |
| 0.31 (40) | 0.75 | 0.131 | 5.0 / 6.5 | 5 / 7 | no |
| 0.31 (40) | 0.75 | 0.24 | 2.7 / 3.6 | 2.8 / 3.6 | borderline |
| any | 0.50 | | × 1.5 of the 0.75 rows | | |

Interference from P random memories of size f = K/N:

| f | share of a non-member's cue inputs potentiated by the other memories, P = 1 / 3 / 5 | share of cells in at least 1 memory, P = 1 / 3 / 5 |
|---|---|---|
| 0.10 | 0 / 0.02 / 0.04 | 0.10 / 0.27 / 0.41 |
| 0.20 | 0 / 0.08 / 0.15 | 0.20 / 0.49 / 0.67 |
| 0.31 | 0 / 0.18 / 0.33 | 0.31 / 0.67 / 0.84 |

**What this says (E):**
- **Small memories hold several patterns with little crosstalk, but each needs pairs far stronger than A-08.** At K/N 0.10, P = 5 shows only 4 % crosstalk, but each pair needs 9–22 synapses.
- **Large memories fit A-08 at p of about 0.24, but crowd each other out.** At K/N 0.31, 3 memories cover two-thirds of the network.
- The mean field ignores the hubs. engram_j found real engrams of 14–40 cells only because hubs carry the drive, and it is the hubs that pull a second memory into the first one's core.

**Expected cases (E, to be replaced by O-2):**
- **P = 1:** feasible in one of two ways, each needing Randal's approval:
  - COMP-06 ×1.5–2: engram 18–26;
  - p of about 0.24 (COMP-03): engram 35–40.
  - With CAP-03b at 240 nS, the trim is small (1–4 cells per network), so P = 1 should survive.
- **P = 3:** not feasible under recruitment-based encoding on the grown graph (M: 0 of 40 second memories on every seed). Two untested ideas could change that:
  - **H-cap** [John's hypothesis]: a lower E_max (100–150 nS) removes the hub excess that pulls memories together, at the cost of the single-memory drive. O-2 tests E_max of 100, 150 and 240.
  - **Encoding with recurrent input suppressed** (the theta/ACh question): it waits for Randal's answer and is not built until then.
- **P = 5:** only at K/N of about 0.10–0.2 with pairs about 4–10× A-08. Expect not feasible without a declared profile change. We will report it as the edge case Randal asked to see.

### 4.3 O-2: the offline estimate [John's proposal, preregistered before it runs]
- **Method:** engram_j's machinery, extended to P = 1, 3 and 5 by sequential encoding: iterative recruitment (REC-05), the outcome engram (REC-02, ≥ 80 % of smallest-cue draws), and rounds counted (REC-04). After each new memory, every earlier memory is re-tested.
- **Networks:** H′1–3 as grown.
- **Arms:**
  - CAP-03b at E_max 240 / 150 / 100, with 3 random draws each;
  - COMP-06 ×1.5 and ×2;
  - fair (b) with D_PP 0.03 and 0.05;
  - for each arm, G_needed from R2 and that value + 20 %.
  - Searched fixed sets (COMP-01) are reported alongside, labelled.
- **Output:** capacity per arm and seed, engram sizes, the four checks, and the excitatory load on members against CAP-03.
- **Cost:** about 1 h, BLAS threads 1, ≤ 16 workers, nice. No NES.

### 4.4 Encode and recall tests in NES (R4, R5)

**Encoding, memory by memory** (COMP-07 and REC-05, provisional):
- Starting weights are the converted Pyr→Pyr weights; GABA is at 1 and balancing (CAP-03b) is applied.
- STDP is on for Pyr→Pyr only.
- Memory m: a forced-spike seed S_m of K0 cells (from O-2's best arm) gets V volleys per round, spaced by DYN-04 (option a above unless Randal decides otherwise). E_m = every cell that spiked.
- Rounds repeat until no cell is added that fires in ≥ 80 % of a round's volleys, with at most R rounds.
- Then the next memory, seeded from cells in no earlier E.

**Recall** (STDP off, from the saved post-encoding model):
- For each memory: 20 cue draws at c = 0.75, 0.5 and 0.25.
- 20 unrelated cues of the same sizes from cells outside every E.
- 10 blank trials, plus 1 GABA-off ablation per memory (the DYN-01 stop control).
- Inter-trial interval per DYN-04.

**Pass criteria per memory** (REC-01/02, GEN-04; the numeric check thresholds are v3's provisional values):
1. **Size:** outcome engram ≥ 13 cells (K/N ≥ 0.10) [Randal, provisional].
2. **Completion:** 100 % of the outcome engram in ≥ 90 % of draws at c_min. c_min is still open; we test 0.75 and report 0.5.
3. **Consistency:** Jaccard ≥ 0.80 across cue subsets.
4. **Distinctness:** unrelated cues retrieve ≤ 10 % of any engram and never complete one. Engram overlap between memories is no more than their encoded-set overlap.
5. **Containment:** ≤ 10 % of the active cells are outside E.

**Network level:**
- **Capacity:** the number of memories that all pass at once after the last one is encoded. Earlier memories are re-tested after each new memory, giving the interference curve.
- **Dynamics:** with GABA on, the event ends (DYN-01: end time and spikes per member, reported). The GABA-off ablation runs on longer, which shows the stop comes from inhibition. No runaway in blank trials.
- **Validity:** the DYN-04 replay shows the guard never acted, and every test runs on the new NES with the delay fix.

**Example verdict:**
- **PASS** = every static gate on the tester on main passes on 3 of 3 seeds, the tester's dynamic tests pass, and **P ≥ 3** memories pass [John's reading of "several", not approved].
- P = 1 or 2 is reported as **PARTIAL**.

## 5. Run plan, in order (starts when the new NES stack, the tester on main and the login are up)

Each step has a preregistration, a cost-log row (PROTOCOL step 0), its own instance started and stopped by a trap, ≤ 8 cores per job, and default storage paths. Completion is checked from the files, not the return code.

| # | step | NES runs | depends on | cost (E) |
|---|---|---|---|---|
| R0 | Smoke test of the new stack on a small model. Checks: (i) a route that sets GABA weight per pair or per receptor type without zeroing NMDA, with readback; (ii) a per-pair STDP block or a prune route; (iii) `SaveModel` keeps weights; (iv) a grown delay reads back about 1.1 ms; (v) conversion weight still 0.2 or now a parameter. | 1–2 sims | stack up | 0.5 h wall, < 1 core-h |
| R1 | Grow H′ = H + D_IP 0.40, seeds 63121–63123 (budget 3 + 2 reruns). Save the NES models. Set GABA weight 1, save again. Tester on main: static gates, B-05 from the weight-1 model, A-09 tail, delay report. | 3 growths, 3 loads | R0 | about 0.5–1 h wall, 4–6 core-h |
| D1 | **Decision:** B-05 in band on 3 of 3 seeds → go on. Else D_IP 0.45 (R1 again), else the profile route (Randal). | | | |
| O-1 | Offline: per-cell E/I table on H′. CAP-03 at 2.45 × B-05 mean. CAP-03b removal lists (3 draws). Tester on grown and balanced versions. | 0 | R1 | < 0.5 h |
| R2 | G_needed re-measured (calib_g protocol, smaller): H′1, 8 targets × 10 levels × 4 subsets plus blanks, GABA weight 1 on and off, fatigue 300 with DYN-04 spacing and replay. Shorter 3-level check on H′2 and H′3. Also measures whether the event stops at GABA weight 1 (1.3). | 4 sims | R1 | 2–4 h wall, 8–15 core-h |
| O-2 | Offline memory estimate for P = 1, 3, 5 (4.3), preregistered. | 0 | R2, O-1 | about 1 h |
| D2 | **Decision (John, then Randal):** which arm to build. COMP-06, COMP-03 (p) and the CAP-03 value need Randal. Theta/ACh answer if it has arrived. | | | 1 email round |
| R3 | Only if fair (b) is chosen: regrow H″ = H′ + D_PP of about 0.05, 3 seeds, then tester. Re-check A-08 and B-05. | 3 growths | D2 | 0.5–1 h wall, 4–6 core-h |
| R4 | Pilot: encode P = 1 on seed 1, then recall battery and GABA-off ablation. Measures s_max, the replayed fatigue maximum and wall time per trial (watch the `g_norm` slowdown). | 2 sims | R1/R3, O-1 | 2–4 h wall, 5–10 core-h |
| R5 | P = 3 on 3 seeds (encode, recall, ablation); then P = 5 on 3 seeds only if P = 3 passes. | 6 + 6 sims | R4 | 8–15 h wall over 3 instances, 40–80 core-h |
| R6 | Scoring: tester on main (static and dynamic) on the final saved models; DYN-04 replay; scorecard and cost totals. | 0 | R5 | < 1 h |

**Totals (E):**
- 3–9 growths and 15–20 simulations.
- About 60–110 core-h and 15–25 h of machine wall time.
- Elapsed time 2–4 days, dominated by the two decision rounds (D1 if the fallback is needed, D2).
- Main cost risk: long sims slowing down in `g_norm` (#04 used 24× its predicted core-h). R4 measures the cost per trial before R5 is committed.

## 6. Status of each new item, for the reply to Randal

| item | status |
|---|---|
| B-05 band 84–140 nS, p10 reported | Randal, provisional (Dec 15) |
| COMP-09 rule (structure first, profile change only when declared) | Randal, provisional (Dec 15) |
| GEN-04 K/N ≥ 0.10 (13 / 128) | Randal, provisional (Dec 15) |
| GABA weight 1 as step 1 | Randal's suggestion (Dec 15); the dynamics caveat (1.3) is ours, to tell him |
| D_IP 0.40 (fallback 0.45); reading A-09 as permission to go above 0.15 | John's proposal, not approved |
| CAP-03 = 2.45 × B-05 mean (LIFtest balance), about 240 nS | John's proposal, not approved |
| CAP-03b balancing: whole pairs, seeded random, pre-encoding, prune preferred | principle Randal (Dec 15); rule John's proposal, not approved |
| DYN-03 as a "model protection parameter" guard | role Randal (Dec 15); wording ours |
| DYN-04 "never reaches threshold at any spike" plus a ≤ 150 planning margin; fatigue options a/b/c | John's proposal, not approved |
| H-cap hypothesis; O-2 arms; P ≥ 3 as "several"; pass thresholds of the four checks | John's proposal, not approved |
| REC-05 iterative recruitment, COMP-07 forced-spike encoding | still ours, provisional (unchanged from v3) |

Next file edits after John's OK (not done): STEP1 v4 (COMP-09, CAP-03, CAP-03b, DYN-03, DYN-04, GEN-04 status), then the PREREGs for R1, R2 and O-2.
