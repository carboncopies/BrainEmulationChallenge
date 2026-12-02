# Neuron parameter distribution for the grown E4 models (proposal + arm V of Part 2), 2026-11-25

## What the model has now
All 116 cells of every grown E4 model file carry the **same** values (checked on s66666 and s77777 with `gaba_vm/modelfile.py`: the only field that varies across cells is the ID). Pyramidal and interneurons differ only in sAHP and ADP (0 for interneurons). Values (NetmorphManagerThread build constants, as in LIFtest except fatigue recovery 1000 vs 70 ms):
Vrest -70, Vth -50, Vreset -55 (ignored: ResetMethod TOVM = back to the pre-spike Vm, about -50), Rm 100 MOhm, Cm 100 pF (tau_m 10 ms), refractory 2 ms, spike depolarisation +30 mV, E_AHP -90, fAHP 2.5/30 ms, 3 nS per spike (max 5), sAHP 30/300 ms, 1 nS per spike (max 2), ADP -20 mV 20/200 ms 0.3 nS, fatigue 300 spikes / 1000 ms, adaptive threshold +10 mV x (1-h), 0.2 per spike, 50 ms; floor +1 mV per spike, 500 ms, floor start = Vth.

## What can be set per cell
- **API, per neuron, after loading** (`Simulation/Neuron/LIFC/Edit`, client `EditLIFCNeuron(ids, pars)`; nes-linefix `ModelRPCInterface.cpp:682-724`, `LIFCNeuron::Edit` :75-105): RestingPotential, ResetPotential, SpikeThreshold, MembraneResistance, MembraneCapacitance, RefractoryPeriod, SpikeDepolarization. **Not** the reset method, AHP/sAHP/ADP, fatigue, adaptive threshold or floor. (Note: Edit of SpikeThreshold does not move the adaptive-threshold floor, which starts at the build Vth -50 and relaxes toward the new Vth with tau 500 ms.)
- **Model file, per neuron** (all 38 fields of `LIFCNeuronBase`, incl. ResetMethod, fAHP/sAHP/ADP, adaptive threshold): edit a COPY of the saved model and `ModelLoad` it (`gaba_vm/modelfile.py`, as neuron_reset_ahp did). Arm V uses this route for every field, with read-back of every cell and field.
- NetMorph itself (growth) does not assign electrical parameters; heterogeneity has to be added at conversion or after load.

## Literature anchors (status: VERIFIED = number read in the source by an agent; UNVERIFIED = recalled, snippet, or derived)
| quantity | value | source | status |
|---|---|---|---|
| CA3b firing classes | 37% regular (adapting), 46% weakly adapting with delayed onset, 17% bursting (only on strong current) | Hemond et al. 2008 Hippocampus 18:411, doi 10.1002/hipo.20404 | VERIFIED (abstract, read today via NCBI efetch) |
| CA3b spike threshold | about -40 to -45 mV across cells; fAHP 10.2 ± 0.5 mV (SEM) | Hemond 2008 (full text read by the neuron_reset_ahp agent, 2026-11-24) | VERIFIED there; today PMC served a captcha, not re-read |
| CA3c pyramidal (Izhikevich fit) | C 244 pF, Vr -62.3 mV, Vt -45.3 mV, reset Vmin -47.4 mV (2.1 mV below Vt), d 104 pA per spike, a 0.00189 /ms (recovery ~530 ms) | Venkadesh et al. 2018 Front Neuroinform 12:8, Table 1 (doi 10.3389/fninf.2018.00008) | VERIFIED (Table 1 read today, Europe PMC full text); a model fit to one cell type, no spread |
| Reset vs threshold | AdEx fits V_r about -53 mV vs V_T -42 to -56 mV; V_r >= V_T gives bursting | Naud et al. 2008 Biol Cybern 99:335 | VERIFIED (neuron_reset_ahp) |
| sAHP decay | tau about 1.5 s (1.3-1.6 s), lasts 3-5 s after 10 spikes | Sahu & Turner 2021 Front Physiol 12:759707 (review, mostly CA1) | VERIFIED (neuron_reset_ahp) |
| sAHP duration | "a few seconds" (CA1, 30 C) | Lancaster & Nicoll 1987 J Physiol | VERIFIED abstract (nc_study/lit_nc.md) |
| sAHP conductance | no CA3 measurement found; ~2.6 nS per spike is my conversion of Venkadesh d = 104 pA at 40 mV | - | UNVERIFIED (derived) |
| Threshold variability | 5.7 ± 1.7 mV (n = 22), threshold rises with spikes in the prior 1 s, recovery tau ~1 s | Henze & Buzsaki 2001 Neuroscience (CA1 in vivo) | VERIFIED abstract (lit_nc.md); within-cell variability, not across cells |
| CA3 Rin / tau_m / Cm | "CA3 135 MOhm, 66 ms in one study"; "CA1 Cm 147/171 pF" | FRESH.md snippets | UNVERIFIED (NeuroElectro page 404, PMC captcha today) |
| `profiles/ca3_verified.json` | contains anatomy only (proportions, lengths, reach, connection probability, synapses per pair); **no electrophysiology entries** | - | - |

