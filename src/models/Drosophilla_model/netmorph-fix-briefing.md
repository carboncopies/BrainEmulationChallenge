# Briefing: Netmorph synapse-contact fix (v2026.11.0) for the sample rerun

Background for rerunning Tiffany's sample-network collection (the first run made
700 networks with the old Netmorph). Written 2026-12-02.

## What changed in Netmorph

- **Contact-point fix (John Jose, NetmorphCMake `f9c1bfa`).** The
  crossing-line-piece synapse formation model computed the axon contact point
  with `tx/qx` (wrong except for axon pieces along +x). It now uses `tx/PQ`,
  which finds many more true axon–dendrite crossings.
  - On the xor_scnm tutorial config, candidate synapses went from 1,003 to
    3,538, about 3.5 times as many. Other configs will also gain synapses, by
    an amount that depends on the config.
  - Every synapse still respects `D_synmax`. This was checked for both
    formulas, and every synapse point lies on its named axon or dendrite piece.
- **Switch:** `synapse_contact_fraction=corrected|legacy`. The compiled-in
  default is `corrected`. `legacy` reproduces the old behaviour and is set only
  in the xor_scnm tutorial config. Each run's `_report` file has a line
  "Axon contact fraction (synapse_contact_fraction): corrected (tx/PQ)" or
  "legacy (tx/qx)". An unknown value writes a warning to the `_warnings` file
  and uses `corrected`.
- **New `maxfibredistance` defaults** (from the dendritic-spine work, also in
  this release): synapses onto multipolar non-pyramidal cells, and all synapses
  from them, now default to 0.1 µm instead of 1.0 µm. This only matters for
  configs that use that cell type without setting `D_synmax.*` themselves.
- **Release:** NetmorphCMake tag `v2026.11.0` (`e9fcedc`). BrainGenix-NES
  `master` uses it since merge `f19b472`. Details are in NetmorphCMake
  `Source/doc/branch-chain-2026-11.md`.

## What this means for the rerun

1. **Use a NES build that contains the fix.** Pull NES `master` (at or after
   `f19b472`) and run `git submodule update` so that
   `ThirdParty/NetmorphCMake` is at `e9fcedc` / `v2026.11.0`. Rebuild NES and
   restart the NES server(s) used for the collection. A server started from an
   old binary still runs the old formula.
2. **Make sure the sample configs don't set `synapse_contact_fraction=legacy`.**
   That line belongs only in the xor_scnm tutorial config. Check that the
   `_report` of the first new samples says `corrected (tx/PQ)`.
3. **Keep the old 700 samples separate,** and record for every new sample the
   NetmorphCMake version (`v2026.11.0`), the formula (`corrected`) and the
   random seed. Old and new samples are not comparable one-to-one: the same
   seed grows a network with more synapses now.
4. **Expect changed statistics.** Synapse and connection counts per network
   will be higher. Morphology (segment counts) is unchanged by the fix, though
   the new `maxfibredistance` defaults can matter if multipolar non-pyramidal
   cells are used.
5. **Reproducibility caveat.** A given seed reproduces exactly with the same
   binary. Between different builds, tiny floating-point differences can occur
   (memory-address-ordered sums in `cell_attraction`), occasionally changing a
   synapse or two. Collect all samples with one build. See NetmorphCMake
   `Source/doc/determinism.md`.

## Netmorph usage pitfalls

- Standalone Netmorph reads a config only via `include=<file>`. A bare path is
  silently ignored, and Netmorph quietly runs on built-in defaults.
- Output files are named after the config path plus a minute timestamp. Give
  each standalone run its own config copy in its own folder, or runs started in
  the same minute overwrite each other's output.
