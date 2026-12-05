# DRAFT, NOT SENT: note to Randal, 2026-12-05 (needs John's "Send")
Reply on the Nov 28 thread 1a1ce43946326354, with the same recipients as the Nov 28 note.
M = measured, E = estimated. All results hold only under the assumed answers Q1–Q5.

Subject: Re: NetMorph results: one correction, and your review questions

Randal,

Thanks for the review doc. First a correction to the Nov 28 note, then answers to the points you raised.

**1. Correction: the "75% cue 6/6" result proves nothing by itself.**
Our completion rule is "≥75% of members fire within 30 ms". A 75% cue meets that rule from the cued cells alone, before any uncued member fires. So the 6/6 at 75% in the Nov 28 note is true by definition. We should have caught this before sending.

We have now counted real completion directly: the fraction of *uncued* members that fire (GABA on), from the same Nov 28 data (M):

| | 75% cue | 50% cue |
|---|---|---|
| G300W_D013 (f2) | 95% of uncued members (range 88–100%) | 95% (88–100%) |
| V2T140 (c2) | 74% (57–86%) | 68% (40–80%) |

So completion is real in both networks. The 50% cue results (G300W 6/6, V2T140 5/6) were never affected, because a 50% cue has to recruit uncued members to pass. From now on we report the uncued fraction next to every cue result.

**2. STDP encoding (your "real test").** (M)
We trained one memory with NES STDP and then tested recall on G300W and V2T140. No weights were set by hand for the members.
- *G300W (100 members):* the learned memory recalls. 50% cue 5/6 complete, with 60–73% of uncued members firing. 25%, single-cell, unrelated and blank cues all stay silent. No caps are exceeded.
- But it misses the preregistered test on the inhibition item: with GABA off, the activity also dies out by itself in ~30 ms. So we cannot show that the inhibitory stop is what ends it. A 2× training dose maxes out the member pairs and leaks on 25% cues (2/6).
- *V2T140 (30 members):* MISS. Members with few member inputs (in-degree 3) cannot learn enough weight. A 50% cue recruits only 7% of uncued members.
- *Method notes:*
  - NES STDP only potentiates.
  - Cells that spike in the same step are processed in index order, so only pairs in one direction learn. We worked around this by cueing cells 0.1 ms apart in a fresh random order per volley. This removes the bias in a control (asymmetry 0.000).
  - No NES source changes were made.

**3. Reference values for a scaled-down CA3.** (proposal; E unless marked)
You are right that we used whole-CA3 numbers as targets for 128–300-cell patches. We propose sorting every tester measure into three groups:
- *A, scale-invariant:* per-cell and per-pair values, which keep the literature value at any size. Examples: dendrite and axon length, synapses per pair, interneuron fraction.
- *B, function-preserving:* set to keep a CA3 function in the patch, then derive p from N.
  - Pyr→Pyr p = d*/(N−1), with the mean recurrent in-degree d* in 18–30. That gives 0.14–0.24 at N = 128 and 0.06–0.10 at N = 300.
  - The lower edge is measured (M): nets at d ≈ 11–13 failed and V2T140 at 17.9 passed.
  - Memory members need ≥6 inputs from other members.
- *C, geometry-limited:* values the disc caps (for example reach in an R200 disc). Set them relative to R, or mark them "not testable".

Under these values, more of our networks pass: E4 goes from 4 to 8 passing measures and G300W from 9 to 10.

The proposal ends with 12 decisions (a)–(l) that only you can make. The full note is SCALED_REFERENCE_PROPOSAL.md. The tester now defaults to the verified CA3 profile and labels each value as verified or unverified.

**4. Your two morphology questions.**
- *Why are the pyramidal dendrites 1.3–3× too long?*
  - Mainly because the pyramidal growth parameters were NetMorph defaults that nobody had tuned to CA3.
  - The NES conversion is not the cause of the reported number. The tester reads one copy, and its numbers match the NetMorph output exactly.
  - A small low-density patch probably also needs somewhat longer dendrites to find partners (E).
  - *Fix, tested (M):* reduce the apical tuft branching `pyr1.tuft.B_inf` from 25 to 10.5. On 3 of 3 seeds (128+27 cells) this gives a mean of 12.1–12.7k µm per cell (median 11.2–11.9k), inside 9.3–15.8k. Interneuron arbors are unchanged.
  - *Side effects of the fix:* Pyr→Pyr p stays at 0.11–0.12, interneuron reach is 379 µm, and the ball index is 5.3–6.3. We have not yet run recall on these networks.
- *Real CA3 interneuron axon reach:*
  - The literature gives about 460–680 µm (Ascoli 2009: 476–680; Tukker 2013: 460–660).
  - Ours is 382 µm, on the short side. The R200 disc caps reach at about 400 µm, so matching it needs a larger disc. That puts reach in group C.

**Files:** all notes and figures are in the shared Drive folder `2026-12-05_netmorph_results`:
- the correction table
- the STDP preregistration, results and figures
- SCALED_REFERENCE_PROPOSAL.md
- the morphology answers
- the dendrite-tuning README

**Questions for you:**
- the scaled-reference decisions (a)–(l);
- whether "weak cues stay silent" means no completion or zero uncued spikes (still open from Nov 28);
- whether the per-pair cap 6.86 nS applies per receptor or to AMPA+NMDA combined (still open from Nov 28).

John
