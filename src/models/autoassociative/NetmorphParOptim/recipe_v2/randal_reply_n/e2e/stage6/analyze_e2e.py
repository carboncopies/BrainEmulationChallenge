#!/usr/bin/env python3
"""e2e copy of stdp_lif/analyze.py scoring (same definitions: complete = every non-cue member fires within 30 ms of the first cue spike;
last spike = last pyramidal spike within 2.9 s; caps 6.86 nS per pair and 49.5 nS per cell), with pyramidal ids from the dump
(two-region layout: interneurons are ids 0-19). usage: analyze_e2e.py KEY DUMP RAW [RAW...] -> prints a table, writes stdp_results.json"""
import json, sys, os, numpy as np
WIN = 30.0; CAP = 6.86; ICAP = 49.5
key, dump = sys.argv[1], sys.argv[2]
dj = json.load(open(dump)); N = len(dj['neurons']); types = np.array([n['soma_type'] for n in dj['neurons']]); PYR = [int(i) for i in np.where(types == 1)[0]]
G = np.zeros((N, N))
for c in dj['connections']:
    if c['type'] == 1: G[c['pre'], c['post']] += c['g_peak_sum']
def score(d):
    sp = {int(k): np.array(v) for k, v in d['spikes'].items()}; pats = d['patterns']; rows = []
    fired = lambda c, a, b: c in sp and np.any((sp[c] >= a) & (sp[c] < b))
    for e in d['events']:
        t = min(tt for tt, c in e['cues']) if e['cues'] else e['t']; cue = set(e['cue']); P = set(pats[e['p']]) if e['p'] >= 0 else set()
        nonc = [c for c in P if c not in cue]; got = [c for c in nonc if fired(c, t - 0.01, t + WIN)]
        spur = [c for c in PYR if c not in P and c not in cue and fired(c, t - 0.01, t + WIN)]
        after = [x for c in PYR if c in sp for x in sp[c] if t - 0.01 <= x < t + 2900 and not (c in cue and x < t + 2.0)]
        rows.append(dict(kind=e['kind'], p=e['p'], complete=len(got) == len(nonc) and len(nonc) > 0, recruit=len(got) > 0, spurious=len(spur),
                         last_ms=(max(after) - t) if after else None, n_after=len(after)))
    return rows
def caps(d):
    W = 0.2 * (G > 0)
    for a, b, w, g, wz in d['learned']: W[a, b] = w
    F = W * G; F0 = 0.2 * G; ip = np.ix_(PYR, PYR); tot = F[ip].sum(0); tot0 = F0[ip].sum(0)
    mem = [PYR.index(c) for P in d['patterns'] for c in P]
    lp = [w * g for a, b, w, g, wz in d['learned'] if b in PYR]
    return dict(n_moved=len(d['learned']), n_decreased=d['n_decreased'], learned_pairs_over_6p86=int(sum(x > CAP + 1e-6 for x in lp)), max_learned_pair_nS=round(max(lp + [0.0]), 2),
                members_over_49p5_before=int(sum(tot0[i] > ICAP for i in mem)), members_over_49p5_after=int(sum(tot[i] > ICAP for i in mem)),
                cells_over_49p5_after=int((tot > ICAP).sum()), max_member_input_after=round(float(max(tot[i] for i in mem)), 1))
res = {}
for raw in sys.argv[3:]:
    d = json.load(open(raw)); rows = score(d); s = {}
    for kind in ('full', 'p75', 'p50', 'p25', 'p1', 'unrel', 'blank', 'lif50'):
        r = [x for x in rows if x['kind'] == kind]
        if not r: continue
        lasts = [x['last_ms'] for x in r if x['complete'] and x['last_ms'] is not None]
        s[kind] = dict(n=len(r), complete=sum(x['complete'] for x in r), recruit=sum(x['recruit'] for x in r), spurious_events=sum(x['spurious'] > 0 for x in r),
                       per_pattern_complete=[sum(x['complete'] for x in r if x['p'] == p) for p in (0, 1)] if kind.startswith('p') or kind in ('full', 'lif50') else None,
                       median_last_ms=float(np.median(lasts)) if lasts else None, any_pyr_spikes=sum(x['n_after'] > 0 for x in r))
    res[d['tag']] = dict(scores=s, caps=caps(d), patterns=d['patterns'], wall_s=round(d['wall_s']))
    print(d['tag'], json.dumps({k: (v['complete'], v['n'], v['per_pattern_complete'], v['median_last_ms'], v['recruit']) for k, v in s.items()}), res[d['tag']]['caps'])
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stdp_results_%s.json' % key), 'w'), indent=1)
