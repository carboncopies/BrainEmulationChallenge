# Literature parameters for slow mechanisms (CA3-like recurrent assembly)
Method: PubMed abstracts via NCBI E-utilities (2026-11-25). Full text was NOT obtainable for the PNAS/J Neurosci/J Physiol papers
(PMC records returned stubs / EuropePMC 500). Only Fontaine 2014 and Sammons 2024 were read in full text.
Evidence: V-FT full text, V-AB abstract, SEC quoted elsewhere, UNV recalled only (do not cite as verified).

## 1. Tsodyks-Markram STP, excitatory synapses
| Item | Value | Reference | Species/region/cell | Prep/T | Evidence |
|---|---|---|---|---|---|
| U, tau_rec, tau_facil numbers | NOT in abstracts; not found verified | Tsodyks&Markram 1997 PNAS, doi 10.1073/pnas.94.2.719, PMID 9012851 | rat neocortex L5 pyr->pyr | slice | V-AB: "wide range of rates of depression between pairs" (qualitative only) |
| Same | not found verified | Markram,Wang,Tsodyks 1998 PNAS doi 10.1073/pnas.95.9.5323, PMID 9560274 | neocortex pyr->pyr / pyr->IN | slice | V-AB: depression rates and recovery differ per connection; no numbers |
| Network dynamics | numbers not in abstract | Tsodyks,Uziel,Markram 2000 J Neurosci doi 10.1523/JNEUROSCI.20-01-j0003.2000, PMID 10627627 | model | sim | V-AB: random E/I recurrent net with depressing synapses self-organizes population bursts |
| Typical values (U~0.5, tau_rec~800 ms, tau_facil ~ 0 for pyr->pyr; tau_rec~100s ms-1 s) | recalled | the above | neocortex | slice | UNV |
| CA3->CA3 unitary PPF/PPD | PPF max at ISI 70 ms, back to baseline within 500 ms; PPD recovers within 5 s; PPF if 1st EPSC small, PPD if large (release-probability dependent) | Debanne,Guerineau,Gahwiler,Thompson 1996 J Physiol doi 10.1113/jphysiol.1996.sp021204, PMID 9011608 | rat CA3->CA3 and CA3->CA1 pairs | organotypic slice culture | V-AB |
| Heterogeneity | accommodating pyr w/ depressing synapses vs nonaccommodating w/ facilitating+augmentation (no numbers in abstract) | Wang et al 2006 Nat Neurosci doi 10.1038/nn1670, PMID 16547512 | ferret mPFC | slice | V-AB |
| Facilitation theory | numbers not in abstract | Mongillo,Barak,Tsodyks 2008 Science doi 10.1126/science.1150769, PMID 18339943 | model | sim | V-AB, no numbers |
| Guzman 2016 Science (doi 10.1126/science.aaf1836, PMID 27609885) | connectivity/motifs only; no STP numbers in abstract. Sammons 2024 PNAS (PMC10861929, doi not checked) full text: no STP numbers (only inhibitory STDP) | | rat CA3 | slice | V-AB / V-FT: no STP data |
Sammons 2025 eLife: not located. Hippocampal CA3-CA3 U/tau_rec/tau_facil: NOT FOUND.
Recommended sweep: Debanne gives only the timescale (recovery from depression <~5 s; facilitation window ~70-500 ms). tau_rec sweep ~0.2-5 s is bounded by that
verified scale; U values (e.g. 0.2-0.7) are EXTRAPOLATED from unverified recall of neocortical fits. Verify in Markram 1998 / Tsodyks 2000 full text before citing.

## 2. GABA-B slow inhibition
| Item | Value | Reference | Species/region | Prep/T | Evidence |
|---|---|---|---|---|---|
| Late IPSP/C (GABA-B) onset latency | 29 +/- 2 ms | Davies,Davies,Collingridge 1990 J Physiol doi 10.1113/jphysiol.1990.sp018080, PMID 2167975 | rat CA1 pyramidal | slice (T not in abstract); stim in str. radiatum, glutamate blocked, picrotoxin | V-AB |
| Latency to peak | 139 +/- 4 ms | same | same | same | V-AB |
| Duration | 723 +/- 135 ms (390-1730), stimulus-intensity dependent | same | same | same | V-AB |
| Reversal | -93 +/- 2 mV (GABA-A part -75 +/- 2 mV) | same | same | same | V-AB |
| Paired-pulse depression of GABA-B | max at 100-125 ms ISI, gone beyond ~5 s | same | same | same | V-AB |
| Kinetics (fit) | activation tau_m 45.2 ms (4th power); inactivation tau 110.2 ms (w 0.84) and 516.2 ms (w 0.16); Q10 1.82-2.31 | Otis,De Koninck,Mody 1993 J Physiol doi 10.1113/jphysiol.1993.sp019600, PMID 8246190 | rat dentate granule cells (NOT CA1/CA3) | slice, 34-35 C | V-AB |
| Reversal vs K+ | -97.9 mV at 2.5 mM K+o; -73.2 mV at 6.8 mM | same | same | same | V-AB |
| Recruitment | GABA-B needs pooled release from several interneurons (spillover); single-interneuron only if uptake blocked | Scanziani 2000 Neuron doi 10.1016/s0896-6273(00)81069-7, PMID 10774734 | rat hippocampus | slice | V-AB, no numbers |
| Peak conductance (nS) | NOT FOUND (abstracts only). Destexhe&Sejnowski 1995 model kinetics: not retrieved (UNV). |
Recommended sweep: onset 25-30 ms, peak 140 ms, decay/duration ~0.5-0.7 s (Davies CA1) with decay taus ~0.1-0.5 s (Otis DG); E_rev -93 to -98 mV
(range -73..-98 depending on K+o). Conductance sweep is UNSUPPORTED by verified numbers (any nS range is extrapolation). CA3-specific GABA-B kinetics: not found.

