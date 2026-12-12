# Atlas pilots: a repeatable protocol for building Circuit Atlas circuits

John Jose, 2026-12-12. Work in progress, not for merge.

This folder turns the method we used for CA3, Pong, the pendulum and XOR into a written protocol (`PROTOCOL.md`). It then tries that protocol on Circuit Atlas circuits (https://carboncopies.org/Atlas/), one circuit per folder. Each pilot logs its cost and has a preregistration and a functional scorecard. The main question is whether the process is repeatable and cheap, and where the protocol was wrong.

## Contents
| path | what it is |
|---|---|
| `PROTOCOL.md` | The method in 10 steps: cost log and preregistration, spec, reference values, assumptions file and tester profile, build mode, design, grow and check, weight-space programming, functional test, scorecard. Each step lists inputs, outputs, tools, a pass rule and a cost, and says whether it is proven. |
| `ATLAS_SUMMARY.md`, `circuits.json` | Atlas data extracted from the page's embedded data (25 circuits, the 9 proposed paths, 60 blocks, 64 edges). |
| `atlas_tools/` | `extract.py` (page → raw JSON; parses the data literals, runs no page code) and `build.py` (raw → `circuits.json`). Run with `python3 -I`. |
| `SPEC_01.md`, `SPEC_02.md`, `SPEC_03.md` | Specs for XOR, the Reichardt detector and the Barlow–Levick detector. |
| `c00_shared/` | Shared functional scorer: `fscore.py` (spike counts in trial windows → criterion verdicts) and `fscore_curve.py` (tuning-curve statistics). The realism tester has no functional block yet, so this fills the gap. |
| `c02_reichardt/` | Pilot #02. Start with `RESULT.md` and `SCORECARD.md`. |
| `c03_barlow_levick/` | Pilot #03 without a cable model (point-neuron surrogate). `RESULT.md` §4 lists the 7 Atlas criteria that need a cable model. |

## Results in one line each
- **#02 Reichardt:** 4 NES sims and about 2 h agent time. The detector met every criterion on every seed. As preregistered the verdict is FAIL, on one item: the chosen linear-sum null is not linear in a LIFC cell, which was predicted offline. With a two-cell null, logged before any sim, it passes.
- **#03 Barlow–Levick (surrogate):** the strict build is still BLOCKED, because NES cells have one compartment. The surrogate's veto, locality and speed-failure regimes work, and NES matches the offline stand-in on 98 % of trials. The preregistered band criteria FAIL. This was predicted, because jitter and GABA decay make the veto edge softer than the band allows.
- **Protocol:** both pilots found the same gap. Criteria must be checked offline for feasibility before they are frozen. The other gaps are listed in `PROTOCOL_FEEDBACK_c0*.md`.

## Not included
- **Excluded data:**
  - raw simulation outputs: `runs/full_s*`, `runs/vm_s1`, `offline/pred`;
  - NES instance folders and logs;
  - the 14 MB Atlas HTML.

  The per-seed and pooled scores (`runs/score_*`) are included.
- **#01 XOR:** not finished yet.
- **Passive cable model for #03:** in progress, not included.

## Running
The scripts were run on one workstation, and the paths in `run_nes.py`, `run_all.sh` and `inst_c0*.sh` are that machine's.
- Each pilot starts its own NES and API instance on its own ports (8650+) and cores, and stops it at the end.
- The scripts use the shared default NES login that is already used elsewhere in this repo.
- The offline stand-ins (`offline/standin.py`) need only numpy.
