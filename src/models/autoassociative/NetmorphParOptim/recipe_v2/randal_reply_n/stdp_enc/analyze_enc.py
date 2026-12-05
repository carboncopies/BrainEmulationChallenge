#!/usr/bin/env python3
"""stdp_enc results: scores every test raw with rc_score (cross-check scorer) + uncued-member completion, caps, transfer, training bias. Writes results_enc.json and prints tables."""
import sys, json, glob, math, numpy as np
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; sys.path.insert(0, RN + 'overnight/recall'); import rc_score as S
res = {}
for fn in sorted(glob.glob('runs/*_G*/raw_*.json')):
    d, rows = S.score(fn); sm = S.summarize(d, rows); mem = set(d['members']); sp = {int(k): np.array(v) for k, v in d['spikes'].items()}; K = len(mem)
    unc = {}
    for e, r in zip(d['events'], rows):
        if e['kind'] in ('p75', 'p50', 'p25', 'full'):
            cue = set(e['cue']); nonc = [m for m in mem if m not in cue]; t0 = e['t']
            f = sum(1 for m in nonc if m in sp and ((sp[m] >= t0) & (sp[m] < t0 + 30)).any()); unc.setdefault(e['kind'], []).append((f, len(nonc)))
    sm['uncued_members_firing_30ms'] = {k: [list(x) for x in v] for k, v in unc.items()}
    sm['n_cells_over_49p5'] = d['audit']['n_cells_over_49p5']; sm['n_pairs_combined_over_6p86'] = d['audit']['n_pairs_combined_over_6p86']; sm['max_pair'] = d['audit']['max_pair_ampa_plus_nmda']
    sm['transfer'] = {k: v for k, v in d['transfer'].items() if k != 'member_input_before_cap' and k != 'scaled_cells'}; sm['train'] = dict(dose=d['train_dose'], proto=d['train_proto'])
    mi = d['transfer']['member_input_before_cap']; v = np.array(list(mi.values())); ci = d['cell_excitatory_input_readback']; vr = np.array([ci[str(m)][2] for m in d['members']])
    sm['member_input_before_cap'] = dict(min=float(v.min()), median=float(np.median(v)), max=float(v.max())); sm['member_input_after'] = dict(min=float(vr.min()), median=float(np.median(vr)), max=float(vr.max()))
    res[d['tag']] = sm
    print(json.dumps({k: sm[k] for k in ('tag', 'gaba', 'K', 'full_ce', 'p75_ce', 'p50_ce', 'p50_complete', 'p25_recruit', 'p1_recruit', 'unrel_recruit', 'blank_spike', 'n_completing', 'completing_still_active', 'median_last', 'chain', 'n_cells_over_49p5', 'n_pairs_combined_over_6p86')}))
    print('   uncued members firing (n fired / n uncued) per event:', json.dumps(sm['uncued_members_firing_30ms']))
    print('   member input before cap', sm['member_input_before_cap'], 'after', sm['member_input_after'], 'transfer', json.dumps(sm['transfer']))
for fn in sorted(glob.glob('runs/*/raw_*.json')):
    d = json.load(open(fn))
    if 'bias' in d: print('TRAIN', d['tag'], 'dose', d['dose'], d['proto'], 'bias', json.dumps({k: round(v, 4) if isinstance(v, float) else v for k, v in d['bias'].items()}), 'outside spikes', d['n_spikes_outside_members'], 'extra member spikes', d['n_extra_spikes_members'], 'pyr_int moved', len(d['pyr_int_drift']), 'dec', d['n_decreased_all'], 'wall', round(d['wall_s']))
json.dump(res, open('results_enc.json', 'w'), indent=1)
