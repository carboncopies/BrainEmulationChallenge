# Group B: CA3 recurrent input numbers, CA3 cell counts, synapses per pair, connection probabilities

Evidence levels: V-FT = number read in primary full text; V-AB = primary abstract only; SEC = quoted in a secondary paper; UNV = not read. "(preprint)" = bioRxiv v1 text read, published version abstract only. "(extract)" = read through a WebFetch page extraction, not raw text. Full machine-readable list: entries_B.json (22 entries).

## 1. Recurrent inputs per CA3 pyramidal cell and total CA3 pyramidal cells

| Metric | Value | Species/age/prep | Reference | Level | Exact quote | Location |
|---|---|---|---|---|---|---|
| recurrent inputs/cell | 14,300 (spine-based) | rat Wistar, P20-30 slices, expansion microscopy, cut-corrected | Watson et al, bioRxiv 2024 (10.1101/2024.05.02.592169); Cell 2025 188:501, PMID 39667938 | V-FT (preprint) | "estimated inputs per CA3 neuron (estimated CA3 dendrite length x mean spine density) ... (mouse: 13,200; rat: 14,300; human: 17,500 inputs per cell)" | Fig 4G legend and Results |
| recurrent inputs/cell | 13,200 (mouse) | C57BL/6J P20-30 | same | V-FT (preprint) | "calculating 13,200 spines per CA3 PN in mice, 14,300 in rats, and 17,500 in humans" | Results |
| recurrent inputs/cell | 12,000 (rat) | review | Rolls 2013 Front Cell Neurosci 7:98, PMID 23805074; Rolls 2025 Hippocampus, PMID 39690918 | SEC (full text of reviews read; primary Amaral/Ishizuka/Claiborne 1990 and Treves&Rolls 1992 NOT read) | "in the rat, there are ~300,000 CA3 neurons, but only 12,000 recurrent collateral synapses per neuron" (2013); "approximately 12,000 in the rat (Figure 8, though now updated to 14,300 in the rat with new data from Watson et al. (2024))" (2025) | 2013 Discussion; 2025 sect 4.4.1 |
| Amaral, Ishizuka, Claiborne 1990 | no number in abstract | rat review | Prog Brain Res 83:1-11, PMID 2203093 | V-AB, no usable number | "We will review certain quantitative aspects of hippocampal organization in the rat..." | abstract |
| output boutons (not inputs) | 39,215 boutons; 27.6% recurrent in CA3 = about 10,800 (derived) | rat CA3c cell, in vivo fill | Wittner et al 2007 Brain Struct Funct 212:75, PMID 17717699 | V-FT; the 10,800 is my arithmetic | "The total number of boutons was 39,215 ... 27.6% in the CA3 region" | Results |
| output targets | 30,000-60,000 neurons per cell (all ipsilateral) | rat in vivo | Li et al 1994 J Comp Neurol 339:181, PMID 8300905 | V-AB | "a single CA3 pyramidal cell can make synapses with 30,000-60,000 neurons in the ipsilateral hippocampus" | abstract |
| CA3 pyramidal total | 330,000 +/- 30,000 SE (Sprague-Dawley); 210,000 +/- 20,000 (Wistar) | rat, 1 month | Boss et al 1987 Brain Res 406:280, PMID 3567627 | V-AB | "The numbers of neurons in field CA3 in the two strains are: 330,000 (+/- 30,000) and 210,000 (+/- 20,000)" | abstract (hemisphere not stated) |
| CA3 total neurons / pyramidal | 230,000 neurons; 204,700 pyramidal (11% interneurons assumed) | rat Wistar 30 d (West 1991 range 210-250k) | Bezaire & Soltesz 2013 Hippocampus 23:751, PMID 23674373 | V-FT (West 1991 itself not read) | "The CA3 is estimated to contain 230,000 neurons ... for a total of 204,700 pyramidal cells and 25,300 interneurons in the CA3" | sect 3.4.1 Schaffer Collaterals |
| CA3 pyramidal per hemisphere | ~300,000 rat; ~110,000 mouse | compiled | Watson preprint citing Attili 2022, Boss 1987, unpublished | SEC | "~110,000 CA3 PNs per hemisphere in mouse ... ~300,000 CA3 PNs per hemisphere in rat" | Results (Fig 5A) |
| mouse CA3 neuron density | 140,000 +/- 27,000 per mm3 (mean of 4 sources) | mouse | Keller, Ero, Markram 2018 Front Neuroanat 12:83, PMID 30405363 | V-FT | "CA3 123,280 (Fabricius 2008) 168,800 (pyramidal neurons) (Jinno and Kosaka 2010) 154,740 (Kurt 2004) 110,000 (Hlatky 2003) Mean and STD: 140,000 +/- 27,000" | Table 3 (density, not total) |
| model CA3 size | 8,000 PC + 150 PVBC (600 um slice equivalent) | mouse model | Ecker et al 2022 eLife 11:e71850, PMID 35040779 | V-FT (model parameter) | "contained 8000 PCs and 150 PVBCs, which is approximately equivalent to cell numbers in area CA3 in a 600-um-thick hippocampal slice" | Methods |

## 2. Synapses per connected pair

