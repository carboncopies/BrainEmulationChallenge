"""(added 2026-12-31) What each part of the report measures, in plain words, shown next to the result (Randal, Dec 11). One place for all texts:
report.html takes them from here. tests/test_report.py fails when a metric family has no explanation, so add one together with a new measure.

FAMILIES: (metric family, title, what was measured, how to read it, always shown in the checks tab?). A family is everything in the metric id
before the type names, e.g. length.axon in length.axon.pyramidal. Families that are not always shown appear in the checks tab when the profile
has an entry for them, and always in the tab with all metrics."""

FAMILIES = [
 ('proportion', 'Cell-type proportions', 'The number of cells of a type divided by the number of all cells in the model.', 'Compare with the tissue only if the model is meant to have its natural mix of cells; small models often have extra interneurons on purpose.', True),
 ('cells_per_volume', 'Cells per volume', 'The number of cells (all, or of one type) divided by the volume they were placed in, in cells per mm³. The volume is that of the region in the Netmorph file; the note in the row says so if another volume had to be used.', 'Axons and dendrites may grow outside this volume. Without region geometry the outline of the cell bodies is used, which is too small, so the density comes out too high.', True),
 ('cells_total', 'Cells in total', 'The absolute number of cells in the tissue, given by the profile for scale.', 'The tester has no such measure for a model.', True),
 ('count', 'Cell counts', 'The absolute number of cells of a type in the animal, given by the profile for scale.', 'The tester has no such measure for a model.', True),
 ('length.dendrite', 'Total dendrite length per cell', 'For every cell, the lengths of all its dendrite pieces added up, in µm.', 'Catches dendrites that are far too long or too short. It says nothing about where the dendrites are.', True),
 ('length.axon', 'Total axon length per cell', 'For every cell, the lengths of all its axon pieces added up, in µm.', 'A real axon often leaves the small patch that is modelled, so a model axon can be much shorter than a whole one.', True),
 ('length.unclassified', 'Length that is neither axon nor dendrite', 'For every cell, the length of the neurite the tester could not call axon or dendrite, in µm.', 'Only in models from old NES files. It should be close to 0; otherwise the axon and dendrite measures miss that length.', False),
 ('reach_max.dendrite', 'Farthest reach of dendrites', 'For every cell, the straight-line distance from the soma centre to the farthest point of its dendrites, in µm.', 'One long branch is enough for a high value; the mean distance below says where most of the dendrite is.', True),
 ('reach_max.axon', 'Farthest reach of axons', 'For every cell, the straight-line distance from the soma centre to the farthest point of its axon, in µm.', 'One long branch is enough for a high value; the mean distance below says where most of the axon is.', True),
 ('reach_max.unclassified', 'Farthest reach of unclassified neurite', 'As for axons and dendrites, for neurite that could not be called either.', 'Only in models from old NES files.', False),
 ('reach_mean.dendrite', 'Mean distance of dendrite from the soma', 'For every cell, the distance of its dendrite from the soma centre, averaged over the dendrite length, in µm.', 'Low next to the farthest reach means most of the dendrite stays near the soma.', True),
 ('reach_mean.axon', 'Mean distance of axon from the soma', 'For every cell, the distance of its axon from the soma centre, averaged over the axon length, in µm.', 'Low next to the farthest reach means most of the axon stays near the soma.', True),
 ('reach_mean.unclassified', 'Mean distance of unclassified neurite', 'As for axons and dendrites, for neurite that could not be called either.', 'Only in models from old NES files.', False),
 ('targets', 'Target cells per cell', 'For every cell, the number of different cells its axon makes at least one synapse on: all of them, and per type ("to"). A cell is not counted as its own target.', 'Only cells inside the model count, so numbers from whole tissue are higher.', True),
 ('sources', 'Source cells per cell', 'For every cell, the number of different cells that make at least one synapse on it: all of them, and per type ("from"). A cell is not counted as its own source.', 'Only cells inside the model count. A mean far above the median means a few hub cells collect many inputs.', True),
 ('conn_prob', 'Connection probability', 'Of all possible pairs (a cell of the first type, a different cell of the second type), the share with at least one synapse from the first to the second.', '0 = never connected, 1 = every pair connected. The tab Pathways shows how it changes with distance.', True),
 ('syn_axon', 'Synapses made per cell', 'For every cell, the number of synaptic contacts its axon makes: all, and per target type ("to"). Several contacts on the same cell all count.', 'The total also has contacts of a cell on itself; the numbers per type do not.', True),
 ('syn_dendrite', 'Synapses received per cell', 'For every cell, the number of synaptic contacts it receives: all, and per source type ("from").', 'Only contacts from cells inside the model; tissue numbers also have the inputs from outside.', True),
 ('syn_per_pair', 'Contacts per connected pair', 'For every connected pair of cells, the number of synaptic contacts from the first to the second.', 'Pairs without a contact are left out, so the lowest possible value is 1.', True),
 ('ball_index', 'Centre against rim: ball index', 'Neurite length density in the inner third of the region\'s radius divided by the density in its outer third, in a flat slab around the middle depth.', 'About 1 = as dense in the centre as at the rim. Far above 1 = the neurite is balled up in the centre. It only sees a pile-up in the centre; the pile-up measures see one anywhere. 1e9 stands for an empty rim.', True),
 ('pileup_crowding', 'Pile-up: crowding against an even spread', 'How dense the place is where an average µm of this neurite lies (length per heat-map voxel), divided by the same for an even spread: the same arbors, each turned by a random angle and put on a cell placed at random in the same region.', '1 = no pile-up. 3 = this neurite lies in places 3 times as dense as when the same arbors are evenly spread, because arbors of different cells come together there. An arbor coiled up on itself is not seen here, but in the tortuosity.', False),
 ('pileup_cv', 'Pile-up: unevenness', 'Standard deviation of the neurite length density divided by its mean, over the heat-map voxels this neurite is in.', '0 = the same density everywhere. The value depends on how many cells there are and how large the region is, so compare it with the even spread and not between models. When all neurite sits in one compact ball it looks even; the crowding does not miss that.', False),
 ('pileup_cv_even', 'Pile-up: unevenness of the even spread', 'The unevenness when the same arbors are turned and put on evenly spread cells in the same region. The numbers are over the repeated draws.', 'What the geometry, cell numbers and arbors of this model give without any pile-up.', False),
 ('pileup_top10', 'Pile-up: densest tenth', 'Share of the neurite length in the densest 10% of the heat-map voxels this neurite is in.', '0.1 = the same density everywhere; close to 1 = nearly all length in a few places.', False),
 ('pileup_top10_even', 'Pile-up: densest tenth of the even spread', 'The same share when the arbors are turned and put on evenly spread cells in the same region. The numbers are over the repeated draws.', 'What this model gives without any pile-up.', False),
 ('pileup_clusters', 'Pile-up: dense clusters', 'Number of separate places where at least 3 neighbouring voxels are more than 5 times as dense as this neurite\'s mean.', 'One large cluster is a ball; several mean the neurite gathers in several places. Small ones also appear by chance, so read it with the next measure.', False),
 ('pileup_cluster_share', 'Pile-up: length inside dense clusters', 'Share of the neurite length that lies inside those dense clusters.', 'Close to 0 = no real pile-up, however many clusters there are.', False),
 ('targets_frac', 'Share of the available targets reached', 'For every cell, the number of different cells of the second type it contacts, divided by how many there are in the model (itself left out).', '1 = the cell reaches everyone, so the patch is too small to limit its connections.', False),
 ('conn_dist_ratio', 'Do contacts depend on distance?', 'Median distance between the somata of connected pairs, divided by the median distance of all pairs of these two types.', 'About 1 = distance makes no difference; well below 1 = cells mostly connect to near ones. The tab Pathways has the full curves.', False),
 ('tip_path', 'Path length to the tips', 'For every end point of an axon or dendrite, the length of the path along the tree, from where the neurite leaves the soma, in µm.', 'How far a signal travels, unlike the straight-line reach.', False),
 ('tortuosity', 'Tortuosity', 'For every end point of an axon or dendrite, the path along the tree divided by the straight line to the soma.', '1 = straight; large = winding or coiled up on itself.', False),
 ('half_length_radius', 'Distance that holds half the length', 'For every cell, the distance from its own soma within which half of its axon or dendrite length lies, in µm.', 'Small next to the farthest reach means the arbor is concentrated near its soma.', False),
 ('syn_path_from_soma', 'Distance of synapses from the soma', 'For every contact, the path along the receiving neurite from where it leaves the soma, in µm.', 'Contacts far out usually have less effect at the soma.', False),
 ('autapses', 'Contacts of a cell on itself', 'For every cell, the number of synaptic contacts its axon makes on the cell itself.', 'These are left out of targets, sources and connection probabilities.', False),
 ('pathway.off_share', 'Contacts on pathways that are not expected', 'Share of all contacts that are on pathways the profile does not list as expected.', '0 = all contacts are on expected pathways. The tab Pathways shows which ones are not.', False),
 ('g_exc', 'Excitatory conductance per cell', 'For every cell, conductance times weight of all excitatory contacts it receives, added up, in nS.', 'The most excitation it could get if all its inputs were active together. Only for NES model files.', False),
 ('g_inh', 'Inhibitory conductance per cell', 'For every cell, conductance times weight of all inhibitory contacts it receives, added up, in nS, as a positive number.', 'The most inhibition it could get if all its inputs were active together. Only for NES model files.', False),
 ('g_in', 'Conductance per cell and source type', 'As above, for the contacts from one type of cell ("from").', 'Shows which cells the excitation or inhibition comes from. Only for NES model files.', False),
]

