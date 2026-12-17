"""R2 analysis (PREREG_R2 sections 2-6): G90 per target (calib_g definitions), blanks, H′2/H′3 3-level check, part B stop test, DYN-04 fatigue replay,
prediction scoring. Usage: r2_analyze.py -> R2/results_r2.json and a printed summary."""
import os, json, bisect, glob, numpy as np
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # python -I drops the script dir
from r2lib import H, merge_forced, fatigue_replay
SP = os.path.join(H, 'specs'); RU = os.path.join(H, 'runs'); PL = os.path.join(H, 'plan'); GMAX = 40.0

def logit(G, y, ridge=1e-6):
    x = np.asarray(G, float); y = np.asarray(y, float); mu, sd = x.mean(), x.std() or 1.0; z = (x - mu) / sd; X = np.c_[np.ones_like(z), z]; b = np.zeros(2)
    for _ in range(100):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); Wt = p * (1 - p) + 1e-9
        Hh = X.T @ (X * Wt[:, None]) + ridge * np.eye(2); st = np.linalg.solve(Hh, X.T @ (y - p) - ridge * b); b = b + st
        if np.abs(st).max() < 1e-9: break
    return b[0] - b[1] * mu / sd, b[1] / sd
def gp(G, y, q):   # calib_g analyze_cg.gp: complete separation -> step midpoint; else logistic
    G = np.asarray(G, float); y = np.asarray(y, bool)
    if not y.any(): return None, 'not reached'
    if y.all(): return float(G.min()), 'all fire'
    lo, hi = G[y].min(), G[~y].max()
    if lo > hi: return float((lo + hi) / 2), 'step'
    a, b = logit(G, y); return float((np.log(q / (1 - q)) - a) / b), 'fit'

def load_runs(prefix):
    """chunks of one protocol, in chunk order; returns trial rows with spikes and per-sim fatigue, plus protocol-wide fatigue."""
    specs = sorted(glob.glob(os.path.join(SP, 'main_%s_c*.json' % prefix))); out = []; prot = {}; off = 0.0; persim = []; missing = []
    for sp in specs:
        S = json.load(open(sp)); rp = S['out']
        if not os.path.exists(rp): missing.append(S['name']); off += S['run_ms']; continue
        R = json.load(open(rp)); spk = merge_forced(R['spikes'], S['ap']); fm, fc = fatigue_replay(spk); persim.append(dict(sim=S['name'], fatigue_max=fm, cell=fc, run_s=R.get('run_s'), load_s=R.get('load_s'), audit=R['audit']))
        for c, v in spk.items(): prot.setdefault(c, []).extend(t + off for t in v)
        allsp = sorted((t, int(c)) for c, v in R['spikes'].items() for t in v); ts = [t for t, c in allsp]
        for idx, t0 in zip(S['trials'], S['onsets']):
            pre = [c for t, c in allsp[bisect.bisect_left(ts, t0 - 50): bisect.bisect_left(ts, t0 - 1e-9)]]
            out.append(dict(idx=idx, t0=t0, sim=S['name'], pre_spikes=len(pre), spikes={int(c): [t for t in v if t0 <= t < t0 + S['spacing_ms']] for c, v in R['spikes'].items()}))
        off += S['run_ms']
    pf, pc = fatigue_replay(prot) if prot else (None, None)
    return out, persim, dict(fatigue_max=pf, cell=pc), missing

