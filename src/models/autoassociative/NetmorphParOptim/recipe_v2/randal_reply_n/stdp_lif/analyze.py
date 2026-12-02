#!/usr/bin/env python3
"""stdp_lif analysis (PREREGISTRATION_stdp.md measures). Reads raw/raw_*.json -> results.json, results_tables.md."""
import json, glob, sys, os, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/ripple_overlap_j'); sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe')
import ovlib as O
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_lif/'
NP = 96; WIN = 30.0; CAP = 6.86; ICAP = 49.5

def first_cue_t(e): return min(t for t, c in e['cues']) if e['cues'] else e['t']

def score_test(d):
    sp = {int(k): np.array(v) for k, v in d['spikes'].items()}; pats = d['patterns']; rows = []
    for e in d['events']:
        t = first_cue_t(e); cue = set(e['cue']); P = set(pats[e['p']]) if e['p'] >= 0 else set()
        allp = set(c for Q in pats for c in Q)
        def fired(c, a, b): return c in sp and np.any((sp[c] >= a) & (sp[c] < b))
        nonc = [c for c in P if c not in cue]
        got = [c for c in nonc if fired(c, t - 0.01, t + WIN)]
        others = [c for c in range(NP) if c not in P and c not in cue]
        spur = [c for c in others if fired(c, t - 0.01, t + WIN)]
        pyr_after = [x for c in range(NP) if c in sp for x in sp[c] if t - 0.01 <= x < t + 2900 and not (c in cue and x < t + 2.0)]
        last = (max(pyr_after) - t) if pyr_after else None
        n450 = sum(1 for c in (P if P else range(NP)) if c in sp for x in sp[c] if t - 0.01 <= x < t + 450)
        unrel_mem = [c for c in allp if fired(c, t - 0.01, t + WIN)] if e['kind'] == 'unrel' else []
        rows.append(dict(kind=e['kind'], p=e['p'], cue=e['cue'], complete=len(got) == len(nonc), recruit=len(got) > 0, n_got=len(got), n_nonc=len(nonc),
                         spurious=len(spur), last_ms=last, spikes450_per_member=(n450 / len(P)) if P else n450, blank_pyr=len(pyr_after) if e['kind'] == 'blank' else None,
                         unrel_members=len(unrel_mem)))
    return rows

def weights_summary(d):
    D, G = O.load(d['key']); pats = d['patterns']; L = {(a, b): (w, g, wz) for a, b, w, g, wz in d['learned']}
    W = 0.2 * (D.G > 0)
    for (a, b), (w, g, wz) in L.items(): W[a, b] = w
    F = W * D.G; F0 = 0.2 * D.G
    fw, bw = [], []
    for P in pats:
        for a in P:
            for b in P:
                if a != b and G[a, b] > 0: (fw if a < b else bw).append(W[a, b])
    pp = F[:NP, :NP]; tot = pp.sum(0); tot0 = F0[:NP, :NP].sum(0); mem = [c for P in pats for c in P]
    return dict(fwd_mean_w=round(float(np.mean(fw)), 4), fwd_n=len(fw), fwd_ge095=int(sum(x >= 0.95 for x in fw)), bwd_mean_w=round(float(np.mean(bw)), 4), bwd_n=len(bw),
                n_moved=len(L), n_decreased=d['n_decreased'], max_decrease=round(max([wz - w for w, g, wz in L.values()] + [0.0]), 5),
                pyrint_moved=sum(1 for (a, b) in L if b >= NP), pyrpyr_moved=sum(1 for (a, b) in L if b < NP),
                pairs_over_cap_after=int((pp > CAP + 1e-6).sum()), pairs_over_cap_before=int((F0[:NP, :NP] > CAP + 1e-6).sum()),
                learned_pairs_over_cap=int(sum(1 for (a, b), (w, g, wz) in L.items() if b < NP and w * g > CAP + 1e-6)),
                max_learned_pair_nS=round(max([w * g for (a, b), (w, g, wz) in L.items() if b < NP] + [0.0]), 2),
                members_over_icap_before=int(sum(tot0[c] > ICAP for c in mem)), members_over_icap_after=int(sum(tot[c] > ICAP for c in mem)),
                cells_over_icap_before=int((tot0 > ICAP).sum()), cells_over_icap_after=int((tot > ICAP).sum()), max_member_input_after=round(float(max(tot[c] for c in mem)), 1))

def train_readout(d):
    sp = {int(k): np.array(v) for k, v in d['train_spikes'].items()}; pats = d['patterns']; out = {}
    reps = max(e['rep'] for e in d['train_events']) + 1
    for lab, rr in (('first10', range(0, 10)), ('last10', range(reps - 10, reps))):
        n = any_ = all_ = 0; spur = 0
        for e in d['train_events']:
            if e['kind'] != 'cue50' or e['rep'] not in rr: continue
            P = pats[e['p']]; nonc = [c for c in P if c not in e['cue']]; t = e['t']
            got = [c for c in nonc if c in sp and np.any((sp[c] >= t) & (sp[c] < t + WIN))]
            n += 1; any_ += len(got) > 0; all_ += len(got) == len(nonc)
            spur += any(c in sp and np.any((sp[c] >= t) & (sp[c] < t + WIN)) for c in range(NP) if c not in P)
        out[lab] = dict(n=n, recruit=any_, complete=all_, spurious_events=spur)
    return out