TABS = {
 'checks': 'Every measure of the model for which this profile has a number from the literature (or a stated design value) is compared with it here. Under each heading: what was measured, and how to read it. n = how many cells, pairs or contacts the numbers are taken over; the mean is compared unless the row names another statistic.',
 'paths': 'Which types of cells connect to which, and whether that depends on how far apart they are. A pathway is all synapses from one type of cell to another.',
 'pathway_table': 'Contacts = number of synapses on the pathway (those of a cell on itself left out). Share = part of all contacts in the model. Connection probability = share of the possible pairs of cells that have at least one contact. Contacts per pair = median over the connected pairs. Expected = the profile lists this pathway for the tissue; "no" is not an error by itself: the pathway may be real but weak, or its weights can be set to 0.',
 'distance': 'For each pathway, all pairs of cells are sorted by the distance between their somata, in steps of 50 µm. A bar is the share of the pairs at that distance that are connected; the dashed line is the share over all distances. Bars that fall from left to right: cells mostly connect to near ones, as in most tissue. Flat: distance makes no difference, for example because axons and dendrites are long compared with the patch, or because all axons gather in one place. Pale bars have fewer than 10 pairs, so their height says little. All panels have the same scale; pathways without any contact are left out.',
 'heat': 'The space around the model is divided into cubes (voxels). In each, the neurite length, or the number of somata or synapses, is added up and divided by the volume. The pictures show where the model is dense.',
 'heat_pile': 'Is the neurite piled up somewhere, more than its cell numbers and region would give? Crowding compares the model with an even spread of the same arbors, each turned by a random angle and put on a cell placed at random in the same region: it says how many times denser the place is where an average µm of the neurite lies. About 1 = no pile-up; clearly above 1 = arbors of different cells gather in the same places. Unevenness = standard deviation divided by mean of the density over the voxels the neurite is in. Densest tenth = share of the length in the densest 10% of those voxels. "Even" gives both for the even spread (lowest – highest of the repeated draws); they can look fine when everything sits in one compact ball, so judge by the crowding. Dense clusters = places with at least 3 neighbouring voxels more than 5 times as dense as the mean. An arbor coiled up on itself is coiled in the even spread too: see the tortuosity in All metrics.',
 'heat_3d': 'All voxels above the threshold, seen from the side; drag to turn. The brighter, the denser. Raise the threshold to see only the densest places: one lump in the middle is a ball, several lumps are separate pile-ups.',
 'radial': 'How dense the neurite is at each distance from the centre of the region, all cells of a type together.',
 'ball': 'Density in the inner third of the radius divided by the density in the outer third, in the slab. About 1 = as dense in the centre as at the rim; far above 1 = balled up in the centre; 1e9 = nothing at the rim. A small region gives up to about 2 without any pile-up, because fewer cells reach the rim.',
 'dynamics': 'What the cells do in a simulation, measured from recorded spikes. It is filled only when such a recording is found; all other tabs are about structure. The tester has no targets for dynamics yet, so it does not judge them. Only trials that come with the experimenter\'s own criteria get a verdict.',
 'dyn_activity': 'All spikes in the recording, by type of cell. The rate is averaged over all cells of the type and the whole run, stimulation included.',
 'dyn_recall': 'Each row is one kind of cue in one recording. full, p75, p50, p25 = that share of the memory is made to fire; p1 = a single member; unrel = cells outside the memory; blank = no cue. "cue 4 of 8" = 4 of the 8 cells of the memory. Rows with the same cue are next to each other, so runs with inhibition (GABA) on and off compare directly.',
 'dyn_background': 'Spikes of principal cells more than 500 ms after any cue. Without background input in the run this is 0 unless the network keeps itself active, so it then says nothing about spontaneous activity.',
 'dyn_score': 'The stimulation trials scored against the criteria the experimenter stored with them. These are the experimenter\'s own targets, not those of the tester\'s profile.',
 'all': 'Every number the tester computed, also those the profile has nothing to compare with. n = how many cells, pairs or contacts; sd = standard deviation; p10 and p90 = the values that 10% and 90% of them stay below. Measures with n = 1 are one number for the whole model.',
 'model': 'Which model was tested, how the tester read it, and what it had to assume. Check this first when a result looks odd.',
}