def part_A(net, gaba):
    P = json.load(open(os.path.join(PL, 'plan_A_%s.json' % net))); T = {e['idx']: e for e in P['trials']}
    rows_raw, persim, prot, missing = load_runs('A_%s_%s' % (net, gaba)); rows = []
    for r in rows_raw:
        e = T[r['idx']]; tg = e['target']; tsp = np.array(r['spikes'].get(tg, [])) if tg >= 0 else np.array([])
        cue = set(e['cue']); w30 = tsp[(tsp >= r['t0']) & (tsp < r['t0'] + 30)]
        rows.append(dict(kind=e['kind'], target=tg, G=e['sumG'], level=e['level'], valid=r['pre_spikes'] == 0, f30=len(w30) > 0, lat=float(w30[0] - r['t0']) if len(w30) else None,
                         any_noncue_30=any(c not in cue and any(r['t0'] <= t < r['t0'] + 30 for t in v) for c, v in r['spikes'].items()),
                         n_spk_trial=sum(len(v) for v in r['spikes'].values())))
    cue = [r for r in rows if r['kind'] == 'cue']; bl = [r for r in rows if r['kind'] == 'blank']; per = {}
    for t in P['targets']:
        rr = [r for r in cue if r['target'] == t and r['valid']]; G = [r['G'] for r in rr]; y = [r['f30'] for r in rr]; o = dict(n=len(rr), fire_frac=float(np.mean(y)) if y else None)
        for q in (0.5, 0.9, 0.95):
            v, how = gp(G, y, q) if rr else (None, 'no trials')
            if v is not None and v > GMAX: v, how = None, 'not reached'
            o['G%d' % round(q * 100)] = None if v is None else round(v, 2); o['how%d' % round(q * 100)] = how
        lv = {}
        for r in rr: lv.setdefault(r['level'], []).append(r['f30'])
        o['p_by_level'] = {str(L): float(np.mean(v)) for L, v in sorted(lv.items())}; o['reach_0p9_by_40'] = any(L <= 40 and np.mean(v) >= 0.9 for L, v in lv.items())
        per[str(t)] = o
    def st(k):
        v = [GMAX + 2.5 if o[k] is None else o[k] for o in per.values()]
        return dict(median=float(np.median(v)), p90=float(np.percentile(v, 90)), p10=float(np.percentile(v, 10)), n_reached=sum(o[k] is not None for o in per.values()), n=len(v))
    lev = {}
    for r in cue:
        if r['valid']: lev.setdefault(r['level'], []).append(r['f30'])
    lats = [r['lat'] for r in cue if r['valid'] and r['lat'] is not None]
    return dict(net=net, gaba=gaba, plan_hash=P['hash'], targets=P['targets'], n_trials=len(rows), n_expected=len(P['trials']), missing_sims=missing, n_valid=sum(r['valid'] for r in rows),
                per_target=per, stats={k: st(k) for k in ('G50', 'G90', 'G95')}, curve={str(L): [int(sum(v)), len(v)] for L, v in sorted(lev.items())},
                blank_fire=sum(r['f30'] for r in bl), blank_any_noncue=sum(r['any_noncue_30'] for r in bl), blank_n=len(bl), lat_median=float(np.median(lats)) if lats else None,
                fatigue_per_sim=persim, fatigue_protocol=prot)

def part_B(gaba):
    P = json.load(open(os.path.join(PL, 'plan_B_Hp1.json'))); S = json.load(open(os.path.join(SP, 'main_B_Hp1_%s.json' % gaba)))
    if not os.path.exists(S['out']): return dict(gaba=gaba, missing=True)
    R = json.load(open(S['out'])); spk = merge_forced(R['spikes'], S['ap']); fm, fc = fatigue_replay(spk); M = set(P['members']); pyr = set(P['pyr']); ints = set(P['ints'])
    allsp = sorted((t, int(c)) for c, v in R['spikes'].items() for t in v); ts = [t for t, c in allsp]; tr = []   # JSON keys are strings: cast to int (R2-1b)
    for cue, t0 in zip(P['cues'], S['onsets']):
        w = [(t, c) for t, c in allsp[bisect.bisect_left(ts, t0): bisect.bisect_left(ts, t0 + S['spacing_ms'])]]; cs = set(cue); unc = M - cs
        pyr_t = [t for t, c in w if c in pyr]; end = (max(pyr_t) - t0) if pyr_t else 0.0
        tr.append(dict(t0=t0, event_end_ms=end, valid=not any(t0 - 50 <= t < t0 for t, c in allsp[bisect.bisect_left(ts, t0 - 50): bisect.bisect_left(ts, t0)]),
                       spikes_per_uncued=sum(1 for t, c in w if c in unc) / len(unc), frac_uncued_firing=len({c for t, c in w if c in unc}) / len(unc),
                       int_spikes=sum(1 for t, c in w if c in ints), pyr_spikes=len(pyr_t), nonmember_pyr_spikes=sum(1 for t, c in w if c in pyr and c not in M),
                       window_full=end >= S['spacing_ms'] - 50))
    v = [x for x in tr if x['valid']] or tr; med = lambda k: float(np.median([x[k] for x in v]))
    return dict(gaba=gaba, spacing_ms=S['spacing_ms'], n=len(tr), n_valid=sum(x['valid'] for x in tr), event_end_median_ms=med('event_end_ms'), event_end_max_ms=float(max(x['event_end_ms'] for x in v)),
                spikes_per_uncued_median=med('spikes_per_uncued'), frac_uncued_firing_median=med('frac_uncued_firing'), int_spikes_median=med('int_spikes'),
                nonmember_pyr_spikes_median=med('nonmember_pyr_spikes'), n_window_full=sum(x['window_full'] for x in tr), fatigue_max=fm, fatigue_cell=fc, run_s=R.get('run_s'), audit=R['audit'], trials=tr)

