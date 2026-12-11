# Step 1: assumptions and targets, v2 (2026-12-07)

Draft written by John's AI, not sent. Human-readable copy of `STEP1_ASSUMPTIONS_v2.json`; if the two differ, the JSON wins. Rendered by `rescore/render_step1_v2.py`. v1 is kept unchanged; the v1 → v2 changelog is at the end.
Source of Randal's decisions: `randal_dec6/RANDAL_DOC_2026-12-06.md (rev 125) and randal_dec6/RANDAL_REPLY_2026-12-07.md (Randal reply, Gmail msg 1a25290cd1b450c6); DYN-02 from reset_test/RESULTS.md`. This file replaces the Q1–Q5 answers we assumed on Nov 26.

**Status:**
- **decided-by-Randal**: decided by Randal; the date (Dec 6 or Dec 7) is in the source column.
- **provisional-assumed-by-us**: our own choice, to be confirmed.
- **OPEN**: not decided. Nothing may be built on it without labelling the result provisional.

**Role:**
- **gate**: scored once in step 4 and must pass.
- **report**: shown, not gated.
- **declaration**: a design choice.
- **compensation**: a declared scaling compensation.
- **process**: how we work.

"Value OPEN" means the rule is decided but its number is not.
**Tester:** entries with a tester measure are evaluated by `realism_tester.py --step1 STEP1_ASSUMPTIONS_v2.json`. The tester takes every band, threshold, tolerance and statistic from this file and sets none itself. A gate gives PASS/FAIL; a report entry gives values only. A gate the tester cannot evaluate is listed with the reason.

**55 entries.** 41 decided by Randal, 6 provisional, 8 OPEN. 9 of the decided entries still have a number open.

## General declarations

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| GEN-01 | target species | rat | n/a | declaration | rat | Randal decision: RANDAL_DOC_2026-12-06.md (g): "rat, judging from most rows") (2026-12-06) | decided-by-Randal |
| GEN-02 | geometry | soma disc R = 200 um, T = 50 um; arbors not confined by rule (attractors pull their centre of gravity inside the disc) | C | declaration | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (e) (2026-12-06) | decided-by-Randal |
| GEN-03 | pyramidal cell count N | OPEN (Nov 28 assumed up to ~1,000; current nets N = 128 and 300) | n/a | declaration | n/a | Randal decision: Q1 still open as of Dec 6 (2026-12-06) | OPEN |
| GEN-04 | memory size K/N, smallest cue fraction c_min, and p: declared together | K/N, c_min and p are chosen jointly so that the recall requirement B-01 holds; tissue p is shown next to the scaled p. Values OPEN; current data: K/N = 100/300 (G300W), 30/128 (V2T140), cues 25/50/75 % | B | declaration | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (a),(b) (2026-12-06) | OPEN |

- **GEN-01.** Reason: Species must be stated; non-rat values are allowed only as declared fallbacks, flagged in the report. Note: Randal wrote it as inferred from most rows; confirm once.
- **GEN-02.** Reason: Tissue soma density would squeeze natural-size arbors into less room than one interneuron dendrite reach. Note: T = 50 um is ours (overnight build), not separately decided.
- **GEN-03.** Reason: Q1 is the only one of Q1-Q5 not decided.
- **GEN-04.** Reason: A member input from other members is ~p(K-1); the next stage (several memories) favours scaling p over large K/N. Note: Rule decided; numbers not chosen yet. c_min is needed before B-01 can be evaluated.