GRIDS = {
 'axon_length': 'Axon length in each voxel, in km per mm³ (the same number as µm per µm³).',
 'dendrite_length': 'Dendrite length in each voxel, in km per mm³ (the same number as µm per µm³).',
 'unclassified_length': 'Length of neurite that could not be called axon or dendrite, in km per mm³.',
 'soma': 'Cell bodies in each voxel, in cells per mm³. Shows where the cells were placed.',
 'synapse': 'Synaptic contacts in each voxel, in contacts per mm³. Shows where the cells connect.',
}

MODEL_ROWS = {
 'name': 'Name in this report.', 'input format': 'netmorph = grown network as text files; nes = saved NES model.', 'path': 'Where it was read from.', 'cells': 'Number of cells per type.',
 'volume': 'Used for the cells per volume.', 'region': 'Where the cells were placed. For a hexagon, radius is that of the disc with the same area.', 'neurite segments': 'Straight pieces the axons and dendrites are made of.',
 'synaptic contacts': 'One per synapse, not per receptor.', 'autapse contacts': 'Contacts of a cell on itself.', 'axon/dendrite labels': 'How the tester knows which neurite is axon.',
 'radii': 'Whether fibre thickness was read.', 'cell types': 'Where the type of each cell comes from.', 'grid': 'The voxels of the heat map.',
 'length check (um)': 'Total length in the model and in the heat map; they should be the same.',
}