## Proposed per-cell distribution (pyramidal cells; interneurons unchanged). This is arm V.
Design choice: **means stay at the build values** so that the brief-volley firing requirement (~14-16.5 nS) that all our weight caps (6.86 nS per pair, 49.5 nS per cell) are calibrated against does not move; only the spread is new. Where the literature mean differs (Cm, Vth absolute, sAHP decay), that is listed as a separate, untested recommendation below.
| parameter | build value | arm V distribution (clip) | basis | status of the spread |
|---|---|---|---|---|
| Vrest | -70 mV | normal SD 1.5 (-73..-67) | none found | ASSUMED |
| Vth (and adaptive floor start) | -50 mV | normal SD 2.0 (-54..-46); floor = cell's Vth | Hemond 2008: threshold spans ~5 mV across CA3b cells | spread VERIFIED as a range, SD is my reading of it |
| Rm | 100 MOhm | lognormal CV 0.20 (60..160) | none verified | ASSUMED |
| Cm | 100 pF | lognormal CV 0.15 (70..140) | none verified (Venkadesh fit 244 pF is one value) | ASSUMED |
| reset | TOVM (~-50) | AFTER, Vreset = Vth - U(2, 8) mV | Venkadesh: 2 mV below Vt; Hemond fAHP ~10 mV; Naud V_r ~ -53 | VERIFIED anchors, range my choice |
| refractory | 2 ms | uniform 1.5-3.0 ms | none | ASSUMED |
| fAHP per spike (max = 5/3 x) | 3 nS (5) | lognormal CV 0.25 (1.5..5) | Hemond fAHP 10.2 ± 0.5 mV (amplitude, not conductance) | ASSUMED spread |
| fAHP decay | 30 ms | normal SD 6 (20..45) | none | ASSUMED |
| sAHP per spike (max = 2 x) | 1 nS (2) | lognormal CV 0.40 (0.3..2.5) | Hemond: three classes differing in K_C/K_M/K_D, i.e. adaptation varies strongly between cells | ASSUMED magnitude, qualitative support VERIFIED |
| sAHP decay | 300 ms | lognormal CV 0.30 (150..600) | literature mean 1-1.5 s (see below) | ASSUMED spread |
Realised draws (`neuron_dist.py`, deterministic per model): e.g. s66666 Vth -49.9 ± 1.9, Rm 102 ± 20, Cm 98 ± 15, Vreset -54.7 ± 2.4, sAHP 1.03 ± 0.39 nS; the volley charge proxy Cm x (Vth - Vrest) varies 0.65-1.40 x the build value (SD 0.18).

## Not applied here (recommendations, each needs its own test)
- sAHP decay mean 1-1.5 s (VERIFIED scale): neuron_reset_ahp showed it shortens reverberation but makes a just-active assembly refractory for seconds.
- Cm mean above 100 pF (Venkadesh 244 pF fit; CA1 snippets 147-171 pF, UNVERIFIED): raises the firing requirement, which lowers capacity (fresh_scout) unless synaptic ceilings rise too.
- A class mixture (37/46/17%) instead of a continuous spread, once per-class conductances are available (Hemond full-text tables were not readable today).

## Result of arm V in Part 2
Same 75%-cue completion as U in all 6 comparisons (0/8 with LIFtest volleys, 5/8 and 4/8 with doublets). V adds 50%-cue completions (3/16 vs 0/16, doublet arms), roughly doubles event length (median 9.7 -> 21.6 ms s66666, 7.6 -> 12.2 ms s77777) and spikes per member, and puts 1 non-pattern spike into 8 of 16 75%-cue events. Silence (blank, unrelated, 25% completion) unchanged. Details: README.md.