## Group A: scale-invariant

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| A-01 | interneuron fraction | 0.07-0.125 of all neurons | A | gate | rat (CA3: Czeh 2013 only) (**fallback**) | literature + Randal decision: ca3_verified [#0],[#2]: Czeh 2013 rat CA3 11.5 %; Aika 1994 rat CA1 7 %; Woodson 1989 rat hippocampus 11 %; Keller 2018 mouse 12.5 % (fallback); RANDAL_DOC_2026-12-06.md (f)) (2026-12-06) | decided-by-Randal |
| A-02 | interneuron minimum 16 | dropped | A | n/a | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (f): lower edge of the old sampling range, not an NES limit (2026-12-06) | decided-by-Randal |
| A-03 | natural interneuron axon length | gate: per-cell mean interneuron axon length 21,000-59,000 um; per-cell spread reported | A | gate | rat (CA1 basket cell; CA3/radiatum slice cells for the lower edge) | literature + Randal decision: main reference: in vivo PV basket cell 46,180 um, rat CA1, one cell (Sik 1995, via Bezaire & Soltesz 2013); lower edge: Ascoli 2009 (slice-cut radiatum interneurons, so a lower bound); upper edge: the basket cell plus a declared tolerance of about 25 % (single CA1 cell); unverified NeuroMorpho sums dropped. RANDAL_REPLY_2026-12-07.md (2026-12-07) | decided-by-Randal |
| A-04 | neurite pile-up check | gated design check. Reference: stated assumption that real neuropil density is roughly even sideways across a patch this small. Tolerance: simulate evenly spread somata with natural arbors in the same geometry, recomputed per geometry. Proposed measure: unevenness across voxels within each depth layer of the 3D heat map (catches pile-ups anywhere). Supersedes ball index <= 2. | A | gate | n/a | Randal decision (design check, no literature): RANDAL_DOC_2026-12-06.md (i) (2026-12-06) | decided-by-Randal; value OPEN |
| A-05 | pyramidal dendrite length | gate: per-cell mean pyramidal dendrite length 9,300-15,800 um; per-cell spread reported | A | gate | rat | literature + Randal decision: ca3_verified [#19] Ishizuka 1995; RANDAL_REPLY_2026-12-07.md (2026-12-07) | decided-by-Randal |
| A-06 | interneuron dendrite length | gate: interneuron dendrite length about 7,000-11,000 um (on the per-cell mean); per-cell spread reported | A | gate | rat (CA2/3) | literature + Randal decision: main reference Tukker 2013, CA2/3 basket cells, 9,032 +/- 992 um (ca3_verified [#10]); Gulyas 1999 (CA1) and Tukker 2013 CA1 cells are context only. RANDAL_REPLY_2026-12-07.md (2026-12-07) | decided-by-Randal |
| A-07 | interneuron dendrite reach | 392 +/- 89 um | A | report | rat | literature + Randal decision: ca3_verified [#18] Ascoli 2009; RANDAL_REPLY_2026-12-07.md (2026-12-07) | decided-by-Randal |
| A-08 | synapses per connected pair, Pyr->Pyr and Pyr->Int | gate: mean synapses per connected pair, Pyr->Pyr 1-2 and Pyr->Int 1-3, with a declared tolerance of about 25 %; report the median and the fraction of pairs with 3 or more synapses | A | gate | rat (PP); rat/mouse (PI) | literature + Randal decision: ca3_verified [#33] Guzman 2016 (PP), [#34] Sik 1993 / Gulyas 1993 (PI); RANDAL_REPLY_2026-12-07.md (2026-12-07) | decided-by-Randal |
| A-09 | synapses per Int->Pyr pair | report only; reference range ~2-12 (guinea pig CA3 2-6, Miles 1996; rat CA1/CA3 EM 10 and 12, Buhl 1995; mouse CA1 11, Foldy 2010 via Bezaire 2016) | A | report | mixed (**fallback**) | Randal decision: RANDAL_DOC_2026-12-06.md (g) (2026-12-06) | decided-by-Randal |
| A-10 | synapses per Int->Int pair | 1 (CA1 model value) | A | report | mouse/rat model (**fallback**) | literature (model) + Randal decision: ca3_verified [#36] Bezaire 2016; RANDAL_REPLY_2026-12-07.md (2026-12-07) | decided-by-Randal |

- **A-01.** Tester: `proportion.interneuron` mean 0.07–0.125. Reason: Scale-invariant cell-type proportion. Note: Over-representation only as a declared compensation (COMP-05). Current nets are 17 % (undeclared until now).
- **A-02.** Reason: Not a model constraint.
- **A-03.** Statistic: mean. Tolerance: about 25 % on the upper edge (included in the 59,000 um edge). Tester: `length.axon.interneuron` mean 21000–59000; also reports median, sd, p10, p90, min, max, n. Reason: The model's interneurons are one basket-like type, so the in vivo basket cell is the main reference. Replaces the reach bar as the realism gate on axons. Note: Arithmetic check: 46,180 x 1.25 = 57,725 um; the edge used is Randal's stated 59,000 um (+27.8 %), as written.
- **A-04.** Tester: not evaluated by the tester: tolerance OPEN (uniform-soma simulation per geometry not yet run) and the voxel unevenness measure is not yet in the tester. Reason: Ball index sees only centre pile-up; edge effects alone give <= ~1.9 (scaled_ref/ballmc_out.txt) while nets show 8 to >3,000. Note: Tolerance not yet computed; the voxel measure is not yet implemented in the tester.
- **A-05.** Statistic: mean. Tester: `length.dendrite.pyramidal` mean 9300–15800; also reports median, sd, p10, p90, min, max, n. Reason: Per-cell morphology, scale-invariant.
- **A-06.** Statistic: mean. Tester: `length.dendrite.interneuron` mean 7000–11000; also reports median, sd, p10, p90, min, max, n. Reason: Per-cell morphology of the basket-like type, closest region (CA2/3). Note: Randal: current networks fail at about 5,700 um; tuning interneuron dendrite growth (as B_inf did for pyramidal dendrites) should fix it. If this gate makes building working scaled networks difficult it may be widened to about 4,300-11,000 um in a new version, with the reason stated. The statistic (mean) is not written in Randal's A-06 line; it is taken from his A-03/A-05 rule and the CoS instruction.
- **A-07.** Tester: `reach_max.dendrite.interneuron` mean ; ref 392 +/- 89 um; also reports median, sd, p10, p90, min, max, n. Reason: Dendrites are not confined, so reach is a cell property; under (h) reach measures say little about what an arbor contacts.
- **A-08.** Statistic: mean. Tolerance: about 25 %. Tester: `syn_per_pair.pyramidal.to.pyramidal` mean 1–2 ± 25 % tolerance; also reports median, fraction >= 3, p90, max, n | `syn_per_pair.pyramidal.to.interneuron` mean 1–3 ± 25 % tolerance; also reports median, fraction >= 3, p90, max, n. Reason: Per-pair, scale-invariant. Note: Our reading of the tolerance: applied to both band edges, so PP passes at a mean of 0.75-2.5 and PI at 0.75-3.75 (a mean below 1 is impossible, so only the upper edge binds). If recall needs stronger pairs than this, it is declared under COMP-06.
- **A-09.** Tester: `syn_per_pair.interneuron.to.pyramidal` mean ; ref ~2-12; also reports median, p10, p90, n. Reason: Only one direct CA3 value; reference may be adjusted for the scaled model with reason stated.
- **A-10.** Tester: `syn_per_pair.interneuron.to.interneuron` mean ; ref 1 (CA1 model value); also reports median, p90, max, n. Reason: Model value only.

## Group B: function-preserving

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| B-01 | recall requirement (functional anchor of group B) | p * c * (K-1) >= n, with n = G_needed / G_pair. G_needed = conductance a non-cue member needs from cued members, measured in NES with the inhibition in use; G_pair = per-pair conductance the encoding can reach within the grown limits; c = smallest cue fraction that must give full recall. | B | gate | n/a | functional requirement + Randal decision: RANDAL_DOC_2026-12-06.md (b) (2026-12-06) | decided-by-Randal; value OPEN |
| B-02 | Pyr->Pyr connection probability | set for the scaled network (e.g. p = d*/(N-1)) jointly with K/N (GEN-04) to meet B-01; set through the D_synmax calibration; report scaled value with the full-CA3 value and slice values 0.0092 / 0.089 beside it (info). | B | report | rat (Guzman) / mouse (Sammons) for info rows (**fallback**) | scaling rule + Randal decision: RANDAL_DOC_2026-12-06.md (a), third stated-assumption example (2026-12-06) | decided-by-Randal; value OPEN |
| B-03 | recurrent in-degree band d* | no band; d* = p(N-1) derived and reported, not gated | B | report | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (b),(c) (2026-12-06) | decided-by-Randal |
| B-04 | in-degree spread | report median, 10th percentile, and the fraction of pyramidal cells that qualify as members: d >= n*N/(c*K) | B | report | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (d) (2026-12-06) | decided-by-Randal; needs n from B-01 |
| B-05 | inhibitory synapses per pyramidal cell (all locations, against the 140 floor) | gate: total number of inhibitory synapses per pyramidal cell >= 140 in at least 90 % of pyramidal cells; report the mean and the 10th percentile. Becomes a soma-only count once Netmorph supports somatic synapses. | B | gate | mouse (**fallback**) | literature + Randal decision: Takacs 2015 (ca3_verified [#37]); the full paper was read by Claude (John's AI) for Randal, not by Randal himself (correction, RANDAL_REPLY_2026-12-07.md); rule: RANDAL_DOC_2026-12-06.md (g) and RANDAL_REPLY_2026-12-07.md (2026-12-07) | decided-by-Randal |
| B-06 | pyramidal inputs per interneuron | report; proposal d_PI >= 24 (from one net, V2T140) not adopted | B | report | n/a | our proposal: SCALED_REFERENCE_PROPOSAL.md | provisional-assumed-by-us |
| B-07 | Int->Pyr and Int->Int p | report only; Ecker 2022 0.25 is a model parameter | B | report | n/a | literature (model): ca3_verified [#31],[#32] | provisional-assumed-by-us |
| B-08 | Int->Pyr synapse path distance from the soma | report only: path distance along the postsynaptic dendrite from the soma to each Int->Pyr synapse | B | report | n/a | Randal decision: RANDAL_REPLY_2026-12-07.md (B-05 item) (2026-12-07) | decided-by-Randal |

- **B-01.** Tester: not evaluated by the tester: functional: needs G_needed (OPEN, NES measurement) and a recall run; not a structural measure. Reason: Ties p and K/N to the recall function itself instead of d* or "member in-degree >= 6" (which came from ~5 nS pairs in K40).
- **B-02.** Tester: `conn_prob.pyramidal.to.pyramidal` mean ; ref scaled value; full-CA3 and slice 0.0092 / 0.089 info only. Reason: Full-scale p is not a target in a ~300-cell patch. Working assumption: Changing p does not make a working network much harder to find; check by running one design at two p values (OPEN, not run).
- **B-03.** Tester: `sources.pyramidal.from.pyramidal` mean ; ref d* derived, no band. Reason: Too little input is covered by B-01; too much shows as small/unrelated-cue recall and crosstalk.
- **B-04.** Tester: `sources.pyramidal.from.pyramidal` median ; ref qualifying fraction needs n from B-01 (OPEN); also reports p10, p90, max, mean. Reason: Means hide hubs (medians 5, 9, 16 vs means 17.9, 28.8, 27.0).
- **B-05.** Statistic: fraction of cells >= 140. Tester: `syn_dendrite.pyramidal.from.interneuron` frac_ge >= 0.9 of items at >= 140; also reports mean, p10, median, min, n. Reason: Netmorph places synapses only on dendrites, the model's inhibition is one perisomatic type standing in for all classes, and LIFC cells are single-compartment, so location does not change the effect (Randal, Dec 7). 140 = lower bound of somatic inhibitory boutons (~90 PV+ and ~50 CB1+, mouse).
- **B-06.** Tester: `sources.interneuron.from.pyramidal` mean ; also reports median, p10, n. Reason: No verified local anchor.
- **B-07.** Tester: `conn_prob.interneuron.to.pyramidal` mean  | `conn_prob.interneuron.to.interneuron` mean . Reason: Not anatomy.
- **B-08.** Tester: `syn_path_from_soma.interneuron.to.pyramidal` median ; also reports mean, p10, p90, max, n. Reason: Shows how far from the soma the stand-in perisomatic inhibition actually lands. Note: Tester: measured from the neurite root node where it leaves the soma (soma stub not counted); NetMorph input only (NES files lose the fiber pieces).

**Measurement plan for B-01 (not run; needs NES):**
1. Calibration net and protocol preregistered; the net used to measure G_needed is not the net then judged against it (fixes mixed item 3).
2. In NES, GABA on with the grown inhibition and the frozen inhibitory design actually used for recall; ResetMethod as used (and once with After, see DYN-02).
3. Cue c*K member cells as in the recall protocol (same timing jitter), at the c and K to be used, because the cue size sets the feedback inhibition.
4. Program cue->target AMPA within the grown pair ceiling (CAP-02) and step the summed cued conductance per target (e.g. 5-60 nS in 2.5 nS steps, several cue subsets); keep recurrent member->member drive off for targets so only cued input counts.
5. G_needed = summed cued conductance at which P(fire within 30 ms) >= 0.95 (report the 0.5 point too); repeat GABA off for reference.
6. G_pair = median (and 10th percentile) learned member-pair conductance after STDP within the grown limits, from the encoding run.
7. Prior from stored data (not the measurement, confounded by recruited members): STDP runs fire 1.0 at >= 15 nS cued AMPA, 0.15-0.95 at 10-15 nS; programmed V2T140_c2 only 0.5-0.86 at 20-35 nS (randal_dec6/rescore/cued_input_out.txt). Randal LIFtest reference 27.44 nS; NES threshold without inhibition ~15 nS.

## Group C: geometry-limited

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| C-01 | whole-disc cell density | report (group C); tissue 165,200-172,400 /mm^3 (mouse) shown as info | C | report | mouse (**fallback**) | Randal decision: RANDAL_DOC_2026-12-06.md (e); ca3_verified [#3] (2026-12-06) | decided-by-Randal |
| C-02 | interneuron axon reach | 380/390 um bar dropped; reach reported; literature reach (460-680 um) not testable while 2R < ~460 um. Returns to group A if geometry later gives room. | C | report | rat | Randal decision: RANDAL_DOC_2026-12-06.md (h), Q3 (2026-12-06) | decided-by-Randal |
| C-03 | functional arbor measures (new, report) | (1) connection probability vs soma distance per pathway; (2) targets contacted per cell as a fraction of the patch; (3) soma-to-tip path length, tortuosity, radial length profile | C | report | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (h) (2026-12-06) | decided-by-Randal |
| C-04 | whole-cell totals (pyramidal axon length/reach, boutons, targets per basket cell, total interneuron inputs, 12,000 recurrent synapses) | not testable at patch scale; report as info | C | report | mixed (**fallback**) | our proposal: SCALED_REFERENCE_PROPOSAL.md; ca3_verified [#23-26],[#38-40],[#45] | provisional-assumed-by-us |

- **C-01.** Tester: `cells_per_volume` mean ; ref tissue 165,200-172,400 /mm^3 (mouse), info. Reason: Somata in a thin layer in vivo; model puts somata and arbors in one disc.
- **C-02.** Tester: `reach_max.axon.interneuron` mean ; ref literature 460-680 um not testable while 2R < ~460 um; also reports median, max. Reason: Reach does not show what an arbor contacts.
- **C-03.** Reason: Judge arbors by what they reach. Note: Not yet implemented in the tester.
- **C-04.** Reason: Mostly outside any patch.

## Structural limits

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| CAP-01 | 6.86 nS pair cap | dropped. Replaced by the sum-over-memory requirement: each non-cue member must receive >= G_needed summed over the cue cells. Reference 27.44 nS (Randal LIFtest: 4 x 6.86 nS, AMPA only, set with strong feedback inhibition) to be re-derived from the NES threshold measured with the inhibition in use (B-01 plan). | B | gate | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Question 3 and second stated-assumption example (2026-12-06) | decided-by-Randal; value OPEN |
| CAP-02 | per-synapse / per-pair ceiling | pair conductance <= grown value (weight <= 1 x synapses x receptors); a per-synapse limit tied to spine size may follow (Randal dev branch) | n/a | gate | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Limits on runaway activity (2026-12-06) | decided-by-Randal |
| CAP-03 | per-cell limit on total excitatory input | kept as a limit; value to be derived (not 3 x threshold). 49.5 nS used so far is provisional. | n/a | gate | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Q5 and Limits on runaway activity (scaling, heterosynaptic plasticity) (2026-12-06) | decided-by-Randal; value OPEN |

- **CAP-01.** Tester: not evaluated by the tester: functional (sum over memory >= G_needed, OPEN); evaluated on an encoded design, not on the grown structure. Reason: 6.86 nS was an AMPA-only threshold, never an upper bound; as a cap it pushed memories to 30-100 cells. Note: If small cues must not complete, that is a step-4 functional target, not a structural cap.
- **CAP-02.** Tester: not evaluated by the tester: evaluated on an encoded design (weights), not on the grown structure; the Nov 28 programmed designs break it (RESCORE.md). Reason: Observed graded synapse strengths (Bartol 2015; Dorkenwald 2022). Note: The Nov 28 programmed designs used AMPA weights > 1 on 1,161 (G300W_f2) and 239 (V2T140_c2) member pairs: they break this ceiling (rescore/cued_input_out.txt).
- **CAP-03.** Tester: not evaluated by the tester: value OPEN; evaluated on an encoded design. Reason: Synaptic scaling and heterosynaptic plasticity justify a per-cell total.

## Runaway activity

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| RUN-01 | limits on runaway activity (fourth assumption) | OPEN: which stability rule the STDP phase uses; whether recurrent transmission is suppressed during encoding (theta/ACh); fast brakes = grown feedback inhibition (in use) plus intrinsic adaptation. Criterion: mechanism observed in recordings, preferably with a proposed mechanism. | n/a | declaration | n/a | Randal (open): RANDAL_DOC_2026-12-06.md Limits on runaway activity (2026-12-06) | OPEN |
| RUN-02 | no runaway: measured, not built in | step-4 dynamics: background firing rate; spikes caused per spike outside cued memories (< 1); event duration and spikes per cell per event; GABA-off ablation | n/a | report | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Limits on runaway activity (2026-12-06) | decided-by-Randal |
| RUN-03 | short-term depression | kept out of NES; only if testing shows it is probably necessary, then as part of LIFC or a selectable neuron implementation | n/a | declaration | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Model and mechanisms (2026-12-06) | decided-by-Randal |

- **RUN-01.** Reason: Strong recurrent excitation needs a stated stop; STDP runs had ~32 extra spikes per training volley, hubs near 160 nS. Note: Randal (Dec 7): suppressing recurrent activity during encoding is the theta/acetylcholine idea (Hasselmo); he will answer separately. Still OPEN.
- **RUN-02.** Reason: Evaluation, not a cap.
- **RUN-03.** Reason: No CA3 evidence.

## Recall reporting and engram

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| REC-01 | recall reporting (Q2) | For each cue: proportion and number of engram cells that fired. Only 100 % is "completed"; less is "not completed" (silence not needed). "Not completed" != "not recalled"; partial recall is not judged (no downstream circuit defined). Target: 100 % from the stated c_min (may be revisited; a lower threshold must be tested over cue arrangements with a statement of what it implies for full-scale CA3). Smaller, single-cell, unrelated cues and background: report only, as rates, not a ban. | n/a | gate (100 % at c_min) + report | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Question 2 (2026-12-06) | decided-by-Randal |
| REC-02 | engram definition and four checks | E = every cell that spiked during encoding (forced or recruited); R(c) = retrieved set per cue fraction over several cue subsets; engram = cells retrieved reliably at the minimum cue size. Spurious = spikes from cells outside E. Checks: size (>= stated minimum), consistency (cue subsets retrieve the same core), distinctness (engram overlap no more than encoded-set overlap; unrelated cues do not retrieve), containment (few spikes outside E). | n/a | gate | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Question 2 (2026-12-06) | decided-by-Randal; value OPEN |
| REC-03 | random-member comparison | report recall for the searched set alongside same-size randomly chosen sets | n/a | report | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Q4, first example (2026-12-06) | decided-by-Randal |

- **REC-01.** Tester: not evaluated by the tester: recall run (step 4), not structural. Reason: Replaces the strict 25 %-silence rule; recorded as a revision made after seeing G300W stray spikes because the original wording was ambiguous.
- **REC-02.** Tester: not evaluated by the tester: recall run (step 4), not structural. Reason: Membership by outcome, guarded against circularity. Open parts: minimum engram size; reliability threshold (we use >= 80 % of uncued events, provisional); number of cue subsets per fraction (6 so far).
- **REC-03.** Reason: Shows what the search contributes.

## Dynamics

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| DYN-01 | dynamic measures before targets | report spikes per member per event and how soon pyramidal spiking ends; 50-100 ms sharp-wave-like event: no target until durations are reported | n/a | report | n/a | Randal decision: RANDAL_DOC_2026-12-06.md dynamic measures (2026-12-06) | decided-by-Randal |
| DYN-02 | LIFC ResetMethod | Rerun done 2026-12-06/07 (reset_test/RESULTS.md, preregistered in reset_test/PREREG_reset.md): 'After' vs 'ToVm' made no meaningful difference. Same frozen V2T140 c2 and G300W_D013 f2 designs, GABA on and off. GABA on: spikes per firing uncued member -9 to -26 %, burst share 0.79-0.84 -> 0.61-0.68, median last pyramidal spike changed by <= 2 ms; 100 % completion at 50 % cues 0/6 vs 0/6 (V2T140), 1/6 vs 0/6 (G300W). GABA off unchanged (12-16 spikes per member, events 176-252 ms). The 3-5 ms bursts and the event stop are not caused by the reset rule (the stop is the interneuron response). | n/a | declaration | n/a | our measurement, recorded as decided by Randal: reset_test/RESULTS.md; RANDAL_REPLY_2026-12-07.md Corrections (2026-12-07) | decided-by-Randal; Which ResetMethod future runs use was not stated; we keep 'ToVm' (NES default for Netmorph-built nets), provisional. |

- **DYN-01.** Reason: Report first, then set targets.
- **DYN-02.** Reason: Randal asked whether 'ToVm' caused the bursts; it does not, to a meaningful degree. Note: Limits: one deterministic run per cue set, no retuning under After.

## Declared compensations

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| COMP-01 | member search (declared scaling compensation): principle | members are chosen by searching the grown network, and this is declared as a scaling compensation; random same-size sets reported alongside (REC-03) | n/a | compensation | n/a | Randal decision: RANDAL_DOC_2026-12-06.md Q4 first example; confirmed RANDAL_REPLY_2026-12-07.md Corrections (2026-12-07) | decided-by-Randal |
| COMP-01b | member search: specific rule | largest K with every member >= 8 member inputs (preregistered search rule) | n/a | compensation | n/a | our preregistered choice: scale_a / overnight PREREG; marked provisional by RANDAL_REPLY_2026-12-07.md (2026-12-07) | provisional-assumed-by-us |
| COMP-02 | dense coding | K/N 1/5-1/3 instead of 2-5 % | n/a | compensation | n/a | Randal decision: RANDAL_DOC_2026-12-06.md first example (2026-12-06) | decided-by-Randal |
| COMP-03 | scaled connection probability | p above the tissue value where B-01 needs it | B | compensation | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (a), third example (2026-12-06) | decided-by-Randal |
| COMP-04 | fewer cells in the same volume | soma density below tissue; p kept by the D_synmax calibration | C | compensation | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (e) (2026-12-06) | decided-by-Randal |
| COMP-05 | interneuron over-representation | currently 17 % interneurons; allowed only if still needed after fixing the cause, with the reason declared | A | compensation | n/a | Randal decision (rule) + correction; our current value: RANDAL_DOC_2026-12-06.md (f); RANDAL_REPLY_2026-12-07.md Corrections (2026-12-07) | provisional-assumed-by-us |
| COMP-06 | strong pairs / large memories (scaling tension) | stated: in a small grown net at realistic p, small memories need pairs with many synapses, while realistic pairs need large dense memories; both are compensations | n/a | compensation | n/a | Randal decision: RANDAL_DOC_2026-12-06.md second example (2026-12-06) | decided-by-Randal |
| COMP-07 | forced-spike training | encoding by forced spikes of the chosen members (not an environmental stimulus), near-zero initial weights | n/a | compensation | n/a | our protocol: stdp_enc/PREREG_encode.md | provisional-assumed-by-us |
| COMP-08 | reference adjustments for missing interneuron classes / out-of-patch input | allowed with stated reason; none declared yet | n/a | compensation | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (g) (2026-12-06) | decided-by-Randal |

- **COMP-01.** Reason: Stands in for full-scale size: random members get ~50-150 member inputs in rat CA3 but ~9.5 (N 300, K 100) or ~4 (N 128) here.
- **COMP-01b.** Reason: Our choice of how to search; Randal decided only that a search is a declared compensation.
- **COMP-02.** Reason: Same reason as COMP-01; will shrink as p is scaled (GEN-04).
- **COMP-03.** Reason: Fewer partner cells in a patch.
- **COMP-04.** Reason: Room for natural-size arbors.
- **COMP-05.** Reason: Intended to make up for weak inhibition. Weaker than v1 stated: v1 compared about 4 synapses per Int->Pyr pair (3.3-3.9 measured) with a reference of 11, but with the corrected reference range of about 2-12 (A-09) 4 is inside it, so per-pair inhibition is not clearly weak and this compensation's reason is weaker. Note: Next builds start at 7-12.5 % (A-01). Any over-representation must state a reason other than the per-pair synapse count.
- **COMP-06.** Reason: Must be declared, not hidden in a cap.
- **COMP-07.** Reason: No upstream (DG/EC) input modelled. Note: Initial weights (skewed random vs near zero) still an open question to Randal.
- **COMP-08.** Reason: Some real inhibitory contacts come from classes and cells not modelled.

## Process

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| PROC-01 | tester role | tester only evaluates (structure and dynamics); targets live in this versioned file; tester reads it and each report names the file version; each row shows full-CA3 and scaled values, group, rule, role, species + fallback flag, compensation | n/a | process | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (j) and Open item in next steps (2026-12-06) | decided-by-Randal |
| PROC-02 | five-step process | 1 set (this file, versioned) -> 2 build (search steers only by objectives declared here) -> 3 run (protocols fixed in advance) -> 4 evaluate once (departures in a deviations file) -> 5 revise (new version, never edited in place). Each run records Netmorph/NES/tester commits, profile version, seeds. | n/a | process | n/a | Randal decision: RANDAL_DOC_2026-12-06.md A systematic, repeatable process (2026-12-06) | decided-by-Randal |
| PROC-03 | growth control of p | keep D_synmax calibration; no stop-on-connect; attraction_moderation_base may be examined for hubs after checking its biological basis | n/a | process | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (l) (2026-12-06) | decided-by-Randal; attraction_moderation_base check OPEN |
| PROC-04 | other Atlas examples (Tiffany) | framework carries over; numbers and functional anchor do not; Randal takes questions to Tiffany | n/a | process | n/a | Randal decision: RANDAL_DOC_2026-12-06.md (k) (2026-12-06) | decided-by-Randal |

- **PROC-01.** Reason: Separate setting from evaluating. Note: Implemented 2026-12-07: realism_tester.py --step1 <file> evaluates every entry that has a tester block and names the file version in step1.txt and results.json. Randal (Dec 7) ran the tester on V2T140 (NetMorph output and NES model) and the B_inf 10.5 files; it reproduced our numbers exactly.
- **PROC-02.** Reason: Describable, repeatable, reusable for other Atlas examples. Note: Same-seed regrowth only ~70 % identical: repeatability problem in its own right (OPEN).
- **PROC-03.** Reason: Stop-on-connect would shorten arbors and lock in hubs.
- **PROC-04.** Reason: Generalizing the tester.

## Questions still open to Randal

| id | item | value or rule | grp | role | species (fallback) | source | status |
|---|---|---|---|---|---|---|---|
| Q-01 | burst cues acceptable? | OPEN | n/a | declaration | n/a | open question: RANDAL_DOC_2026-12-06.md Model and mechanisms | OPEN |
| Q-02 | boost individual weak members, or one rule for all? | OPEN | n/a | declaration | n/a | open question: RANDAL_DOC_2026-12-06.md Model and mechanisms | OPEN |
| Q-03 | initial weights: skewed random or near zero? | OPEN | n/a | declaration | n/a | open question: RANDAL_DOC_2026-12-06.md Model and mechanisms | OPEN |
| Q-04 | nanometre-scale D_synmax acceptable as a knob? | OPEN | n/a | declaration | n/a | open question: RANDAL_DOC_2026-12-06.md Realism tester | OPEN |
| Q-05 | NES conversion duplicates neurites / loses axon-dendrite labels | OPEN (to confirm and fix in the Netmorph-to-NES conversion) | n/a | declaration | n/a | open question: RANDAL_DOC_2026-12-06.md Realism tester | OPEN |


## Where earlier work mixed setting and evaluating (Randal's four items) and what we change

| item | what we change |
|---|---|
| Reach bar moved 390 -> 380 um after growth could not reach it; ball <= 2 became a stretch target | Bar dropped (C-02); arbors judged by functional reach measures (C-03); natural length and pile-up are gates (A-03, A-04) with tolerances fixed here before any build; any change is a new version of this file. |
| The AI set the answers to Q1-Q5 itself and then evaluated against them | Undecided items are marked OPEN here (GEN-03, B-01 values, CAP-03 value, RUN-01, ...). Results that rest on an OPEN or provisional entry are labelled provisional in every report; we ask before building on them. |
| Lower edge of the d* band set from V2T140 own pass, then V2T140 judged against it | No d* band (B-03). G_needed is measured on a preregistered calibration protocol and network that is not then judged against it (B-01 plan). |
| The tester's measures became growth targets | Tester only evaluates (PROC-01); a search may steer only by objectives declared here, kept disjoint from tester gates (PROC-02); the tester is run once per finalist. |

## Earlier work that rested on our own assumed answers: now provisional

| work | rests on | status |
|---|---|---|
| Nov 28 overnight verdicts (V2T140 FALLBACK HIT, G300W_D013 MISS) | Q1 (N 300), Q2 p band 0.02-0.10 / fallback 0.15, Q3 reach 380, Q5 caps (6.86 nS, 49.5 nS), ">= 75 % of members" completion, strict 25 %-silence rule | provisional; superseded reporting in RESCORE.md |
| scale_a K40 (0/6) and WEIGHTS_RESULTS (min in-degree 4-5) | pairs programmed at or near 6.86 nS (cap), 49.5 nS cell cap | provisional; "member needs ~6 cued inputs" is a ~30 nS finding at ~5 nS pairs, not an in-degree law |
| lp_weights headline (1.5 vs 71 memories) | pair <= min(G, 6.86 nS), also applied to GABA | provisional; cap dropped |
| scale_a LARGE/STEER/LEVER conclusions on N and K | 6.86 nS pair bar, full-size p band | provisional |
| stdp_enc verdicts (V2T140 MISS, G300W MISS on item 4) | transfer trimmed to 6.86 nS pairs (V2T140: 26-30 pairs, max cut 12.2 nS) and 49.5 nS cells (6-26 cells scaled); item 4 (GABA-off sustained >= 80 %) and the 25 %-silence leg were our own preregistered targets | provisional; recall re-reported in RESCORE.md |
| SCALED_REFERENCE_PROPOSAL d* band 18-30 and per-row roles | our own anchors | band withdrawn (B-03); A-03, A-05, A-06, A-07, A-08, A-10 decided Dec 7; others still provisional |
| Overnight growth acceptance (goal item 1: length 21-59k, reach >= 380, ball stretch) | Q3 | reach part withdrawn; length band now decided (A-03, 21,000-59,000 um on the mean, Dec 7); rescored in V2_SCORECARD.md |

## Changelog v1 → v2 (2026-12-07)

Sources: `RANDAL_REPLY_2026-12-07.md` (Randal's corrections and decisions) and `reset_test/RESULTS.md` (DYN-02).

| id | change |
|---|---|
| B-05 | correction: source attribution (Claude read Takacs 2015 in full for Randal; Randal did not read it himself); plus Dec 7 decision, see below |
| COMP-05 | correction: reason weaker than v1 stated (4 synapses per Int->Pyr pair is inside the corrected 2-12 reference range, A-09) |
| COMP-01 | correction: split; the principle is decided by Randal, the specific rule is our provisional preregistered choice (now COMP-01b) |
| COMP-01b | new entry (split from COMP-01): the rule itself, provisional |
| DYN-02 | correction: Dec 7 ResetMethod result recorded ('After' vs 'ToVm' made no meaningful difference) |
| A-03 | decided: gate 21,000-59,000 um on the mean, spread reported; references fixed; NeuroMorpho sums dropped |
| A-05 | decided: gate on the mean, spread reported |
| A-06 | decided: main reference Tukker 2013 CA2/3 basket cells, gate band about 7,000-11,000 um; Gulyas 1999 and Tukker CA1 context only |
| A-07 | decided: report only |
| A-10 | decided: report only |
| A-08 | decided: gate on the mean with a declared tolerance of about 25 %; report the median and the fraction of pairs with >= 3 synapses; stronger pairs only under COMP-06 |
| B-05 | decided (Dec 7): total inhibitory synapses per pyramidal cell vs the 140 floor, gate >= 90 % of cells; report mean and p10; soma-only once Netmorph supports it |
| B-08 | new report-only entry: Int->Pyr synapse path distance from the soma (Randal Dec 7, under B-05) |
| RUN-01 | note: Randal will answer the theta/ACh encoding question separately (still OPEN) |
| PROC-01 | note: tester now reads this file (--step1); Randal reproduced the tester numbers on V2T140 and B_inf 10.5 |

Also added: tester measures on already-decided entries A-01, A-09, B-02, B-03, B-04, B-06, B-07, C-01, C-02 (no new decision), and tester notes on gates the tester cannot evaluate (A-04, B-01, CAP-01..03, REC-01, REC-02). Two earlier-work rows were updated (overnight growth acceptance; the scaled reference proposal).

Fields that differ per entry (automatic diff):

| id | fields changed | status v1 → v2 |
|---|---|---|
| A-01 | tester | decided-by-Randal → decided-by-Randal |
| A-03 | note, reason, source, species, stat, tester, tolerance, value_or_rule, value_status | decided-by-Randal → decided-by-Randal |
| A-04 | tester_note | decided-by-Randal → decided-by-Randal |
| A-05 | note, source, stat, status, tester, value_or_rule | provisional-assumed-by-us → decided-by-Randal |
| A-06 | note, reason, source, species, stat, status, tester, value_or_rule | provisional-assumed-by-us → decided-by-Randal |
| A-07 | note, source, status, tester | provisional-assumed-by-us → decided-by-Randal |
| A-08 | note, source, stat, status, tester, tolerance, value_or_rule | provisional-assumed-by-us → decided-by-Randal |
| A-09 | tester | decided-by-Randal → decided-by-Randal |
| A-10 | source, status, tester | provisional-assumed-by-us → decided-by-Randal |
| B-01 | tester_note | decided-by-Randal → decided-by-Randal |
| B-02 | tester | decided-by-Randal → decided-by-Randal |
| B-03 | tester | decided-by-Randal → decided-by-Randal |
| B-04 | tester | decided-by-Randal → decided-by-Randal |
| B-05 | note, reason, source, stat, tester, title, value_or_rule | decided-by-Randal → decided-by-Randal |
| B-06 | tester | provisional-assumed-by-us → provisional-assumed-by-us |
| B-07 | tester | provisional-assumed-by-us → provisional-assumed-by-us |
| B-08 | new entry |  |
| C-01 | tester | decided-by-Randal → decided-by-Randal |
| C-02 | tester | decided-by-Randal → decided-by-Randal |
| CAP-01 | tester_note | decided-by-Randal → decided-by-Randal |
| CAP-02 | tester_note | decided-by-Randal → decided-by-Randal |
| CAP-03 | tester_note | decided-by-Randal → decided-by-Randal |
| RUN-01 | note | OPEN → OPEN |
| RUN-03 | source | decided-by-Randal → decided-by-Randal |
| REC-01 | tester_note | decided-by-Randal → decided-by-Randal |
| REC-02 | tester_note | decided-by-Randal → decided-by-Randal |
| DYN-02 | note, reason, source, status, value_or_rule, value_status | OPEN → decided-by-Randal |
| COMP-01 | source, title, value_or_rule | decided-by-Randal → decided-by-Randal |
| COMP-01b | new entry |  |
| COMP-05 | note, reason, source, value_or_rule | provisional-assumed-by-us → provisional-assumed-by-us |
| PROC-01 | note | decided-by-Randal → decided-by-Randal |
