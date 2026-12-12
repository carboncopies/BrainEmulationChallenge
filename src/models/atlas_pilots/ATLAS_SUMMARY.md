# Circuit Atlas: one-page summary

Source: https://carboncopies.org/Atlas/, local copy `atlas_2026-12-11.html` (14 MB). The data lives in one inline script as JS literals. It was extracted without running the page (`../atlas_tools/extract.py`, then `build.py`) into:
- `circuits.json`: the structured data (below).
- `atlas_raw.json`: every literal, unchanged.

The 25 circuit schematics (base64 PNGs) were not extracted.

## What the Atlas contains

| Part | Count | In `circuits.json` |
|---|---|---|
| Circuits, in 7 families (Intro, The Core, Inhibition, Competition + Memory, Oscillators, Learning, Development) | 25 | `circuits[]` |
| Per-circuit research card: papers, proposed evaluation, optimizer plan | 25 | `description.research_summary`, `papers`, `success_criteria.proposed_evaluation`, `optimizer_plan` |
| "What structure cannot tell you" card: identifying data, falsifier, lesson | 25 | `success_criteria.identifying_*`, `falsifier`, `lesson` |
| Build/scoring dossier: architecture, pathway target, build mode, readiness, released/withheld data, model class, metric type | 25 | `build`, `success_criteria.scoring`, `qa_notes` |
| Proposed circuits ("Proposed circuits 9" tab): 3 acts, 9 paths, 60 blocks, 64 edges. Each block has incoming and outgoing state, build steps, validation (positive protocol, matched null, perturbation, metric, falsifier, pass criterion) and status. **Each edge names the state handed to the next block.** | 9 paths | `proposed_circuits` |
| Older "proposed directions": the same 9 titles, with node-level adds/test/exports | 9 | `proposed_directions_v1` |
| Hand-off checklist per built circuit (7 items: diagram, per-pathway target, versioned config, effective NetMorph directives, reports and seeds, target-vs-achieved report, tuned state and manifest) | 1 | `dossier_handoff_checklist` |

Each circuit has 1–2 axes, each with a rung. The axes are Architecture Depth, Architecture Complexity, Morphological Detail, Population Size, Dynamic Detail, Hidden Behavior, Cell Types and Learning. Parents and children give the inheritance DAG.

**State handed on, per circuit** (`state_handed_on`): the proposed-path nodes and roadmap blocks that inherit the circuit. #10 Recurrent Inhibition and #17 CA3 feed the most blocks (13 and 8). #1, #2, #4, #12, #13, #15 and #21 are inherited by no proposed block.

## Build modes and readiness (Atlas dossiers, as the Atlas states them)

- **stamp:** 13 circuits. Deterministic NES circuit; delays, conductances and weights set directly.
- **hybrid (grow + stamp):** 8 circuits.
- **grow:** 4 circuits (#17 CA3, #18 mushroom body, #19 V1, #24 map refinement). Only these need NetMorph config-space work as the main step.

Readiness: 13 buildable, 1 in progress (#17 CA3), 4 design, 3 provisional, 2 dependency-gated, 1 speculative, and 1 blocked (#3 Barlow–Levick).

## The three Intro circuits

| # | Circuit | Axis · rung | Mode | Readiness | Success, in one line |
|---|---|---|---|---|---|
| 01 | XOR (anchor) | Architecture Depth r1 | hybrid (grow + stamp) | buildable | Output fires on 01/10 and stays quiet on 00/11, on all 4 cases. The falsifier is a single threshold unit. |
| 02 | Reichardt | Dynamic Detail r1 | stamp (`OnsetDelay_ms`) | buildable | The response is tuned to one side of Δt = 0, and exceeds linear summation in the preferred direction. |
| 03 | Barlow–Levick | Morphological Detail r1 | stamp (strict build: cable) | **blocked** | Direction-selective veto plus a dendritic low-pass Vm signature. A point neuron with a stamped delay is the falsifier. |

Specs: `SPEC_01.md`, `SPEC_02.md`, `SPEC_03.md`. Method: `PROTOCOL.md`.

## Caveats

- The Atlas marks every circuit "implementation status not independently verified". Its pass criteria for roadmap blocks are mostly "uncalibrated: threshold must be set from the selected preparation".
- The papers carry per-paper verification notes, for example "README verified; not executed". We have not checked any of them.
