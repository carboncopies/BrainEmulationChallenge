# NetMorph / assembly-recall work: what is in this folder (updated 2026-11-25)

Newest first. Each package is a folder named `date_topic` (the date is the latest content in it); files inside are prefixed with their own date. Nothing here has been deleted; the old file names are listed in the mapping at the end.

## 1. 2026-11-25_netmorph_results (latest) - [open](https://drive.google.com/drive/folders/1md6s9Fdv46Hk5tvkqSj5aqUGoSpYPmCk)
The newest update. **Start with `2026-11-25_randal_update_figures.zip`** (unzip, open `index.html`: 7 figures; the PNGs are also loose in the folder), then `2026-11-25_math_tests_MORNING_SUMMARY.md`. Also: morphology-parameter growth tests (`morph_tests`, `morph_tests2`), the mathematical-reformulation tests (phase 1 offline, phase 2 simulations; preregistrations and deviations) and the Lean proof sources.
Status: finished results. Honest summary: 75% cues can be completed and terminated, but not reliably, and 50% cues only complete together with ignition; no weights-only design solved the 50% case. Code for these is on GitLab branch `netmorph-weightspace-results-2026-11-25` (not a merge request yet).

## 2. 2026-11-25_Realism_tester
Checks a grown network against hippocampus CA3 numbers (cell counts, connection probabilities, synapses per pair, volume...). README, code (`.py`, `.tar.gz`, `realism_tester_package.zip`), the CA3 profile and a demo run summary.
Status: **in review by Randal (NetmorphCMake MR !7)**; the package zip keeps its original name.

## 3. 2026-11-25_Neuron_reset_AHP
Neuron-level ideas for ending a recall event (reset after spike, slow AHP) combined with an eigenvalue-based weight design; steps B to E with deviations from the plan.
Status: finished experiments; the recipe works for 75% cues (see package 1 for the follow-up).

## 4. 2026-11-25_Weight_design_and_stability
Weight design for partial cues (README, preregistration, deviations), learned-assembly stage 1, LoopedWSP stability notes and scout, and the "why dense" answer.
Status: finished; partly superseded by package 1 for the partial-cue question.

## 5. 2026-11-24_Pruning_and_steering
Weight-0 thinning and steering of growth: README and preregistration.
Status: finished.

## 6. 2026-11-24_NMDA_GABA_receptors
NMDA/GABA experiments with the patched NES: README, deviations, summary figures, runaway and discard figures.
Status: finished; depends on the NES API changes in package 7.

## 7. 2026-11-23_NES_api_changes
`PATCH.md` and the diffs (`nes-receptor-strength.diff`, `pythonclient-receptor-strength.diff`) that let a client set receptor strengths.
Status: **in review by Randal (NES MR !268)**.

## 8. 2026-11-23_NetMorph_line379
Note about NetMorph line 379.
Status: **in review by Randal (NetmorphCMake MR !7)**.

## 9. 2026-11-23_Morphology_pictures
Two pictures of the base s33333 morphology (cells and network).

## Also in the code repository (not in this folder)
GitLab branch `netmorph-weightspace-fable` (commit caccb91) is the version Randal is reviewing; the newer results are on a separate branch, so review is not disturbed.

## Internal tooling
2026-11-25 nesfarm: tool to run several NES stacks side by side (internal tooling, not part of the review). Zip: `2026-11-25_netmorph_results/nesfarm_2026-11-25.zip`.

## Old name -> new location
Old names were all at the top level of this folder. Every file keeps its Drive id, so links keep working. New name = date + old name, inside the package folder (exception: `realism_tester_package.zip`, name unchanged). Example: `PATCH.md` -> `2026-11-23_NES_api_changes/2026-11-23_PATCH.md`; `NEURON_RESET_AHP_README.md` -> `2026-11-25_Neuron_reset_AHP/2026-11-25_NEURON_RESET_AHP_README.md`. Full table:


