# Group D: CA3 pyramidal and PV basket cell intrinsic parameters

Evidence codes: V-FT = full text read; V-AB = abstract only; SEC = secondary; UNV = unverified/not read; MODEL = model parameter.
"Read" legend: [local] = full-text XML downloaded (NCBI efetch) and grepped; [WF] = full text read via WebFetch LLM extraction (quotes as returned; not independently re-checked, treat as needing a spot check).
SD = SEM*sqrt(n) where source gives SEM (marked "d"). Full machine-readable detail: entries_D.json.

## (a) CA3 pyramidal cells

| Parameter | Mean +/- spread (n) | Range | Prep / temp | Reference | Ev. | Exact quote | Location | Our model / inside? |
|---|---|---|---|---|---|---|---|---|
| Vrest | -56.9 +/- 0.7 SEM (41), SD ~4.5 d | n/a | in vivo anesth. rat P27-31 | Kowalski 2016 Hippocampus, doi 10.1002/hipo.22550, PMID 26605995 [local] | V-FT | "-56.9 +/- 0.7 mV in CA3 pyramidal neurons" | Results, Table 1 | -70: below this, but see next rows |
| Vrest | -60.5 +/- 5.4 (43) | n/a | slice CA3b rat, 34-35 C | Hemond 2008 Hippocampus, doi 10.1002/hipo.20404, PMID 18189311 [WF] | V-FT | "Resting potential for these cells was -60.5 +/- 5.4 mV (n=43)." | Results | -70 = 1.8 SD below mean; marginal |
| Vrest | -75 +/- 1 (n~95?) | n/a | slice Wistar rat, 32 C | Brown & Randall 2009 J Physiol, doi 10.1113/jphysiol.2008.167007, PMID 19171653 [WF] | V-FT | "-75 +/- 1 mV" | Table 1 | -70 inside overall literature span (-57 to -75); ok |
| Vrest | window -76 to -58 | inclusion criterion | slice SD rat, 34 C | Eom 2025, PMID 40538127 [local] | V-FT | "RMP ranging from -76 to -58 mV" | Methods | inside |
| Input resistance | 186 +/- 8 SEM (41), SD ~51 d | n/a | in vivo | Kowalski 2016 | V-FT | "Input resistance (MOhm) 186 +/- 8 (41)" | Table 1 | 100 = 1.7 SD low |
| Input resistance | 126 +/- 8 (35) (type unstated) | ~5-fold across cells | slice CA3b | Hemond 2008 [WF] | V-FT | "RN were 61.4 +/- 4.0 ms and 126 +/- 8 MOhm (n=35)" | Results | inside |
| Input resistance | 167 +/- 4 (n~95?) | n/a | slice 32 C | Brown & Randall 2009 [WF] | V-FT | "167 +/- 4 MOhm" | Table 1 | inside (low end) |
| Input resistance | 135 +/- 14 SEM (14) | n/a | organotypic culture 29 C | Rama 2017 Sci Rep (PMC5428268) [local] | V-FT | "from 135 +/- 14 to 130 +/- 14 MOhm, n = 14" | Results | inside |
| Tau_m | 50 +/- 4 SEM (9), SD ~12 d | n/a | in vivo | Kowalski 2016 | V-FT | "Membrane time constant (ms) 50 +/- 4 (9)" | Table 1 | 10 ms = ~3 SD below: OUTSIDE |
| Tau_m | 61.4 +/- 4.0 (35) | single cells 22-45 ms | slice CA3b | Hemond 2008 [WF] | V-FT | "tau_m ... 61.4 +/- 4.0 ms" | Results | 10 ms: OUTSIDE |
| Capacitance | 240 +/- 15 SEM (14), SD ~56 d | n/a | organotypic, 29 C | Rama 2017 [local] | V-FT | "from 240 +/- 15 to 237 +/- 15 pF, n = 14" | Results | 100 pF: OUTSIDE (culture caveat; no acute-slice Cm found) |
| Threshold | -42.3 +/- 0.4 SEM (41), SD ~2.6 d | n/a | in vivo | Kowalski 2016 | V-FT | "AP voltage threshold (mV) -42.3 +/- 0.4 (41)" | Table 1 | -50 base: below by ~3 SD |
| Threshold | -44.64 +/- 1.43 SEM (7) | n/a | slice SD rat 34 C | Eom 2025 [local] | V-FT | "AP threshold ... -44.64 +/- 1.43" | Results | marginal |
| Threshold | -58.1 +/- 0.3 | n/a | slice 32 C | Brown & Randall 2009 [WF] | V-FT | "-58.1 +/- 0.3 mV" | Table 1 | -50 sits between studies (-42 to -58): inside literature span |
| Spike peak/amp | peak +29.0 +/- 0.5; width at 0 mV 0.57 ms | n/a | slice | Brown & Randall 2009 [WF] | V-FT | "29.0 +/- 0.5 mV" | Table 1 | +30 inside |
| Spike amp / half-width | 62 +/- 1 (41) from threshold; 0.72 +/- 0.02 ms | n/a | in vivo | Kowalski 2016 | V-FT | "AP half-duration (ms) 0.72 +/- 0.02 (41)" | Table 1 | peak ~ -42+62 = +20 mV in vivo; ours +30 slightly high |
| fAHP | 3.1 +/- 0.4 SEM (6) in vivo; 10.2 +/- 0.5 (43) slice | n/a | above | Kowalski 2016; Hemond 2008 [WF] | V-FT | "fast AHP (mV) 3.1 +/- 0.4 (6)"; "fAHP: 10.2 +/- 0.5 mV" | Table 1; Results | model gives conductance (3 nS), no voltage; AHP depth not directly comparable |
| mAHP / sAHP amplitude | I_sAHP 67.0 +/- 8.0 pA (n not extracted), mouse CA3 PC | n/a | slice, VC: 200 ms step to 0 mV from -50 | Nair 2023 (PMC10504484) [local] | V-FT | "WT = 67.0 +/- 8.0pA" | Results Fig 3A | ~1.7 nS at -90 mV reversal (our derivation) for a 200 ms depolarization: same order as our sAHP cap 2 nS |
| mAHP / sAHP decay tau | not found in any opened CA3 primary text (Oh 2016 PMC4899460 figures only; Hemond mAHP qualitative) | n/a | | | UNV | | | GAP |
| Adaptation | ISI slope 0.34 +/- 0.04 (43), range -0.03 to 0.80; 37% regular, 46% delayed, 17% burst | | slice | Hemond 2008 [WF] | V-FT | "mean 0.34 +/- 0.04, n = 43" | Results | model ratio not stated here |
| ADP / bursts | ADP 15.2 +/- 0.5 mV (95), bursts of 2-5 spikes >100 Hz | | slice 32 C | Brown & Randall 2009 [WF] | V-FT | "ADP amplitude 15.2 +/- 0.5 mV" | Table 1, Abstract | model has no ADP: MISSING |
| ADP / CSB | ADP_AP 5.6 +/- 0.4 SEM (13); slow ADP ~20-70 ms; CSB propensity heterogeneous (CA3a>CA3c) | 20-70 ms | slice 32-34 C | Raus Balind 2019 Nat Commun, doi 10.1038/s41467-019-09767-w [local] | V-FT | "prolonged ADP of variable duration (~20-70 ms ...)" | Results Fig 1,3 | missing |
| In vivo bursts | 4.18 +/- 0.34 spikes/burst (34), ISI 7.8 +/- 0.57 ms evoked; spontaneous 86.5 +/- 2.4% bursts, ISI 4.9 ms | | in vivo | Kowalski 2016 | V-FT | "Spikes per burst 4.18 +/- 0.34 (34)" | Table 1 | model refractory 2 ms; ISI ok |
| Refractory period | not found | | | | UNV | | | GAP |

