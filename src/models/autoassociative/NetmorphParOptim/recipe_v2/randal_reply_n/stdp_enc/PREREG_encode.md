# PREREG_encode: encode one memory by STDP, then recall it (PLAN ONLY, written 2026-12-04; NOT RUN)

**Status: no sim of this plan has been run. Do not run until John (and Randal's decisions) say go.** Inputs: `BIAS.md` (measured workaround), `overnight/recall/` (frozen recall designs, scorer, runner), `stdp_lif/README.md` (earlier STDP result on other models).

## 1. What the test is for
Randal: hand-set weights do not settle whether the net can store a memory. Recall so far (V2T140 c2 fallback hit, G300W f2/f2x near-pass) used **programmed** member weights. This test replaces the hand-set member block by weights **learned through NES STDP** from a pairing protocol, keeps everything else as in the frozen recall design, and asks the same items 3 and 4 (and 5 caps). A pass means "a grown net stores a 30-100-member memory by STDP and recalls it with an inhibitory stop". A fail with a diagnosed cause (not enough input on low-degree members, over-completion, caps) is also a result.

## 2. Networks and memories (no new growth, no new K)
- **V2T140** `ovg3-V2T140-0000` (155 cells, pyr 27-154, ints 0-26, K30 memory from `spec_V2T140.json`; p 0.1409 fallback, d_min 3, 3 members with d < 6). Cheap, fits the fallback; expected to be the harder net for STDP (low in-degree members).
- **G300W_D013** `ovg1-G300W_D013-0000` (363 cells, pyr 63-362, ints 0-62, K100 memory from `spec_G300W.json`; p 0.0963, d_min 6, 0 members d < 6). The full-band network; the main target.
- Frozen non-member design reused unchanged: V2T140 c2 (family eq2, M 20, b 1.0, pair_rule combined) and G300W f2 (M 14, b 0.75, combined). Member equal-input block T is **not** used (T is what STDP must produce). GABA-off ablation = all GABA pairs weight 0, as before.

## 3. Starting weights: NEAR-ZERO, not random-skewed
All Pyr->Pyr AMPA pairs are programmed to weight 0.01 (about 0.01 x G, <= 0.07 nS per pair) by BatchSetPrePostStrength with full read-back, before training. NMDA (not plastic in NES) and the interneuron pairs are programmed as in the frozen design. Why near-zero: (i) the recall design already runs with near-silent background Pyr->Pyr, so near-zero is the matched baseline; (ii) the grown default 0.2 x G on every pair already puts 3-4 hubs above the 49.5 nS cell cap before any learning (stdp_lif) and gives every cue a diffuse background that confounds "silent for unrelated cues"; (iii) it attributes any memory to STDP alone. A skewed (lognormal, median 0.02) start is more realistic but adds a random-seed confound and is **not** in the budget; it is the first follow-up if near-zero works. A weight of exactly 0 is avoided only to keep the pair visible in read-back; the learning rule is additive so 0.01 and 0 are equivalent for learning.

## 4. Training (STDP on, learning sim)
- Protocol = the BIAS.md workaround **R1**: a volley forces every member once; cells 0.1 ms apart in a fresh random order per volley, Dt 0.1 ms, precise spike times on, SetSTDP true, SetSTD never sent. Never simultaneous (measured: forward-only learning, AI +1.000). Volley interval 150 ms (window <= 10 ms for 100 members). Only the memory members are forced; no other forced input. Spikes outside the member set (secondary and non-forced) are recorded and reported (BIAS: ~32 extra spikes per volley at 100 members).
- Inhibition during training: frozen design on (interneurons driven by Pyr->Int AMPA M, GABA b). Pyr->Int AMPA is plastic in NES and may move during training: its drift is recorded; **the test sim reprograms Pyr->Int and all GABA/NMDA to the frozen design values**, so the stopping mechanism is exactly the frozen one (stated disclosure; not hidden). Only the member Pyr->Pyr AMPA weights are transferred from training.
- No STD (SetSTD never sent). No NES source change.
- **Dose.** Number of volleys N is the one learning knob (potentiation-only, saturates at G per pair). Primary dose is fixed **before the first training sim** in an Addendum A after a read-only dry check (connectome dump on a loaded model, no run, not a counted sim): it computes, from as-built G and NMDA and the memberships, (a) the saturated per-member input S_i = sum over member partners of min(G, 6.86 - NMDA) and (b) the rate 0.0048 per volley x (window-corrected, 0.0035-0.0048) to pick N so that the median member input reaches the frozen design's T band (V2T140 c2 T 41, G300W f2 T 31) without more than 10 % of pairs saturated. Rough expectation: V2T140 N about 150-300; G300W N about 250-450 (about 40-70 s simulated). Secondary dose = 2 x primary (diagnostic only). No dose choice after seeing any recall result.
- **Caps during training cannot be enforced** (NES clamps weight at 1 = pair G, no cap on pair or cell sum; stdp_lif saw 1-5 learned pairs above 6.86 nS and 3-4 -> 6-7 members above 49.5 nS per cell). So caps are enforced at **transfer** (below) and training-sim violations are reported as an NES limitation.

## 5. Transfer to the test sim (mechanical, preregistered, no tuning)
After training: read all AMPA weights. For every Pyr->Pyr pair whose weight moved > 1e-4 set the test-sim AMPA = weight x G. Then apply, in this order: (1) pair rule: AMPA + NMDA <= 6.86 nS per pair via the existing `trim_combined` (AMPA trimmed to 6.86 - NMDA); (2) cell rule: any cell whose excitatory input (AMPA + NMDA, all Pyr->Pyr) exceeds 49.5 nS gets its incoming learned AMPA scaled by 49.5 / total (down only). No other equalization, no per-member gain, no rescaling by recall performance. Test sim: STDP off (SetSTDP false), Dt 0.1 ms, read-back audit with `readback.json` on every counted sim (pair AMPA + NMDA <= 6.86, per-cell total <= 49.5, SetSTD = 0, as in `rc_run.py`). Learned weights reported before and after trimming (how much the caps cut).

## 6. Recall test (same items as the goal)
Events as the recall confirm protocol (`make_events`): 1 full cue, 6 x 75 %, 6 x 50 %, 6 x 25 %, 4 single-cell, 4 unrelated, 2 blank, 3 s spacing, held-out cues (cue subsets fixed by a seed written in Addendum A; training uses all members, so every cue is "held out" in the sense of subset, as in the earlier confirm). Scoring: complete = >= 75 % of members within 30 ms; end = last pyramidal spike <= 50 ms and none 100-2500 ms; 25 % "recruit" = any uncued member spike (strict). Scorer: `rc_score.py` (cross-check) and W3's scorer as the record.
Per network and dose: test pair GABA-on / GABA-off in parallel, same learned transfer.

## 7. Pass / fail rules (set before any run)
Item 3 (recall): PASS = 75 % cue >= 5/6 complete-and-end; 50 % cue >= 3/6 complete-and-end; 25 % cue, single, unrelated all silent (strict, 0 uncued member spikes in every event: 6/6, 4/4, 4/4); blank 0 spikes (2/2). FALLBACK = same but 25 % cue >= 5/6 silent with the leak documented.
Item 4 (stop): GABA-off: >= 80 % of completing events still active at 100-450 ms; GABA-on: causal chain (first interneuron spike after the first pyramidal spike and before the last, window <= 30 ms) >= 80 % of completing events.
Item 5 (caps): zero pairs over 6.86 nS combined, zero cells over 49.5 nS in the **test** sim (post-transfer); training-sim exceedances reported, not a fail by themselves.
Bias gate (diagnostic, must hold for the encode to count as unbiased): AI of learned member-pair weight gain (forward vs backward) |AI| < 0.20 (clean pairs < 0.15) in the training sim; if it fails, the result is "bias not removed", not a recall verdict.
Items 1, 2 are unchanged from the grown nets (V2T140 reach/length pass, p 0.1409 fallback; G300W full band).
"Goal hit by STDP": G300W primary dose passes items 3, 4, 5 and the bias gate. "Fallback": V2T140 (or G300W with the 25 % fallback) does. A fail is reported with its mechanism (see predictions).
Honest limits that always accompany a pass: forced-spike training (LIFtest-style, not an environmental stimulus); one memory; one network at a time; near-zero start; Pyr->Int reprogrammed at test; the deterministic simulator gives one trial per cue set (rates over cue subsets, not repeated trials).

## 8. Sims and budget (counted)
| net | sim | count |
|---|---|---|
| V2T140 | train primary dose; train 2 x dose (diagnostic); train **biased simultaneous volley control** at the primary dose (the LIFtest-style protocol, to show the bias costs recall; one test, GABA-on only) | 3 |
| V2T140 | test GABA-on/off for primary and secondary; test control GABA-on | 5 |
| G300W | train primary; train 2 x dose | 2 |
| G300W | test GABA-on/off for primary and secondary | 4 |
Total 14 sims, one attempt each (no re-tuning, no repeats except infrastructure failures, reported). If the primary dose fails on the cap rule trivially (a mechanical error in transfer), one mechanical repair run is allowed and logged. An addendum would be needed for anything else.

## 9. Predictions (confidence)
P1 Bias gate holds (|AI| < 0.20) in all R1 training sims (80%).
P2 Biased control (simultaneous volley) trains forward-only: AI > 0.9 in the training sim, and the control's 75 % cues complete <= 2/6 (75%).
P3 V2T140 primary: 75 % cues complete >= 5/6: 30 %. Reason: d_min 3 members cannot receive more than 3 x 6.86 = 20 nS even saturated, and 9/30 members already rarely fire under the hand-set block.
P4 G300W primary: 75 % cues complete >= 5/6: 45 %; 50 % cues >= 3/6: 25 %. Reason: d_min 6 gives 41 nS maximum per member and f2 needed T 31, but learned inputs are unequal (water-filling is what made the hand-set design work).
P5 Over-completion: a 25 % cue recruits an uncued member in >= 1 event in G300W primary: 55 % (saturated hubs ignite from small cues; the frozen f2 already leaked once at T 31).
P6 When completion occurs, the inhibitory stop works: GABA-on chain >= 80 % (60 %) and GABA-off >= 80 % still active (65 %), as in the hand-set designs.
P7 Test-sim caps: transfer trims >= 1 pair above 6.86 combined in each net (70 %) and >= 1 cell above 49.5 (60 %); zero violations after trimming (95 %, mechanical).
P8 Pyr->Int AMPA moves during training by > 10 % of design in at least one pair (60 %).
P9 Secondary dose (2 x): more leak, higher 25 % recruit than primary (60 %).
P10 Goal hit by STDP (G300W passes items 3, 4, 5 and the bias gate in the primary dose): 15 %. At least one net reaches FALLBACK or better: 30 %. Most likely outcome: recall of 75 % cues partially works, a 50 % cue fails, with a diagnosable cause (input shortfall on low-degree members and/or unequal input).
P11 No weight decrease > 0.001 anywhere (85%; the rule is potentiation-only).

## 10. Compute estimate
Wall time per simulated second at Dt 0.1: V2T140 about 7-11 s (BIAS runs: 74 s for a 6.3 s sim), G300W about 75-115 s (recall). 
- V2T140: 3 training sims (N 150-300 x 0.15 s = 22-45 s simulated: 4-8 min each) + 5 tests (29 events x 3 s + 20 ms = 107 s simulated: about 10-15 min each) = about 1.5 core-hours.
- G300W: 2 training sims (250-450 volleys = 40-70 s simulated: 1-2 h; 2 x dose: 2-4 h) + 4 tests (107 s simulated: about 2-3 h each) = about 16-20 core-hours.
- Total about 18-22 core-hours (1 core per NES sim), wall time about 6-8 hours with the G300W chain serial per dose (train then test) and doses in parallel. Peak 8 simulations at once, <= 8 cores (budget 24), RAM about 10-15 GB per G300W instance, <= 4 instances: < 60 GB (checked live; stop if > 50 GB). If wall time is too long, switch training to Dt 1.0 with the 1 ms random chain (C4: AI -0.03, rate 0.34, window = number of members ms, so about 10x cheaper per sim-second but 3-10x more volleys); that fallback is a deviation that needs an addendum before the run.
Ports: own instances on 8260, 8270, 8280, 8290 (+2 for NES); 8200-8212 were used by the bias instances (stopped), 8230-8252 belong to someone else, never 7999/8000/8001. Instances stopped by verified PID when done.

## 11. What is explicitly not done here
No STD. No NES source change. No tuning of M/b/T on learned weights. No forced input at test. No second memory (capacity is a follow-up). No claim about learning from natural activity (forced pairing only).

## Addendum A (2026-12-04, GO from John; written after the read-only dry check and before the first training sim)
Dry check (`dry_check.py`, connectome dump of the loaded model, sim deleted, no run, not counted; `dry_V2T140.json`, `dry_G300W.json`). As built:
| | V2T140 K30 | G300W K100 |
|---|---|---|
| member AMPA pairs | 450 (mean d 15, min 3, 3 with d<6) | 2,497 (mean d 25, min 6) |
| pair G: median / mean; pairs with G > 6.86 | 1.96 / 2.38 nS; 26 | 0.98 / 1.29 nS; 0 |
| saturated member input S_i = sum min(G, 6.86 - NMDA): min / p10 / median / max | 3.9 / 6.7 / 18.6 / 161.6 nS | 5.9 / 10.7 / 23.5 / 159.7 nS |
| as-built pairs over 6.86 combined | 0 | 0 |
**Consequence (stated before any run):** even fully saturated, STDP can give the median member only 18.6 (V2T140) / 23.5 nS (G300W), below the frozen hand-set blocks (T 41 / 31, which programmed pairs above their own G); the weakest members get 3.9 / 5.9 nS. The hubs (max about 160 nS) must be cut to 49.5 at transfer. So an input shortfall on 50 % cues is the expected failure mechanism.
**Dose rule applied** (PREREG section 4): target fraction f* = min(0.9, T_design / median S_i) = 0.9 in both nets (T_design above the median S); rate per volley per direction from BIAS.md R1/R3 (clean pairs: 0.0050 for K30 (window 3 ms), 0.0047 for K100); N = ceil((f* - 0.01) / rate / 10) x 10 = **180 (V2T140)** and **190 (G300W)** primary; secondary = 2 x = **360 / 380**. All member pairs gain at the same expected rate in R1, so they saturate together; the "<= 10 % pairs saturated" condition cannot be met separately and is replaced by f* = 0.9 (disclosed).
**Fixed choices (hash `frozen/enc_config.sha` over `enc_config.json`, written now):** init Pyr->Pyr AMPA weight 0.01 (all pairs); R1 training, 150 ms between volleys, 0.1 ms chain, Dt 0.1; chain order seed crc32('enc-train-NET-PROTO'); cue keys ON28EV- (V2T140) and ON28EG- (G300W), the same events for every sim of a network (rc_lib.make_events, confirm protocol, held-out cue subsets); ports 8200/8205/8210; cores 8 total (E1 48-50, E2 51-53, E3 54-55); RAM rule: `free -g` available >= 25 GB before each launch.
**Interpretation fixed here:** Pyr->Pyr NMDA stays as built (non-plastic, mean 0.25 / 0.13 nS per member pair), not the frozen block's NMDA = r x AMPA, so no member excitation is hand-set. Interneuron cap scaling, Pyr->Int AMPA (M, equal member drive), GABA (b) and the non-member-pyramid cap scaling come from `eq2_tables` of c2 / f2 unchanged. Sim order: tests need the training output, so each net runs train -> test; training sims run first.
**Updated predictions in light of the dry check** (added before running; the section 9 list stays): P3 V2T140 75 % >= 5/6 now 15 %; P4 G300W 75 % >= 5/6 now 30 %, 50 % >= 3/6 now 10 %; P10 goal hit by STDP now 5 %, fallback 12 %.