# (added 2026-12-31) the dynamic measures (rt/dynamics.py): id there, column title, what was measured, how to read it
DYNAMICS = [
 ('recall_fraction', 'Recalled', 'Of the members of the memory that were not in the cue, the share that fires within 50 ms after the cue. Members are the principal cells that spiked while the memory was encoded.', 'Only 100% is completion. Less is a partial recall; whether that is of use to a circuit downstream is not judged.'),
 ('core', 'Core / sometimes / never', 'Of the members tested: how many were retrieved in at least 80% of the events in which they were not in the cue, how many in fewer, and how many never.', 'The core is the memory this cue really brings back. Many "sometimes" means the recall depends on which cells are in the cue.'),
 ('latency_ms', 'First spike after', 'For each event, the median time from the cue to the first spike of the retrieved members, in ms; the median over the events is shown.', 'A few ms: recall in one or two steps from cell to cell.'),
 ('latency_sd_ms', 'Spread', 'For each event, the standard deviation of those first-spike times, in ms; the median over the events is shown.', 'A wide spread means recall unfolds step by step, so inhibition may cut off the late members.'),
 ('spikes_per_member', 'Spikes per member', 'The number of spikes of each member that fires in the 50 ms, cued ones too; the median.', '1 = single spikes.'),
 ('burst_fraction', 'Bursts', 'Of the members that fire, the share with two spikes less than 6 ms apart.', 'Real CA3 cells do burst; a reference value has still to be chosen.'),
 ('duration_ms', 'Duration', 'Time from the cue to the last spike of any principal cell within 500 ms, in ms: the median and the longest.', 'Recall should end by itself, quickly. A value near 500 ms, or near the time to the next cue, means it does not.'),
 ('late_spikes', 'Late spikes', 'Spikes of principal cells from 100 ms to 2.5 s after the cue, all events together. The next cue ends the count.', '0 = the activity has ended. A dash means the cues follow each other too quickly to tell.'),
 ('inhibition_delay_ms', 'Interneurons after', 'Time from the first spike of a retrieved member to the next spike of an interneuron, in ms; the median.', 'Shorter than the spread of the recall means inhibition arrives while recall is still going on.'),
 ('spurious', 'Spurious cells', 'Principal cells that fire within 50 ms although they are neither in the cue nor in the memory, all events together.', '0 = the recall stays within the memory.'),
 ('spikes_per_cue_spike', 'Spikes per cue spike', 'Only for cues of cells outside the memory: spikes of the other principal cells divided by the spikes of the cue cells.', 'Below 1 = activity that starts outside the memory does not spread.'),
]

def family(metric):
    """The explained family a metric id belongs to (longest match), or None."""
    best = None
    for f in FAMILIES:
        if (metric == f[0] or metric.startswith(f[0] + '.')) and (best is None or len(f[0]) > len(best)): best = f[0]
    return best

def payload():
    return dict(families=[dict(id=i, title=t, what=w, read=r, always=a) for i, t, w, r, a in FAMILIES], tabs=TABS, grids=GRIDS, model=MODEL_ROWS, dynamics=[dict(id=i, title=t, what=w, read=r) for i, t, w, r in DYNAMICS])