## (b) CA3 PV+ basket cells / fast-spiking

| Parameter | Value | Prep / temp | Reference | Ev. | Quote | Location | Our model / inside? |
|---|---|---|---|---|---|---|---|
| Rin | CA3 PV+BC median 42.12 (IQR 33.22-51.80), n~16 inferred | mouse BAC-PV-eGFP, 30-32 C | Kohus 2016 J Physiol, doi 10.1113/JP272231, PMID 27038232 [WF] | V-FT | "Input resistance (Mohm) 42.12 (33.22, 51.80)" | Table 2 | 100: OUTSIDE (IQR); about 2x |
| Rin | DG BC 76.6 +/- 19.4 SD (5) FALLBACK | rat P18-26 slice 31-33 C | Degro 2022 Hippocampus, PMID 35171512 [local] | V-FT | "BC (5) -60.5 +/- 8.8 76.6 +/- 19.4 128.8 +/- 29.8 10.3 +/- 2.1" | Table 3 | 100 = 1.2 SD high; inside |
| Tau_m | CA3 PV+BC median 7.20 (5.75-10.20) | as above | Kohus 2016 [WF] | V-FT | "7.20 ms (5.75, 10.20)" | Table 2 | 10 ms at upper edge of IQR; inside |
| Tau_m | DG BC 10.3 +/- 2.1 (5) | | Degro 2022 | V-FT | same row | Table 3 | inside |
| Capacitance | DG BC 128.8 +/- 29.8 pF (5); CA3 not reported | | Degro 2022 | V-FT | same row | Table 3 | 100 inside |
| Vrest | DG BC -60.5 +/- 8.8 (5); CA3 not reported | | Degro 2022 | V-FT | same row | Table 3 | -70 = 1.1 SD below; inside |
| Threshold | CA3 PV+BC -41.78 (IQR -43.43 to -39.17); DG BC -35.3 +/- 3.4 | | Kohus 2016 [WF]; Degro 2022 | V-FT | "Voltage threshold: -41.78 mV (-43.43, -39.17)" | Table 2 / Table 4 | -50: OUTSIDE (8 mV too low) |
| Spike amp / width | CA3 amp 51.3 (45.5-67.2) mV, half-width 0.26 (0.25-0.33) ms; DG 51.5 +/- 12.5, 0.36 +/- 0.08 | | Kohus; Degro | V-FT | "AP half-width: 0.26 ms (0.25, 0.33)" | Table 2 / 4 | model peak +30 (width not specified); check width |
| fAHP | CA3 14.93 (12.63-16.74) mV, duration 1.39 ms; DG -18.6 +/- 2.3 mV | | Kohus; Degro | V-FT | "AHP amplitude (new method): 14.93 mV (12.63, 16.74)" | Table 2/4 | model fAHP decay 30 ms vs measured ~1.4 ms: OUTSIDE for interneurons |
| mAHP / sAHP | DG BC: none reported; CA3 PV BC not found | | Degro | V-FT/UNV | | | GAP (model's 300 ms sAHP unsupported for PV BC) |
| Adaptation | CA3 PV+BC accommodation 2.76 (1.38-3.47) (definition unverified); DG ISI ratio first/last 1.20 +/- 0.30 | | Kohus; Degro | V-FT | "Spike frequency accommodation: 2.76 (1.38, 3.47)" | Table 2/4 | model has adaptation; PV BCs near 1: tension |
| Papp 2013 (CA3 PV BC vs AAC) | numbers not obtained | | Hippocampus doi 10.1002/hipo.22147 PMID 23733415 | V-AB | "BCs had lower threshold ... lower input resistance, narrower AP and afterhyperpolarization than AACs" | Abstract | UNV |
| Bartos 2002, Lien & Jonas 2003 | not read (403/captcha, EPMC 500; not circumvented) | | PMC130614, PMC6742035 | UNV | | | |
| Bezaire 2016 / Ecker 2022 | CA1 models; PVBC Rin/tau/threshold only in figures, no numbers extracted | | eLife 5313080 | MODEL | | | |
| NeuroElectro | site unreachable | | | SEC | | | |

## Summary (our parameters outside the measured range)
1. Pyramidal tau_m 10 ms is far outside (50-61 ms in vivo and slice); Cm 100 pF vs 240 pF (organotypic only) and Rin 100 vs 126-186 MOhm are low (Rin marginal, same-sign error explains tau).
2. Pyramidal threshold -50 mV is 5-8 mV more hyperpolarized than in vivo/Eom (-42 to -45) but within the cross-study span (-42 to -58); Vrest -70 within span (-57 to -75) but at the hyperpolarized side of in vivo.
3. PV BC threshold -50 is outside (-36 to -42); Rin 100 is above CA3 PV BC (42, IQR 33-52) though inside DG BC; tau 10 ms and Cm 100 pF are inside.
4. fAHP decay 30 ms and slow adaptation do not match PV BCs (fAHP ~1.4 ms, ratio ~1.2-2.8); and the model has no ADP/complex-spike bursting for CA3 pyramids (ADP 5-15 mV, 20-70 ms, bursts of 2-5 spikes >100 Hz).
5. Gaps: no CA3 sAHP/mAHP decay tau, no refractory period, no CA3 PV BC Cm/Vrest, Papp 2013/Bartos 2002/Lien&Jonas 2003 unread; Hemond, Brown&Randall and Kohus values were read via WebFetch (spot check advised).
