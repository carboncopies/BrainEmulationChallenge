# DEVIATIONS_e2e (the preregistration is not edited; deviations are listed here)

E1 (2026-11-25 18:14, before any valid growth). The first launch omitted `all_interneuron_axons.direction_model=segment_history_tension;`. Without it NetMorph clones the parent set's direction model, so the set's own chained `dm_label` / `axondm.dm_weight` are never read (axon_direction_model.cc:786-810). This showed in the NetMorph report: `contrib.w=0.37` = pyramidal dm in all regions, not W.
- Swastik's schema resolver flags all `all_interneuron_axons.*` direction lines as DEAD. That is right for the spec without the line and wrong in general: the earlier A1-A3 arms, which have the line, changed Int->Pyr spp.
- I stopped the runner after about 1 min (7 batches, 21 growths interrupted) and restarted all 7 instances. The void outputs and design are in `void_wave0/`.
- I added the fixed line and re-emitted with the same LHS seed. Adding a parameter changed the drawn points, so the design is a new 50-point LHS with new seeds, still fixed before any valid growth.
- Check after relaunch: the report must show the interneuron set's contrib.w = the sampled W.

E2 (2026-11-26 00:05). Batch grow_004 (s0012-s0014) returned rc=0, but its NES (i4) had died mid-growth: "failed to retrieve status", and no .synapses files were written. The runner restarted i4 before the next batch. The incomplete outputs are kept in void_wave0/grow_004_nes_crash. The same sheet (same parameters and seeds) is regrown once. If it fails again, those 3 points are reported as missing (s0014 is a holdout point).

E3 (2026-11-26, before any C1f/final growth). The compromise-region ladder in select_settings.py first included p_PP and spp_IP. Under the training surrogate, no ladder step reached 1% feasible volume:
- reach >= 300 um and Int->Pyr spp >= 2 never co-occur (0/40,000), because low interneuron W gives reach and costs spp;
- p_PP <= 0.10 covers 0.01%.
The preregistered plan already gives p and spp to the D_synmax scan (C2: "pathway D_synmax is NOT sampled: use the threshold trick"). So the growth-side region now covers reach, ball and arbor lengths only, and the ladder runs over reach 390..270 and ball 2..100, strictest first. This choice was made after seeing the conflict, and it is reported as such.

E4 (2026-11-26 01:25). The preregistered C4 test ran on the pipeline's final network (E4 D_synmax): 0/8 completions and no recruitment, because the densest 8-cell set has weakest-member input 3.9 nS. That network cannot test C4a/C4c in the setting where the claim was made (E4 graphs). So I added ONE extra growth at the E4 setting (radius 120, thickness 30, dm 0.9, W 0.9, days 25, minsep 10) on a new seed, 45679, with -savemodels, and ran the same STDP jobs (U, PA/PR, doublet) on it. This is reported separately as a control; it was not preregistered.

E5 (analysis). For the new two-region layout (interneurons at ids 0-19), the stdp_lif scorer and pattern builder were copied to stage6/ and changed only to read pyramidal ids from the dump. The scoring definitions are unchanged. The STDP "full" cue counts as complete only if non-cue members exist, so it is always 0; stdp_lif counted it as trivially complete. It is not used in any claim.
