#!/usr/bin/env python3
"""W2 cross-check scorer (W3's scorer is the record). usage: rc_score.py raw1.json [raw2.json ...]  (pair GABA-on with its GABA-off ablation by 'name'+'x' convention: pass both)
Per event (onset t): members; complete = >= 75 % of members spike within 30 ms; end = last pyramidal spike <= 50 ms and none 100-2500 ms (window up to the next onset - 0.5 s);
recruit = any uncued member spike, or >= 3 non-cue pyramidal spikes (strict: any); blank: any pyramidal spike. Also: pre-onset silence (0 pyramidal spikes in the 1 s before onset),
causal chain (first interneuron spike after the first pyramidal spike and before the last, last-first interneuron <= 30 ms)."""
import sys, json, math, numpy as np

def score(fn):
    d = json.load(open(fn)); mem = set(d['members']); K = len(mem); need = math.ceil(0.75 * K - 1e-9); P = set(d['pyr']); sp = {int(k): np.array(v) for k, v in d['spikes'].items()}
    rows = []
    for e in d['events']:
        t0 = e['t']; cue = set(e['cue']); inw = lambda a, lo, hi: a[(a >= t0 + lo) & (a < t0 + hi)] - t0
        pyr = {c: inw(sp[c], 0, 2500) for c in sp if c in P}; pyr = {c: v for c, v in pyr.items() if len(v)}
        pre = sum(len(inw(sp[c], -1000, 0)) for c in sp if c in P)
        ints = np.sort(np.concatenate([inw(sp[c], 0, 2500) for c in sp if c not in P] or [np.array([])]))
        allp = np.sort(np.concatenate(list(pyr.values()) or [np.array([])])); last = float(allp[-1]) if len(allp) else None; first = float(allp[0]) if len(allp) else None
        fired30 = {c for c in mem if c in pyr and (pyr[c] < 30).any()}; late = bool((allp >= 100).any()) if len(allp) else False
        nonc = [c for c in pyr if c not in cue]; unc = [c for c in pyr if c in mem and c not in cue]
        r = dict(kind=e['kind'], label=e['label'], n_cue=len(cue), complete=len(fired30) >= need, n_fired30=len(fired30), all_members=len(fired30) == K, last_ms=last, first_ms=first, late100=late,
                 end=bool(last is not None and not late and last <= 50.0), recruit=bool(len(unc) > 0 or sum(len(pyr[c]) for c in nonc) >= 3), strict_any=bool(len(nonc) > 0), any_spike=bool(len(allp)), pre_spikes=int(pre),
                 int_first=float(ints[0]) if len(ints) else None, int_last=float(ints[-1]) if len(ints) else None)
        r['chain'] = bool(r['complete'] and r['int_first'] is not None and first is not None and r['int_first'] >= first and last is not None and r['int_first'] <= last + 2.0 and (r['int_last'] - r['int_first']) <= 30.0 and r['end'])
        rows.append(r)
    return d, rows

def summarize(d, rows):
    f = lambda k, key: '%d/%d' % (sum(1 for r in rows if r['kind'] == k and r[key]), sum(1 for r in rows if r['kind'] == k))
    ce = lambda k: '%d/%d' % (sum(1 for r in rows if r['kind'] == k and r['complete'] and r['end']), sum(1 for r in rows if r['kind'] == k))
    comp = [r for r in rows if r['kind'] in ('full', 'p75', 'p50') and r['complete']]
    S = dict(tag=d['tag'], gaba=d['design']['gaba'], K=len(d['members']), full_ce=ce('full'), p75_ce=ce('p75'), p50_ce=ce('p50'), p50_complete=f('p50', 'complete'), p25_recruit=f('p25', 'recruit'),
             p1_recruit=f('p1', 'recruit'), unrel_recruit=f('unrel', 'recruit'), blank_spike=f('blank', 'any_spike'), n_completing=len(comp), completing_still_active=sum(1 for r in comp if r['late100']),
             median_last=float(np.median([r['last_ms'] for r in comp])) if comp else None, chain='%d/%d' % (sum(1 for r in comp if r['chain']), len(comp)),
             int_first_median_p50=float(np.median([r['int_first'] for r in rows if r['kind'] == 'p50' and r['int_first'] is not None] or [np.nan])), int_first_min=float(min([r['int_first'] for r in rows if r['int_first'] is not None] or [np.nan])),
             pre_onset_spikes_total=sum(r['pre_spikes'] for r in rows), wall_per_sim_s=d.get('wall_per_sim_s'), audit=d.get('audit'))
    mb = d.get('flags', {}).get('member_block', {}); dm = {int(k): v['d'] for k, v in mb.items()}
    S['d_min'] = min(dm.values()) if dm else None; S['n_members_d_below_6'] = sum(1 for v in dm.values() if v < 6) if dm else None
    S['strict_all_member_complete'] = '%d/%d' % (sum(1 for r in rows if r['kind'] in ('p75', 'p50', 'full') and r['all_members']), sum(1 for r in rows if r['kind'] in ('p75', 'p50', 'full')))
    S['per_member_pfire'] = per_member_pfire(d); w = [m for m, v in S['per_member_pfire'].items() if v['p_uncued'] is not None and v['p_uncued'] < 0.25]
    S['weak_members_rarely_fire'] = '%d of %d members fire in < 25 %% of events where they are not cued' % (len(w), len(S['per_member_pfire']))
    return S

def per_member_pfire(d):
    """P(fire within 30 ms of onset) per member over full/75/50 % events: all events, and events where the member is NOT in the cue; plus its in-degree d."""
    sp = {int(k): np.array(v) for k, v in d['spikes'].items()}; dm = {int(k): v['d'] for k, v in d.get('flags', {}).get('member_block', {}).items()}; out = {}
    evs = [e for e in d['events'] if e['kind'] in ('full', 'p75', 'p50')]
    for m in d['members']:
        f = lambda e: bool(m in sp and ((sp[m] >= e['t']) & (sp[m] < e['t'] + 30)).any()); unc = [e for e in evs if m not in e['cue']]
        out[str(m)] = dict(d=dm.get(m), p_all=round(sum(f(e) for e in evs) / max(len(evs), 1), 3), p_uncued=round(sum(f(e) for e in unc) / len(unc), 3) if unc else None, n_uncued=len(unc))
    return out

if __name__ == '__main__':
    for fn in sys.argv[1:]:
        d, rows = score(fn); print(json.dumps(summarize(d, rows)))
        for r in rows: print('  ', r['label'], 'cue', r['n_cue'], 'fired30', r['n_fired30'], 'last', None if r['last_ms'] is None else round(r['last_ms'], 1), 'int1', None if r['int_first'] is None else round(r['int_first'], 1), 'complete', r['complete'], 'end', r['end'], 'recruit', r['recruit'])