| Pair | Value | Species/prep | Reference | Level | Exact quote | Location |
|---|---|---|---|---|---|---|
| PC->PC CA3 | 1-2 contacts | rat slice (species per earlier notes) | Guzman et al 2016 Science 353:1117, PMID 27609885 | V-AB | "Unitary connections were composed of one or two synaptic contacts" | abstract |
| PC->IN (PV+) | single synapse in >80% | hippocampus (CA3 per B&S 2013), rat | Gulyas et al 1993 Nature 366:683, PMID 8259211 | V-AB | "Single synaptic contacts between pyramidal cells and parvalbumin-containing neurons were dominant (> 80%)" | abstract |
| PC->IN | 3 (assumption) | CA1 fallback | Bezaire & Soltesz 2013 | V-FT, ASSUMPTION | "we assumed that CA1 pyramidal cells made, on average, three synapses onto each postsynaptic interneuron" | sect 3.1.1 |
| PVBC->PC | about 11 (observed 2-12), CA1/mouse-CA1 data | CA1 fallback | Bezaire & Soltesz 2013 (cites Foldy 2010 mouse) | V-FT of the review only | "the observed number of basket cell synapses per connection varies from two to 12 ... here we took PV+ basket cells to make about 11 synapses on each pyramidal cell (Foldy et al., 2010, in mouse)" | sect 3.1 PV+ cells |
| PVBC->IN | 1 (assumption; Cobb 1997 one case of 12) | CA1 fallback | same | V-FT, ASSUMPTION | "we assumed they made only one synapse on all connections with other interneurons" | same |
| any CA3 PVBC->PC | not found | | Kohus 2016 raw text searched: no contact counts | UNV | n/a | n/a |

## 3. Connection probabilities in CA3

| Pair | Value (n) | Species/prep | Reference | Level | Exact quote | Location |
|---|---|---|---|---|---|---|
| PVBC->PVBC | 66.6% (Table 3 lists 10 pairs; 6 uni + 7 bi, counts ambiguous); all PV+ (BC+AAC) 22/44 = 50% | mouse BAC-PV-eGFP, P18-25, 250-350 um slices | Kohus et al 2016 J Physiol 594:3745, PMID 27038232 | V-FT | "The CP among PV+BCs was 66.6% (six unidirectional and seven bidirectional pairs...)" | Results, Fig 3, Table 3 |
| PVBC->PVBC | about 0.15 (model) | mouse CA3 slice | Schlingloff et al 2014 J Neurosci 34:11385, PMID 25143618 | V-FT (extract), partial text | "the probability that a given PVBC establishes synaptic contact with another arbitrarily chosen PVBC ... to be about 0.15" | Methods, model |
| PVBC->PVBC, PVBC->PC, PC->PVBC, PC->PC | 0.25, 0.25, 0.1, 0.1 | model | Ecker et al 2022 | V-FT, MODEL PARAMETER | "The connection probability was estimated to be 25% for PVBCs (Schlingloff et al., 2014) and 10% for PCs" | Methods, Table 3 |
| PC->PC | rat 1.00% measured / 1.97% corrected; mouse 2.83% / 3.93% (human 10/1060 = 0.94%) | 350 um slices, P20-30 | Watson preprint | V-FT (preprint) | "connectivity was highest in the mouse (measured: 2.83%; corrected: 3.93%), intermediate in the rat (measured: 1.00%; corrected: 1.97%)" | Results, Fig 2G |
| PC->PC | 65/734 = 8.9% mouse | 400 um slices | Sammons et al 2025 eLife RP98653, PMID 40814825 | V-FT | "The overall rate of connectivity (65/734" | Results Fig 2A |
| BC-BC (CA3) | not extractable | mouse P20-25 | Bartos et al 2002 PNAS 99:13222, PMID 12235359 | V-AB only | abstract: electrical coupling in a subset of BC-BC pairs | abstract |
| measured PC->PVBC, PVBC->PC with n pairs | not found | | Kohus 2016 gives only 33 PV+IN-PC pairs (15 PVBC, 18 AAC) for IPSC properties, no connected fraction | UNV | | |

Not retrievable: Kohus/Schlingloff/Bartos/Wittner abstracts only partly read in places (see levels); Sik 1993, Gulyas 1999, Hajos 2013, Megias 2001 full texts (Megias 2001 abstract: CA1 pyramidal cell about 30,000 excitatory and 1,700 inhibitory inputs, CA1 only, not a CA3 recurrent number); Tecuatl 2021 (Hippocampome potential connectivity; page read, CA3 per-pair contact tables are on hippocampome.org, not read; it does confirm the Ishizuka 12,481 +/- 2,999 um CA3 pyramidal dendrite length row in its Table 1, which resolves an earlier UNV item); Bezaire 2016 Appendix per-pair values (1/3/11/1) carried from VERIFICATION_NOTES, not re-found by me.

## Summary
1. Solid: recurrent input count now has a primary estimate, 14,300 (rat) and 13,200 (mouse) spines on the recurrent dendrite (Watson preprint, read); 12,000 remains SECONDARY (Rolls reviews read, Amaral 1990 and Treves & Rolls not), and Rolls 2025 himself updates it to 14,300.
2. Solid: rat CA3 pyramidal total is 210,000-330,000 (Boss 1987 abstract, strain dependent, side not stated), about 205,000 (Bezaire & Soltesz from West 1991) and ~300,000 per hemisphere (Watson compilation); mouse ~110,000 per hemisphere (partly unpublished).
3. Solid: PC->PC contacts per pair 1-2 (Guzman abstract); PC->PV mostly single synapse (Gulyas 1993 abstract, >80%); PC->PC connection probability is 1-4% in 350 um slices (Watson) vs 8.9% (Sammons) and 10% in the Ecker model.
4. Weak: no measured CA3 PC->PVBC or PVBC->PC connection probability with n pairs and no CA3 PVBC->PC contacts-per-pair were found; the values 0.1/0.25 and 11, 3, 1 are model parameters or CA1 assumptions; Ecker's "25% (Schlingloff)" is not reproduced (Schlingloff extract gives 0.15 for PVBC-PVBC).
5. Only measured CA3 interneuron value: PVBC->PVBC 66.6% (Kohus, mouse, small n with ambiguous table counts); Watson/Sammons/Guzman pair counts for rat and mouse beyond the quoted ones are in figures not read.
