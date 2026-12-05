# NetMorph -> NES conversion: every neurite stored twice, axon/dendrite labels lost

Status: confirmed, root cause found, fix built and tested on a local branch. Nothing pushed, no MR. M = measured.

## 1. Evidence (M)
**Stored model V2T140** (155 cells; NetMorph dir vs NES model `ovg3-V2T140-0000`):

| | NetMorph output | NES file |
|---|---|---|
| segments | 1,163,095 (632,762 axon + 530,333 dendrite) | 2,326,190 cylinders in the header (exactly 2x) |
| dendrite list / axon list entries | | 1,163,095 / 1,163,095 (every neuron has equal list lengths, 155 of 155) |
| length per list | axon 3,152,324 um, dendrite 2,746,396 um (sum 5,898,720) | each list 5,898,720 um, i.e. each list holds both |
| receptors | | all 16,950 source and 10,711 target compartments are in the *axon* list; none in the dendrite list |

Neuron 0: NetMorph 10,999 axon + 725 dendrite segments = 11,724; the NES file has 11,724 entries in both lists.

**Small A/B growth** (32 cells, same design and seed, own instances on ports 8230 / 8250, since 8200-8212 were taken by something else):

| | old build (nes-linefix) | fixed build |
|---|---|---|
| header cylinders | 576,598 | 288,299 (= NetMorph total) |
| dendrite list / axon list | 288,299 / 288,299 | 69,895 / 218,404 (= NetMorph dendrite / axon) |
| neurons whose lists match NetMorph per neuron | 0 of 32 | 32 of 32 |
| receptor sources / targets | all in axon list / all in axon list | 1185 of 1185 in axon list / 951 of 951 in dendrite list |
| tester NES adapter | `duplicated`, labels inferred | `labelled`, labels read from file |

## 2. Root cause
- `ThirdParty/NetmorphCMake/Source/fibre_structure.hh:161-162`: `fibre_tree_op` has `do_dendrites = true; do_axons = true`.
- `NetmorphCMake/Source/neuron.cc:927-931`: `neuron::tree_op()` visits the dendrite trees only `if (op.do_dendrites)` and the axon trees only `if (op.do_axons)`.
- `Source/Core/Netmorph/NetmorphManagerThread.cpp:91-97` (`NeuriteBuild`, and its subclass `LIFCNeuriteBuild`, line ~153) never sets those flags. `NeuronBuild` runs it twice: `dendrites_build(false, ...)` then `axons_build(true, ...)` (lines 563-571; LIFC 719-727). Both runs therefore traverse **every** neurite, and only the name and the target list differ (`DendriteCompartmentIDs` vs `AxonCompartmentIDs`, lines ~137-141). The `n->tree_op(...)` calls set `parsing_fs_type` before, but `tree_op` does not read it.
- Consequences: each cylinder and compartment exists twice; the compartment label says "axon" or "dendrite" regardless of the real neurite; the second ("axon") pass overwrites `fs->cache.i`, so `SynapseBuild` (lines ~272-273: `AxonSegment()->cache.i`, `DendriteSegment()->cache.i`) gives receptors only the axon-pass copy for both ends.
- How Randal's similar case does it: the OBJ export `add_neuron_neurites()` in `NetmorphCMake/Source/network.cc:2722-2723` sets `neurites2obj.do_dendrites = !doaxon; neurites2obj.do_axons = doaxon;` before `n->tree_op(...)`. The conversion simply lacked that. (The flags were added for this use, see the comment above `fibre_tree_op`.)

## 3. Fix (branch `nes-conversion-neurite-fix`, worktree `/home/johnjose/BrainGenix/wt/nes-conversion-neurite-fix`, commit 59d5b5d76, local only)
One file, +12/-1, `Source/Core/Netmorph/NetmorphManagerThread.cpp`: the `NeuriteBuild` constructor now sets `do_dendrites = !_IsAxon; do_axons = _IsAxon;` (with a comment). `LIFCNeuriteBuild` inherits it through the base constructor. Based on master `dee7ee406` (1.7.1). Not touched: NES !268, NetmorphCMake !7, netmorph-weightspace-fable, rkoene's NES.

## 4. Test results (M)
Built Release, -j16, own instances only (stopped afterwards by `nesfarm down`).
- Counts and labels: table in section 1. Neurites stored once, labels kept, receptors source -> axon list, target -> dendrite list.
- Tester metrics, same 32-cell growth, old build and fixed build, each read from the NetMorph folder and from the NES model (`conv_fix/tester_compare.txt`): all length, reach and Pyr->Pyr p / spp metrics agree between the NetMorph path and the NES path, max relative difference 1e-8 on the fixed build (old build: also identical, see section 5).
- Caveat on the A/B: the NetMorph code in the old arm (nes-linefix) differs from the stock submodule in `synapse_formation_model.cc` (stock gave 31 connections vs 339). To isolate the fix I rebuilt the test binary with the linefix copy of that one file, then restored the stock file in the worktree; the commit contains only the conversion change. Binaries in `Binaries/` thus contain the linefix `synapse_formation_model.cc`.
- Reproducibility note: same seed and design, arbors identical in count and length, but pyramidal axon reach 146.67 vs 146.81 and synapses 1202 vs 1201. NetMorph growth is not bit-for-bit repeatable, consistent with the V2T090 observation.
- Not tested: a NES simulation on the fixed model (spiking behaviour, speed); LIFC (`LIFCNeuriteBuild`) path; unit tests (BUILD_TESTING off).

## 5. Effect on earlier tester numbers
- The tester already de-duplicated and re-labelled NES models (`rt/io_nes.py`, relabel by synapse role plus the one-axon-per-cell rule). Measured on V2T140 (155 cells): tester run on the NetMorph folder vs the old NES model gives ratio 1.00 for every length, reach, synapse and p metric (e.g. pyramidal dendrite 20,245.9 um both ways, interneuron axon 51,494.2 both). Same on the 32-cell growth. **No earlier tester number changes.**
- "Dendrites 1.3-3x literature" is a NetMorph growth property (pyramidal dendrite 20,246 um vs 12,481 in the profile, 1.6x), not a conversion artefact. It comes out the same from the NetMorph or the NES path.
- What the bug would have corrupted for anyone reading the NES file naively: the "dendrite" compartment list holds axon + dendrite, so per-cell dendrite length reads 1.68x too high for pyramidal cells (34,011 vs 20,246 um) and ~10x for interneurons (57,232 vs 5,738 um); total cylinder count and model file size are 2x. No such reading was used in our reported numbers.
- Models already grown and saved stay doubled; they need a regrow with the fixed binary to get labels in the file (the tester handles them as before).
- Whether the doubled compartments affected simulation results or speed was not measured here.
