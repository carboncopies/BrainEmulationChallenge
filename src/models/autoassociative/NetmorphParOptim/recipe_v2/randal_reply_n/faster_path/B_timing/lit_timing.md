# CA3 timing targets — literature bounds for spiking-model tuner

Method (2026-11-25): Europe PMC REST search (IDs/DOIs); NCBI efetch db=pubmed (abstracts); Europe PMC fullTextXML and NCBI BioC pmcoa for full text.
Full text read: Buzsaki 2015, Ellender 2010, Raus Balind 2019, Ecker 2022, Mizuseki & Buzsaki 2013, Kajikawa 2022.
The PMC API withholds full-text bodies for Schlingloff 2014, Hajos 2013, Hajos 2004, Bartos 2002 and Csicsvari 1999, so these are cited at abstract level only.
Pouille & Scanziani, Csicsvari 1998/2000/2003, Geiger 1997, Miles 1990 and Kohus 2016 are paywalled, so they are also abstract level.
Evidence levels: V-FT = number read in full text (location given); V-AB = number in the abstract (phrase quoted); UNV = recalled or secondary, not verified.

## 1. Sharp-wave / SWR event duration
| item | value | unit | reference | species/region/prep | evidence |
|---|---|---|---|---|---|
| SPW duration, CA1 str. radiatum | 40–100 | ms | Buzsaki 2015 Hippocampus, doi:10.1002/hipo.22488, PMID 26135716 | rat/mouse CA1, in vivo (review) | V-FT (Introduction, "SPWs are large amplitude negative polarity deflections (40–100 ms)") |
| SWR duration, mode | ~50 | ms | Buzsaki 2015 (citing Nguyen 2009; Sullivan 2011) | rat CA1, in vivo | V-FT ("transient nature (mode: 50 ms in the rat)"); primary sources UNV |
| Ripple episode duration | 40–100 | ms | Ecker 2022 eLife, doi:10.7554/eLife.71850, PMID 35040779 (Discussion, citing O'Keefe; Buzsaki; Ylinen) | rat CA1, in vivo | V-FT (secondary citation) |
| CA3 SW duration | 123.7 ± 2.5 SEM (range 46–518) | ms | Ellender 2010 J Neurosci, doi:10.1523/JNEUROSCI.3962-09.2010, PMID 20427657, Table 1 | rat CA3, acute slice, interface, 32 °C, 4.25 mM K+/3 mM Ca2+ | V-FT (Table 1) |
| CA3 ripple duration in slice | 122.2 ± 10.7 | ms | Ellender 2010, Table 1 | same | V-FT |
| CA3 SW rise time (20–80 %) / time to peak / half-decay | 39.9 / 63.5 / 28.6 | ms | Ellender 2010, Table 1 | same | V-FT |
| Pre-SWR build-up of EPSC/IPSC rate | begins 50–100 ms before event | ms | Schlingloff 2014 J Neurosci, doi:10.1523/JNEUROSCI.0867-14.2014, PMID 25143618, as summarised in Buzsaki 2015 | mouse CA3 slice | V-FT (Buzsaki 2015 text); Schlingloff abstract: "gradual, exponential buildup" (V-AB, no number) |
| Developmental GDP duration (do NOT use for adult) | 200–1000 | ms | Buzsaki 2015 | neonatal | V-FT |

## 2. Pyramidal firing during an SPW / population event
| item | value | unit | reference | species/region/prep | evidence |
|---|---|---|---|---|---|
| Fraction of CA3 PCs that fire during slice SWs | 13.2 % (7/53); these fired in only 6.4 ± 3.0 % of SWs | % | Ellender 2010, Results ("Only 7 out of 53 ... fired") | rat CA3 slice, 32 °C | V-FT |
| Spikes per participating CA3 PC per SW in slice | single AP ("fired single action potentials in phase with a sharp wave") | APs | Ellender 2010, Results | same | V-FT |
| CA3 PC spiking during slice SWRs | "only a small portion of pyramidal cells was found to spike"; dominant input is inhibitory | — | Hajos 2013 J Neurosci, doi:10.1523/JNEUROSCI.5729-12.2013, PMID 23843535 | mouse CA3 slice | V-AB |
| CA3 synchrony needed to drive CA1 | ">10% of the CA3 within a 100 ms window" | % / ms | Csicsvari 2000 Neuron, doi:10.1016/S0896-6273(00)00135-5, PMID 11144366 | rat CA3/CA1, in vivo | V-AB |
| Fraction of CA1 PCs firing per ripple (examples) | 0.09–0.16 | fraction | Mizuseki & Buzsaki 2013 Cell Rep, doi:10.1016/j.celrep.2013.07.039, PMID 23994479, Fig. 5A legend | rat CA1, in vivo | V-FT (CA1 only; skewed/lognormal distribution) |
| In vivo burst definition (CA1/CA3) | ≥3 spikes with ISI <8 ms (also checked with <6 ms) | ms | Mizuseki & Buzsaki 2013, Results/Fig. 2 | rat CA3/CA1, in vivo | V-FT (an analysis definition, not a measured ISI) |
| CA3 "super-bursters" (>50 % of spikes in bursts) | 4.1 % (SWS), 0.9 % (immobility) | % of cells | Mizuseki & Buzsaki 2013 | rat CA3, in vivo | V-FT |
| CA3 complex-spike burst (CSB) | ≥2 APs of decreasing amplitude riding on an ADP of ~20–70 ms; CSB propensity higher in CA3 than CA1 and heterogeneous | APs; ms | Raus Balind 2019 Nat Commun, doi:10.1038/s41467-019-09767-w, PMID 31015414, Results/Fig. 1 | rat CA3 slice, 32–34 °C, somatic current steps | V-FT |
| Within-burst ISI, CA3 CSB | ~3–8 (typical 4–6) | ms | Kandel & Spencer 1961 (PMID 13751138); Wong & Prince 1978 (PMID 728808) | cat / guinea-pig | UNV (no abstract text; no full text read) |

## 3. Interneuron (PV basket) timing relative to pyramidal firing
| item | value | unit | reference | species/region/prep | evidence |
|---|---|---|---|---|---|
| Disynaptic (feedback) IPSP latency after a single CA3 PC spike | "as short as 3 ms" | ms | Miles 1990 J Physiol, PMID 2231426 | guinea-pig CA3, paired slice recordings | V-AB |
| PC spike → interneuron spike interval | "as short as 2.5 ms"; transmission probability up to 0.6 | ms | Miles 1990 | same | V-AB |
| Unitary PC→IN EPSP time to peak | 1.5–4 (amplitude 1–4 mV) | ms | Miles 1990 | same | V-AB |
| Pyramidal→interneuron monosynaptic peak in vivo | "significant (<3 ms) peaks in the cross-correlogram"; p up to 0.6 | ms | Csicsvari 1998 Neuron, PMID 9697862 | rat CA1, in vivo | V-AB |
| CA3 PC → CA3/CA1 IN monosynaptic latency in vivo | "latencies indicative of monosynaptic connections" (no number) | — | Csicsvari 2003 Neuron, PMID 12546825 | rat CA3, in vivo | V-AB |
| PV/perisomatic IN spike delay after pyramidal spike (gamma) | 1.97 ± 0.95 ms after the field negative peak; pyramidal spikes at 0.03 ± 0.65 ms; dendritic INs 4.3 ± 1.1 ms | ms | Hajos 2004 J Neurosci, doi:10.1523/JNEUROSCI.2113-04.2004, PMID 15483131 | rat CA3 slice, carbachol, 30 °C | V-AB |
| Feed-forward inhibition delay → somatic integration window | "very narrow (less than 2 milliseconds)" | ms | Pouille & Scanziani 2001 Science, PMID 11498596 | rat CA1 slice | V-AB |
| Recurrent somatic inhibition onset after a PC spike train | "time-locked with submillisecond precision to the onset" | — | Pouille & Scanziani 2004 Nature, PMID 15170216 | rat CA1 slice | V-AB |
| PC→PV EPSP half-duration; conductance kinetics | 4 ms half-duration; "submillisecond rise and decay" | ms | Geiger 1997 Neuron, PMID 9208867 | rat (DG/CA3 principal→BC) slice, 34 °C | V-AB |
| Model PC→PVBC: τr / τd / delay | 1 / 4.1 / 0.9 | ms | Ecker 2022, Table 3 (literature-derived) | model of mouse CA3 | V-FT (model parameter, not a measurement) |

## 4. GABA-A IPSC kinetics, PV → pyramidal
| item | value | unit | reference | species/region/prep | evidence |
|---|---|---|---|---|---|
| PVBC→PC τrise / τdecay / delay | 0.3 / 3.3 / 1.1 | ms | Ecker 2022, Table 3 (from Bartos 2002 and others) | model of mouse CA3 | V-FT (model parameter) |
| PVBC→PVBC τrise / τdecay / delay | 0.25 / 1.2 / 0.6 | ms | Ecker 2022, Table 3 | model | V-FT |
| BC→BC unitary IPSC decay, CA3 | 1.2 (DG 2.5; CA1 1.8) | ms | Bartos 2002 PNAS, doi:10.1073/pnas.192233099, PMID 12235359 | mouse PV-EGFP slices, 33–34 °C | V-AB |
| BC→PC IPSC decay vs BC→BC | BC→PC "significantly" slower (no value in abstract) | — | Bartos 2002 | same | V-AB (qualitative); BC→PC ~3–5 ms is UNV |
| CA3 PV→PC unitary IPSC kinetics; frequency-dependent depression | no number in abstract | — | Kohus 2016 J Physiol, doi:10.1113/JP272231, PMID 27038232 | mouse CA3 slice | V-AB (qualitative) |
| Time for perisomatic inhibition to suppress firing | not found as a number; ripple-phase spiking constrained to ~2.5–3 ms windows at the trough (CA1) | ms | Buzsaki 2015 ("temporal overlap of action potentials around the trough ... (2.5–3 ms)") | CA1 in vivo | V-FT (proxy) |

## 5. Recovery / refractoriness after a population event
| item | value | unit | reference | species/region/prep | evidence |
|---|---|---|---|---|---|
| CA3 SW incidence in slice | 1.5 (range 0.35–2.3), i.e. a mean interval of ~0.67 s | Hz | Ellender 2010, Table 1 | rat CA3 slice, 32 °C | V-FT |
| In vivo SPW occurrence | 0.1–3 Hz | Hz | Ellender 2010, Introduction | rat, in vivo | V-FT (secondary) |
| Inter-SWR interval distribution | "strongly skewed"; SWRs "initiated through a combined refractory and stochastic mechanism" | — | Schlingloff 2014 (V-AB); Buzsaki 2015 (V-FT) | mouse CA3 slice / in vivo | V-AB / V-FT, no minimal interval read |
| Post-SWR hyperpolarisation | present, reverses at ~−80 mV, attenuates evoked spikes (likely GABA-B/K+) | mV | Buzsaki 2015 (Fig. 9, citing English 2014 PMID 25471587) | mouse CA1, in vivo intracellular | V-FT; English 2014 V-AB ("followed by a prominent afterhyperpolarization and spike suppression") |
| Window after a single PV/PTI burst before SW incidence rises | SWs suppressed during stimulation; incidence enhanced up to 1.5 s after | s | Ellender 2010, Results/Fig. 6–7 | rat CA3 slice | V-FT |
| CA3 inhibition builds before awake ripples | progressive hyperpolarisation of CA3 PCs; DG/CA1 depolarise ~100 ms before | ms | Kajikawa 2022 eLife, doi:10.7554/eLife.69596, PMID 35819409 | mouse, awake in vivo whole-cell | V-FT (abstract and results) |
| Minimal inter-SWR interval / refractory duration | ~100–200 ms minimum; excitability back by ~0.5–1 s | ms | Schlingloff 2014 interval histogram | mouse CA3 slice | UNV (full text not obtained) |

## 6. Rhythm bands
| item | value | unit | reference | species/region/prep | evidence |
|---|---|---|---|---|---|
| CA1 ripple band | 140–220 | Hz | Sullivan 2011 J Neurosci, PMID 21653864 | rat, in vivo | V-AB |
| CA1 vs CA3 ripple frequency | "higher in CA1 than in CA3"; CA3-generated slow 100–130 Hz patterns | Hz | Sullivan 2011 (V-AB); Csicsvari 1999 J Neurosci, PMID 10436076 (V-AB) | rat, in vivo | V-AB |
| Ripple peak frequency in vivo vs in vitro | ~140 (sleep), 160 (waking) in vivo; typically >180 in vitro | Hz | Buzsaki 2015 | review | V-FT |
| CA3 slice ripple frequency | 150 ± 18 (CA1 149 ± 8) | Hz | Ellender 2010, Results and Table 1 | rat CA3 slice | V-FT |
| Fast gamma | 90–140 | Hz | Sullivan 2011 | rat, in vivo | V-AB |
| Gamma (CA3 generator) | 30–100 | Hz | Csicsvari 2003; Hajos 2004 | rat in vivo / slice | V-AB |
| Theta | 4–12 | Hz | standard | — | UNV |

Which band applies: an evoked CA3 assembly event is SPW-like, so the relevant structure is a ~50–150 ms envelope with internal PV-paced oscillation in the 100–200 Hz range (CA3 sits at the lower end, 100–150 Hz). Gamma (30–100 Hz) is the fallback for weaker, sustained drive. Theta does not apply inside a single event.

## Recommended tuner targets
| quantity | target range | basis |
|---|---|---|
| Population-event duration (CA3) | 50–150 ms (hard bound 40–300 ms) | V-FT (Ellender Table 1: mean 124 ms, range 46–518 ms; Buzsaki: 40–100 ms, mode 50 ms) |
| Event rise (onset→peak) | 30–70 ms | V-FT (Ellender: 20–80 % rise 40 ms, time to peak 64 ms) |
| Fraction of PCs active per event | 5–20 % (slice ~13 %) | V-FT (Ellender 13 %; Mizuseki CA1 0.09–0.16); V-AB (Csicsvari >10 %) |
| Spikes per participating PC per event | 1–2 (mostly single spikes; bursts are a minority) | V-FT (Ellender: single APs, slice); in vivo count UNV |
| Within-burst ISI (CA3 CSB) | 3–8 ms, 2–5 spikes per burst | burst ISI <8 ms is V-FT only as an analysis criterion (Mizuseki); ≥2 APs on a 20–70 ms ADP is V-FT (Raus Balind); exact ISI UNV |
| PC spike → PV spike latency | 1–3 ms (Miles: ≥2.5 ms in guinea pig) | V-AB (Hajos 2004: 1.97 ± 0.95 ms; Csicsvari 1998: <3 ms; Miles 1990: 2.5 ms) |
| PC spike → disynaptic IPSC in PC | 2–4 ms (minimum ~3 ms) | V-AB (Miles 1990: "as short as 3 ms"; Pouille 2001: window <2 ms) |
| PV→PC GABA-A τrise / τdecay | 0.2–0.5 ms / 2.5–5 ms (point estimate 3.3 ms) | V-FT for the model value (Ecker Table 3); measured BC→PC decay is UNV (BC→BC 1.2 ms in CA3 is V-AB) |
| PC→PV AMPA τdecay | 0.5–4 ms (model 4.1 ms; measured conductance submillisecond) | V-AB (Geiger 1997) / V-FT model (Ecker) |
| Inter-event interval | mean 0.4–3 s (slice 1.5 Hz; in vivo 0.1–3 Hz), skewed distribution | V-FT (Ellender) |
| Refractory period after event | ≥100–200 ms of suppressed re-initiation; post-event AHP | AHP is V-FT/V-AB (Buzsaki; English); the duration is UNV |
| Intra-event oscillation | 100–200 Hz (CA3 100–150 Hz); fallback gamma 30–100 Hz | V-FT (Ellender 150 Hz; Buzsaki) and V-AB (Sullivan; Csicsvari 1999) |
