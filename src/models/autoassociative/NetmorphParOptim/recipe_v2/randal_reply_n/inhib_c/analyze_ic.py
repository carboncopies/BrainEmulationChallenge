#!/usr/bin/env python3
"""Score inhib_c NES runs (PREREGISTRATION.md). usage: analyze_ic.py  -> results_ic.json, results_ic.md
Per event (onset = event t): members = memory; cue cells excluded from 'recruit'; window 0-450 ms after onset (spacing 9 s)."""
import sys, json, glob, math, numpy as np
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/inhib_c/'; NP = 96

def score_run(fn):
    d = json.load(open(fn)); mem = set(d['A']); K = len(mem); need = math.ceil(0.75 * K - 1e-9); sp = {int(k): np.array(v) for k, v in d['spikes'].items()}
    rows = []
    for e in d['events']:
        t0 = e['t']; cue = set(e['cue']); inw = lambda a, lo, hi: a[(a >= t0 + lo) & (a < t0 + hi)] - t0
        pyr = {c: inw(sp[c], 0, 450) for c in sp if c < NP}; pyr = {c: v for c, v in pyr.items() if len(v)}
        ints = np.sort(np.concatenate([inw(sp[c], 0, 450) for c in sp if c >= NP] or [np.array([])]))
        fired30 = {c for c in mem if c in pyr and (pyr[c] < 30).any()}
        allp = np.sort(np.concatenate(list(pyr.values()) or [np.array([])]))
        last = float(allp[-1]) if len(allp) else None; first = float(allp[0]) if len(allp) else None
        late = bool(((allp >= 100)).any()) if len(allp) else False
        unc = mem - cue; rec = any(c in pyr for c in unc)
        nonmem = [c for c in pyr if c not in mem and c not in cue]
        r = dict(kind=e['kind'], label=e['label'], n_cue=len(cue), complete75=len(fired30) >= need, complete_all=len(fired30) == K, n_fired30=len(fired30), last_ms=last, first_ms=first,
                 late100=late, end=bool(last is not None and not late and last <= 50.0), recruit_uncued=bool(rec), nonmember_spiking=len(nonmem), int_first=float(ints[0]) if len(ints) else None,
                 n_int_spikes=int(len(ints)), any_pyr_spike=bool(len(allp)), spikes_per_member=float(sum(len(pyr.get(c, [])) for c in mem) / K))
        r['pyr_outside_cue'] = int(len([c for c in pyr if c not in cue]))
        r['chain'] = bool(r['complete75'] and r['int_first'] is not None and first is not None and r['int_first'] >= first and last is not None and last - r['int_first'] <= 30.0
                          and r['int_first'] <= last + 2.0 and r['end'])
        rows.append(r)
    return d, rows

def agg(d, rows, fn):
    f = lambda kind, key: (sum(1 for r in rows if r['kind'] == kind and r[key]), sum(1 for r in rows if r['kind'] == kind))
    ce = lambda kind: (sum(1 for r in rows if r['kind'] == kind and r['complete75'] and r['end']), sum(1 for r in rows if r['kind'] == kind))
    comp = [r for r in rows if r['kind'] in ('full', 'p75', 'p50') and r['complete75']]
    S = dict(file=fn.split('/')[-1], name=d['name'], seed=d['seed'], gaba_on=d['params']['gaba'], n_members=len(d['A']), tag=d['tag'])
    S.update(p75_ce=ce('p75'), p50_ce=ce('p50'), full_ce=ce('full'), p75_comp=f('p75', 'complete75'), p50_comp=f('p50', 'complete75'), p50_comp_all=f('p50', 'complete_all'),
             p25_recruit=f('p25', 'recruit_uncued'), p1_recruit=f('p1', 'recruit_uncued'),
             unrel_recruit=(sum(1 for r in rows if r['kind'] == 'unrel' and r['pyr_outside_cue'] > 0), sum(1 for r in rows if r['kind'] == 'unrel')),
             blank_any=f('blank', 'any_pyr_spike'), n_completing=len(comp),
             comp_still_active_100=(sum(1 for r in comp if r['late100']), len(comp)),
             median_last_completing=float(np.median([r['last_ms'] for r in comp])) if comp else None, max_last_completing=float(max([r['last_ms'] for r in comp] or [0])),
             median_int_first=float(np.median([r['int_first'] for r in comp if r['int_first'] is not None])) if any(r['int_first'] is not None for r in comp) else None,
             chain=(sum(1 for r in comp if r['chain']), len(comp)), events_nonmember=(sum(1 for r in rows if r['nonmember_spiking'] > 0 and r['kind'] in ('full', 'p75', 'p50')), sum(1 for r in rows if r['kind'] in ('full', 'p75', 'p50'))),
             median_spikes_per_member=float(np.median([r['spikes_per_member'] for r in comp])) if comp else None,
             int_spikes_median=float(np.median([r['n_int_spikes'] for r in comp])) if comp else None)
    fl = d.get('flags', {})
    S.update(max_pair_pyr=fl.get('max_pair_pyr'), max_pair_pi=fl.get('max_pair_pi'), max_pair_gaba=fl.get('max_pair_gaba'), max_member_input_pyr=fl.get('max_member_input_pyr'), members_over_cap=fl.get('members_over_cap'),
             gaba_all_max_member_in=fl.get('inh', {}).get('gaba_all_max_member_in_nS'),
             int_input={k: v for k, v in fl.get('inh', {}).items() if k.startswith('int')})
    S['failed_events'] = [dict(kind=r['kind'], label=r['label'], complete75=r['complete75'], n_fired30=r['n_fired30'], last_ms=r['last_ms'], rec=r['recruit_uncued'], nonmem=r['nonmember_spiking']) for r in rows
                          if (r['kind'] in ('p75', 'p50') and not (r['complete75'] and r['end'])) or (r['kind'] in ('p25', 'p1') and r['recruit_uncued']) or (r['kind'] == 'unrel' and r['pyr_outside_cue']) or (r['kind'] == 'blank' and r['any_pyr_spike'])]
    return S

