# Deviations and notes (PREREGISTRATION_stdp.md is unedited)
1. (after job 1, before scoring) `analyze.py` first scored full-cue events as "not complete" because a full cue has no non-cue member. Changed to complete = all non-cue members fired (vacuously true for full cues). Affects only the "full" column, no preregistered prediction.
2. Job 1 (s66666 U-PA-S) was run alone before the queue, as a code check; it is one of the 12 planned jobs and was not rerun. Total sims 24 as planned, no failures, no reruns.
3. Event length ("last Pyr spike") counts cue cells' own later spikes (> 2 ms after the cue) as well as recruited cells; this makes event lengths slightly longer, not shorter.
4. Weight transfer moves every AMPA pair whose weight changed by > 1e-4, which includes cross-pattern pairs potentiated by tiny amounts (~0.002, 70-ms lag) and, in D, Pyr->Int pairs. These are STDP results, not designed values.
5. Literature: the web fetch of Hemond 2008 and NeuroElectro failed (PMC captcha, 404); Venkadesh 2018 Table 1 was read from Europe PMC full text and Hemond's abstract via NCBI efetch. Hemond threshold/fAHP numbers are quoted from the neuron_reset_ahp agent's earlier verified read.
6. morph_tests2 x3 arms: offline only (no NES model files exist), as stated in the preregistration.
7. Instance: no restart was needed (peak NES RSS 5.1 GB); stopped after the queue.