def agg(rows, kind):
    r = [x for x in rows if x['kind'] == kind]; return r

def main():
    res = {}
    for f in sorted(glob.glob(HERE + 'raw/raw_*.json')):
        d = json.load(open(f)); rows = score_test(d)
        s = dict(tag=d['tag'], weights=weights_summary(d), train=train_readout(d), program=d.get('program'), wall_s=round(d['wall_s']))
        for k in ('full', 'lif50', 'p75', 'p50', 'p25', 'p1'):
            r = agg(rows, k); s[k] = dict(n=len(r), complete=sum(x['complete'] for x in r), recruit=sum(x['recruit'] for x in r), spurious_events=sum(x['spurious'] > 0 for x in r),
                                          per_pattern_complete=[sum(x['complete'] for x in r if x['p'] == p) for p in (0, 1)])
        comp = [x for x in rows if x['kind'] in ('full', 'lif50', 'p75', 'p50') and x['complete']]
        rec = [x for x in rows if x['kind'] in ('p75', 'p50', 'p25', 'p1', 'lif50') and x['recruit']]
        s['completing_last_ms'] = sorted(round(x['last_ms'], 1) for x in comp if x['last_ms'] is not None)
        s['median_last_ms_completing'] = float(np.median(s['completing_last_ms'])) if s['completing_last_ms'] else None
        s['median_last_ms_full'] = float(np.median([x['last_ms'] for x in rows if x['kind'] == 'full' and x['last_ms'] is not None])) if any(x['kind'] == 'full' for x in rows) else None
        s['median_spikes450_per_member_full'] = float(np.median([x['spikes450_per_member'] for x in rows if x['kind'] == 'full']))
        s['median_spikes450_per_member_completing'] = float(np.median([x['spikes450_per_member'] for x in comp])) if comp else None
        s['blank_pyr_spikes'] = [x['blank_pyr'] for x in rows if x['kind'] == 'blank']
        s['unrel_members_recruited'] = [x['unrel_members'] for x in rows if x['kind'] == 'unrel']
        s['unrel_any_pyr'] = sum(1 for x in rows if x['kind'] == 'unrel' and x['spurious'] > 0)
        p75ok = all(s['p75']['per_pattern_complete'][p] >= 3 for p in (0, 1))
        s['PASS'] = bool(p75ok and s['p25']['recruit'] == 0 and sum(s['blank_pyr_spikes']) == 0 and sum(s['unrel_members_recruited']) == 0 and s['median_last_ms_completing'] is not None and s['median_last_ms_completing'] <= 100)
        s['rows'] = rows; res[d['tag']] = s
    json.dump(res, open(HERE + 'results.json', 'w'), indent=1, default=float)
    L = ['| condition | full | LIFtest 50% cue | 75% (per pattern) | 50% | 25% recruit | 1-cell recruit | spurious events (75/50%) | median last spike, completing (ms) | spikes/member 450 ms (full) | blank Pyr spikes | unrelated -> members | PASS |', '|' + '---|' * 13]
    for t, s in res.items():
        L.append('| %s | %d/%d | %d/%d | %d/%d (%d, %d) | %d/%d | %d/%d | %d/%d | %d, %d | %s | %.1f | %d | %d | %s |' % (t, s['full']['complete'], s['full']['n'], s['lif50']['complete'], s['lif50']['n'],
                 s['p75']['complete'], s['p75']['n'], *s['p75']['per_pattern_complete'], s['p50']['complete'], s['p50']['n'], s['p25']['recruit'], s['p25']['n'], s['p1']['recruit'], s['p1']['n'],
                 s['p75']['spurious_events'], s['p50']['spurious_events'], s['median_last_ms_completing'], s['median_spikes450_per_member_full'], sum(s['blank_pyr_spikes']), sum(s['unrel_members_recruited']), s['PASS']))
    L += ['', '| condition | moved pairs (Pyr->Pyr / Pyr->Int) | decreases | fwd pattern pairs mean w (>=0.95 of n) | bwd mean w (n) | learned pairs > 6.86 nS (max nS) | Pyr pairs > 6.86 before -> after | members > 49.5 nS before -> after (max) | all cells > 49.5 before -> after | training 50% cue recruit/complete first10 -> last10 | wall s |', '|' + '---|' * 11]
    for t, s in res.items():
        w = s['weights']; tr = s['train']
        L.append('| %s | %d / %d | %d (max %.4f) | %.3f (%d of %d) | %.3f (%d) | %d (%.2f) | %d -> %d | %d -> %d (%.1f) | %d -> %d | %d/%d/%d -> %d/%d/%d | %d |' % (t, w['pyrpyr_moved'], w['pyrint_moved'], w['n_decreased'], w['max_decrease'],
                 w['fwd_mean_w'], w['fwd_ge095'], w['fwd_n'], w['bwd_mean_w'], w['bwd_n'], w['learned_pairs_over_cap'], w['max_learned_pair_nS'], w['pairs_over_cap_before'], w['pairs_over_cap_after'],
                 w['members_over_icap_before'], w['members_over_icap_after'], w['max_member_input_after'], w['cells_over_icap_before'], w['cells_over_icap_after'],
                 tr['first10']['recruit'], tr['first10']['complete'], tr['first10']['n'], tr['last10']['recruit'], tr['last10']['complete'], tr['last10']['n'], s['wall_s']))
    open(HERE + 'results_tables.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__': main()
