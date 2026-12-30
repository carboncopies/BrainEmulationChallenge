# Randal's autoassociative recipe at BEC 0a70345c (read 2026-12-29)

1. **File:** `src/models/autoassociative/nesvbp-autoassociative`, 366 lines. Changed by rkoene in 0d675abf (fibre diameters, hexagonal patch) and f7018bd0 (D_synmax onto interneurons), both 2026-12-28 and co-authored by Claude. Its base dates from 2025-06/08. It needs the Netmorph of 2026-12 (NES eef6f1819).
2. **Cells:** one region `In` with 16 pyramidal cells and 16 interneurons (32 in all; R1 had 146 = 128 pyramidal + 18 interneurons). Min separation 10 µm, 20 µm thick, centerZ −300, days=20, seed 20240628.
3. **Diameters:** `rall` is removed. Netmorph's new default `path_distance` applies, which tapers each fibre by kind and path distance (pyramidal axon far end 0.29 µm, interneuron axon 0.35 µm). Fibres avoid each other (`avoid_fibres`, default on, needs path_distance).
4. **Patch:** a hexagon replaces the disc. Its radius of 110 µm (center to corner) gives the same area as the old disc of r=100. With `attraction_wraparound=In`, axons are attracted as if the tissue continued sideways. `attraction_half_distance=3` µm makes attraction fade where the summed pull is weak (dm_weight 0.2). Together these stop axons balling up at the center.
5. **D_synmax** is the gap between fibre surfaces, not center lines:
   - Pyr→Int 0.2 and Int→Int 0.2 (set in this file).
   - Pyr→Pyr 1.0 and Int→Pyr 0.1 (Netmorph defaults; unchanged).
   - The file's reason for 0.2: boutons reach about 0.17 µm beyond the axon cylinder, plus a 0.02 µm cleft (Shepherd & Harris 1998; Karube 2004).
6. **Encoding/recall:** the recipe has none. `autoassociative_acquisition.py` prints that it "does not yet carry out correct encoding and retrieval testing". Recall exists only as an offline structural label in `pattern_capacity.py` (rkoene, 2026-12-18):
   - A pair is usable at ≥ 6.86 nS summed AMPA, i.e. ≥ 8 synapses.
   - The cue is any 4 of a pattern's 8 cells, with iterative spread.
   - No theta, ACh or plasticity.
7. **Our plan has no counterpart here.** It has rall plus center-line contacts, 146 cells, D_IP 0.40 for Int→Pyr (a center-line value; Randal keeps Int→Pyr at 0.1 between surfaces and raises only the pathways onto interneurons), COMP-06 ×2 pair strength, and COMP-09 inhibition through structure. None of those appear in the recipe, and neither does fair (b) (Pyr→Pyr p ≈ 0.24 by regrowth) or an encoding phase.
8. **Questions (a)–(j), against what the recipe actually does:**
   - (a) theta/ACh encoding: no answer; there is no encoding phase.
   - (b) D_IP 0.40: not answered, but **made obsolete**. Our 0.40 was set under the center-line rule. Under the surface rule, Int→Pyr must be measured again (it might reach A-09/B-05 at a lower value). His choice to leave Int→Pyr at 0.1 is a hint, not an approval.
   - (e) fair (b) vs COMP-06: a hint only. His label counts a pair as usable by its synapse count (structure), not by scaled strength, which is closer to fair (b).
   - (c), (d), (f), (g), (h), (j): not touched. (i) concerns MRs, not the recipe.
   - In practice it answers none of them. It changes the ground that (b), and the counts behind (e) and COMP-09, rest on.