def verdict(on, off):
    f = lambda t: t[0] / max(t[1], 1)
    c = {}
    c['1_p75>=5/6'] = on['p75_ce'][0] >= 5; c['2_p50>=3/6'] = on['p50_ce'][0] >= 3
    c['3_silent'] = on['p25_recruit'][0] == 0 and on['p1_recruit'][0] == 0 and on['unrel_recruit'][0] == 0 and on['blank_any'][0] == 0
    c['4_median_end<=50'] = on['median_last_completing'] is not None and on['median_last_completing'] <= 50
    if off is not None:
        c['5_ablation_fails_to_stop'] = off['n_completing'] > 0 and f(off['comp_still_active_100']) >= 0.8 and abs((off['p75_comp'][0] + off['p50_comp'][0]) - (on['p75_comp'][0] + on['p50_comp'][0])) <= 2
    c['6_caps'] = bool(on['members_over_cap'] == 0 and max(on['max_pair_pyr'], on['max_pair_pi'], on['max_pair_gaba']) <= 6.86 + 1e-6)
    c['7_chain>=80%'] = on['n_completing'] > 0 and f(on['chain']) >= 0.8
    return c, all(c.values())

def main():
    R = {}
    for fn in sorted(glob.glob(HERE + 'runs/*/rawI_*.json')):
        d, rows = score_run(fn); S = agg(d, rows, fn); R[d['tag']] = S
    json.dump(R, open(HERE + 'results_ic.json', 'w'), indent=1, default=str)
    g = lambda t: '%d/%d' % tuple(t)
    L = ['# inhib_c NES results (generated by analyze_ic.py; criteria in PREREGISTRATION.md)\n',
         'ce = complete75 (>= 75 % of members within 30 ms of onset) AND end (last pyramidal spike <= 50 ms, none 100-450 ms). Members: s66666 17, s77777 16. "x" = GABA off (ablation).\n',
         '| run | GABA | 75% ce | 50% ce | 50% comp75 | 50% comp all | 25% recr | 1-cell recr | unrel recr | blank spikes | completing events still active at 100-450 ms | median / max last ms (completing) | median 1st interneuron ms | causal chain | events w/ non-member spikes | spikes / member (median) | interneuron spikes / event |',
         '|' + '---|' * 17]
    for t, s in sorted(R.items()):
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s / %s | %s | %s | %s | %s | %s |' % (t, 'on' if s['gaba_on'] else 'OFF', g(s['p75_ce']), g(s['p50_ce']), g(s['p50_comp']), g(s['p50_comp_all']), g(s['p25_recruit']), g(s['p1_recruit']), g(s['unrel_recruit']),
                 g(s['blank_any']), g(s['comp_still_active_100']), '-' if s['median_last_completing'] is None else '%.1f' % s['median_last_completing'], '%.1f' % s['max_last_completing'],
                 '-' if s['median_int_first'] is None else '%.1f' % s['median_int_first'], g(s['chain']), g(s['events_nonmember']), '-' if s['median_spikes_per_member'] is None else '%.1f' % s['median_spikes_per_member'],
                 '-' if s['int_spikes_median'] is None else '%.0f' % s['int_spikes_median']))
    L += ['', '## Pass criteria (design = GABA-on run + its GABA-off ablation)', '', '| design | seed | verdict | criteria |', '|---|---|---|---|']
    names = sorted({(s['name'].rstrip('x'), s['seed']) for s in R.values()})
    V = {}
    for base, seed in names:
        ABL = {'I77k': 'I77cx', 'I66k': 'I66dx', 'I77c': 'I77cx', 'I66d': 'I66dx'}   # replicate runs use the ablation of the same design (run on cue set j / i)
        on = next((s for s in R.values() if s['name'] == base and s['seed'] == seed), None); off = next((s for s in R.values() if s['name'] == ABL.get(base, base + 'x') and s['seed'] == seed), None)
        if on is None: continue
        c, ok = verdict(on, off); V[base + '_s%d' % seed] = dict(PASS=ok, criteria=c, ablation_present=off is not None)
        L.append('| %s | %d | %s | %s |' % (base, seed, 'PASS' if ok else 'fail', ', '.join('%s=%s' % (k, v) for k, v in c.items())))
    L += ['', '## Failed / notable events', '']
    for t, s in sorted(R.items()):
        if s['gaba_on']: L.append('- **%s**: %s' % (t, json.dumps(s['failed_events'])[:1500]))
    L += ['', '## Caps (programmed values; as built background counted)', '', '| run | max pair Pyr->Pyr | max pair Pyr->Int | max pair Int->Pyr | max member Pyr input | members over 49.5 | max pyramid GABA input | interneuron input |', '|---|---|---|---|---|---|---|---|']
    for t, s in sorted(R.items()): L.append('| %s | %.2f | %.2f | %.2f | %.2f | %s | %s | %s |' % (t, s['max_pair_pyr'], s['max_pair_pi'], s['max_pair_gaba'], s['max_member_input_pyr'], s['members_over_cap'], s['gaba_all_max_member_in'], json.dumps(s['int_input'])[:300]))
    json.dump(V, open(HERE + 'verdicts_ic.json', 'w'), indent=1)
    open(HERE + 'results_ic.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__': main()