## 3. sAHP (CA3 / CA1)
| Item | Value | Reference | Species/region | Prep/T | Evidence |
|---|---|---|---|---|---|
| sAHP duration | "a few seconds" at 30 C; blocked by EGTA/BAPTA, Cd2+, NA, cAMP, carbachol; not by TEA/CTX | Lancaster&Nicoll 1987 J Physiol doi 10.1113/jphysiol.1987.sp016653, PMID 2445972 | rat CA1 pyr | slice, 30 C | V-AB |
| AHP grows with spike number | qualitative (no numbers) | Madison&Nicoll 1984 J Physiol doi 10.1113/jphysiol.1984.sp015378, PMID 6434729 | rat CA1 | slice | V-AB |
| Ca-dep. current, GC rise tau ~0.6 s at -32 mV; reversal -73 +/- 5 mV (3 mM K+) | Brown&Griffith 1983 J Physiol doi 10.1113/jphysiol.1983.sp014624, PMID 6875931 | guinea-pig CA1 and CA3 | slice, 26 C | V-AB |
| CA3 slow IAHP triggered by L-type Ca; amplitude/decay not in abstract | Tanabe,Gahwiler,Gerber 1998 J Neurophysiol doi 10.1152/jn.1998.80.5.2268, PMID 9819242 | rat CA3 | organotypic culture | V-AB, no numbers |
| IAHP overview (IAHP: slow AHP, strong negative feedback) | Storm 1990 Prog Brain Res doi 10.1016/s0079-6123(08)61248-0, PMID 2203097 | rat/guinea-pig CA1, CA3 | slice | V-AB, no sAHP numbers in retrieved text |
Amplitude (nS/pA/mV), decay tau (ms), spikes needed: NOT FOUND verified. Hotson/Prince, Gu/Vervaeke not retrieved.
Recommended sweep: only a timescale is verified: sAHP lasts ~1-several s (30 C), builds with spike count. Decay tau 1-3 s is a mild extrapolation from "a few seconds";
amplitude/conductance sweep unsupported.

## 4. Spike-threshold adaptation
| Item | Value | Reference | Species/region | Prep/T | Evidence |
|---|---|---|---|---|---|
| Threshold variability | 5.7 +/- 1.7 mV (n=22); threshold depolarized if other spikes in prior 1 s; Na-inactivation recovery tau ~1 s (authors' suggestion) | Henze&Buzsaki 2001 Neuroscience doi 10.1016/s0306-4522(01)00167-1, PMID 11483306 (NB: the "spike amplitude in bursts" framing is not this abstract) | rat hippocampal pyramidal (CA1) | in vivo intracellular | V-AB |
| mV per spike | NOT FOUND (not in abstract) |
| Threshold tracking tau | ~260 us mean fitted (model 3-5 ms); Na-inact tau 0.5-3 ms | Fontaine,Pena,Brette 2014 PLoS Comput Biol doi 10.1371/journal.pcbi.1003560, PMID 24722397 | barn owl auditory brainstem (NOT cortex/hippocampus) | in vivo | V-FT; fast, not applicable to per-spike pyr adaptation |
| Na-inactivation drives threshold dynamics (theory) | Platkiewicz&Brette 2011 PLoS Comput Biol doi 10.1371/journal.pcbi.1001129, PMID 21573200 | model/literature | - | V-AB, no numbers |
Recommended sweep: recovery tau ~1 s (Henze, hippocampus in vivo; verified as author's estimate). Per-spike shift in mV: NO verified value (total threshold range ~6 mV bounds it;
any 0.5-3 mV/spike is EXTRAPOLATED). Fontaine's sub-ms/ms taus should not be used for slow adaptation.