O = dict(spacing=json.load(open(os.path.join(PL, 'spacing.json'))))
O['A'] = {'Hp1_on': part_A('Hp1', 'on'), 'Hp1_off': part_A('Hp1', 'off'), 'Hp2_on': part_A('Hp2', 'on'), 'Hp3_on': part_A('Hp3', 'on')}
O['B'] = {g: part_B(g) for g in ('on', 'off')}
on, off = O['A']['Hp1_on'], O['A']['Hp1_off']; g_on, g_off = on['stats']['G90']['median'], off['stats']['G90']['median']
fats = [s['fatigue_max'] for a in O['A'].values() for s in a['fatigue_per_sim']] + [O['B'][g].get('fatigue_max') or 0 for g in ('on', 'off')]
fprot = [a['fatigue_protocol']['fatigue_max'] or 0 for a in O['A'].values()]
p25 = {n: (O['A'][n + '_on']['curve'].get('25.0', [0, 0])) for n in ('Hp2', 'Hp3')}
bon, boff = O['B']['on'], O['B']['off']
O['G_needed'] = dict(Hp1=dict(median_G90_on=g_on, all_members_p90_on=on['stats']['G90']['p90'], G50_on=on['stats']['G50']['median'], G95_on=on['stats']['G95']['median'], median_G90_off=g_off, all_members_p90_off=off['stats']['G90']['p90']),
                     Hp2=dict(median_G90_on=O['A']['Hp2_on']['stats']['G90']['median'], curve=O['A']['Hp2_on']['curve']), Hp3=dict(median_G90_on=O['A']['Hp3_on']['stats']['G90']['median'], curve=O['A']['Hp3_on']['curve']))
O['predictions'] = {
 '1 G_needed on in 16-25 (and > 19)': [16 <= g_on <= 25, g_on > 19, g_on],
 '2 GABA-off median G90 in 14-18, within 1.5 of 16.3': [14 <= g_off <= 18 and abs(g_off - 16.3) <= 1.5, g_off],
 '3 on minus off >= 2 nS': [g_on - g_off >= 2, round(g_on - g_off, 2)],
 '4 8/8 targets P>=0.9 by 40 nS, GABA on': [sum(o['reach_0p9_by_40'] for o in on['per_target'].values()) == 8, sum(o['reach_0p9_by_40'] for o in on['per_target'].values())],
 '5 H′2 and H′3 >= 90 % fire at 25 nS': [all(n and k / n >= 0.9 for k, n in p25.values()), p25],
 '6 blanks: no target fires': [on['blank_fire'] == 0 and off['blank_fire'] == 0, [on['blank_fire'], off['blank_fire'], on['blank_n']]],
 '7 replayed fatigue max <= 150 every sim; never >= 300': [max(fats) <= 150, max(fats + fprot) < 300, dict(per_sim_max=max(fats), protocol_max=max(fprot))],
 '8 B: on median end <= 30 ms; off median end >= 100 ms': [bon.get('event_end_median_ms', 1e9) <= 30, boff.get('event_end_median_ms', 0) >= 100, [bon.get('event_end_median_ms'), boff.get('event_end_median_ms')]],
 '9 B: on >= 50 % of uncued members fire': [bon.get('frac_uncued_firing_median', 0) >= 0.5, bon.get('frac_uncued_firing_median')]}
O['rules'] = dict(G_needed_above_25=g_on > 25, stop_fails=bon.get('event_end_median_ms', 0) > 100, any_invalid_fatigue=max(fats + fprot) >= 300)
json.dump(O, open(os.path.join(H, 'results_r2.json'), 'w'), indent=1, default=float)
print('G_needed', json.dumps(O['G_needed'])); print('B on', {k: v for k, v in bon.items() if k not in ('trials', 'audit')}); print('B off', {k: v for k, v in boff.items() if k not in ('trials', 'audit')})
for k, v in O['predictions'].items(): print('P' + k, v)
print('rules', O['rules']); print('missing', {k: a['missing_sims'] for k, a in O['A'].items()})