| old name | new location |
|---|---|
| realism_tester_package.zip | 2026-11-25_Realism_tester/realism_tester_package.zip |
| REALISM_DEMO_SUMMARY_s66666_NES.txt | 2026-11-25_Realism_tester/2026-11-25_REALISM_DEMO_SUMMARY_s66666_NES.txt |
| realism_tester_code.tar.gz | 2026-11-25_Realism_tester/2026-11-25_realism_tester_code.tar.gz |
| REALISM_TESTER_README.md | 2026-11-25_Realism_tester/2026-11-25_REALISM_TESTER_README.md |
| realism_tester.py | 2026-11-25_Realism_tester/2026-11-25_realism_tester.py |
| realism_profile_ca3.json | 2026-11-25_Realism_tester/2026-11-25_realism_profile_ca3.json |
| NEURON_RESET_AHP_README.md | 2026-11-25_Neuron_reset_AHP/2026-11-25_NEURON_RESET_AHP_README.md |
| NEURON_RESET_AHP_DEVIATIONS.md | 2026-11-25_Neuron_reset_AHP/2026-11-25_NEURON_RESET_AHP_DEVIATIONS.md |
| NEURON_RESET_AHP_resultsB.md | 2026-11-25_Neuron_reset_AHP/2026-11-25_NEURON_RESET_AHP_resultsB.md |
| NEURON_RESET_AHP_resultsC.md | 2026-11-25_Neuron_reset_AHP/2026-11-25_NEURON_RESET_AHP_resultsC.md |
| NEURON_RESET_AHP_resultsD.md | 2026-11-25_Neuron_reset_AHP/2026-11-25_NEURON_RESET_AHP_resultsD.md |
| NEURON_RESET_AHP_resultsE.md | 2026-11-25_Neuron_reset_AHP/2026-11-25_NEURON_RESET_AHP_resultsE.md |
| LOOPEDWSP_STABILITY_README.md | 2026-11-25_Weight_design_and_stability/2026-11-25_LOOPEDWSP_STABILITY_README.md |
| LOOPEDWSP_SCOUT.md | 2026-11-25_Weight_design_and_stability/2026-11-25_LOOPEDWSP_SCOUT.md |
| LEARNED_ASSEMBLIES_STAGE1_README.md | 2026-11-25_Weight_design_and_stability/2026-11-24_LEARNED_ASSEMBLIES_STAGE1_README.md |
| PARTIAL_CUE_README.md | 2026-11-25_Weight_design_and_stability/2026-11-24_PARTIAL_CUE_README.md |
| PARTIAL_CUE_PREREGISTRATION.md | 2026-11-25_Weight_design_and_stability/2026-11-24_PARTIAL_CUE_PREREGISTRATION.md |
| PARTIAL_CUE_DEVIATIONS.md | 2026-11-25_Weight_design_and_stability/2026-11-24_PARTIAL_CUE_DEVIATIONS.md |
| WHY_DENSE_ANSWER.md | 2026-11-25_Weight_design_and_stability/2026-11-23_WHY_DENSE_ANSWER.md |
| PRUNING_STEERING_README.md | 2026-11-24_Pruning_and_steering/2026-11-24_PRUNING_STEERING_README.md |
| PRUNING_STEERING_PREREGISTRATION.md | 2026-11-24_Pruning_and_steering/2026-11-24_PRUNING_STEERING_PREREGISTRATION.md |
| NMDA_GABA_README.md | 2026-11-24_NMDA_GABA_receptors/2026-11-24_NMDA_GABA_README.md |
| NMDA_GABA_DEVIATIONS.md | 2026-11-24_NMDA_GABA_receptors/2026-11-24_NMDA_GABA_DEVIATIONS.md |
| fig_summary_trains.png | 2026-11-24_NMDA_GABA_receptors/2026-11-24_fig_summary_trains.png |
| fig_summary_discard.png | 2026-11-24_NMDA_GABA_receptors/2026-11-24_fig_summary_discard.png |
| fig_runaway_d5.png | 2026-11-24_NMDA_GABA_receptors/2026-11-23_fig_runaway_d5.png |
| fig_discard_G1toG0_d5_c0.png | 2026-11-24_NMDA_GABA_receptors/2026-11-23_fig_discard_G1toG0_d5_c0.png |
| PATCH.md | 2026-11-23_NES_api_changes/2026-11-23_PATCH.md |
| nes-receptor-strength.diff | 2026-11-23_NES_api_changes/2026-11-23_nes-receptor-strength.diff |
| pythonclient-receptor-strength.diff | 2026-11-23_NES_api_changes/2026-11-23_pythonclient-receptor-strength.diff |
| LINE379_NOTE.md | 2026-11-23_NetMorph_line379/2026-11-23_LINE379_NOTE.md |
| morphology_base33333_cells.png | 2026-11-23_Morphology_pictures/2026-11-23_morphology_base33333_cells.png |
| morphology_base33333_network.png | 2026-11-23_Morphology_pictures/2026-11-23_morphology_base33333_network.png |
