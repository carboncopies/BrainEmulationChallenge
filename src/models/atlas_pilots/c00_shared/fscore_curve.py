#!/usr/bin/env python3
"""fscore_curve.py: extension of fscore.py for response-curve criteria (first used by c02 Reichardt).
fscore.py is imported unchanged (c01 pins its hash); this file only ADDS criterion stats. Any stat fscore.py knows
is passed through to fscore.judge. Same CLI and file formats as fscore.py:
  fscore_curve.py trials.json spikes.json criteria.json OUTDIR      (or pairs.json - criteria.json OUTDIR)

Added stats (all on the mean spike count per trial in the window, per arm and condition; "base" = an optional
baseline condition whose mean count is subtracted, e.g. "blank"):
  count_min          pooled mean count over `conditions` (minus base) >= min; agg "max": the largest condition instead
  argmax_in          the condition with the largest (count - base) among `conditions` is one of `targets`
  rel_to_peak        for each condition in `a`: (count - base) / peak, peak = max over `conditions` (minus base).
                     mode "all_le": every value <= max;  mode "all_ge": every value >= min
  le_ref             for each condition in `a`: count <= max(count over `ref`) + k * SE, SE = trial SE of that condition
  linear_excess      X(c) = count(c) - [count(armA) + count(armB) - count(base)] for c in `a` (single-arm conditions named
                     by `single` = [condA, condB]). mode "all_le": every X <= max; "all_abs_le": every |X| <= max;
                     "peak_ge": X at the argmax-count condition of `a` >= min and count/prediction >= min_ratio
  dsi                DSI = (c_arm - c_arm_b)/(c_arm + c_arm_b), counts minus base, at condition `at`; sign "pos": >= min, "neg": <= -min
Added for c03 (2026-12-12; no earlier stat changed):
  rate_each_le       every condition in `a`: fraction of trials with >= 1 spike <= max   (veto, not modulate)
  count_each_le      every condition in `a`: mean count <= max
  ratio_le           pooled mean count over `a` / pooled over `b` <= max  (fscore's count_ratio is the >= form)
  dsi_cond           (count(a) - count(b)) / (count(a) + count(b)) >= min, one arm, conditions a and b
Output: score.json and score.md like fscore.py, plus a per-arm curve table. Exit code 0 always.
"""
import sys, os, json, math, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fscore as F


def mc(tab, arm, cond):
    d = tab.get(arm, {}).get(str(cond))
    return None if d is None else d['mean_count']


def trial_se(rows, arm, cond):
    x = [r['n_spikes'] for r in rows if r['arm'] == arm and r['condition'] == str(cond)]
    if len(x) < 2: return 0.0
    m = sum(x) / len(x); return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def judge(tab, rows, c):
    s = c['stat']; arm = c['arm']; base = c.get('base'); b0 = mc(tab, arm, base) if base else 0.0
    conds = [str(x) for x in c.get('conditions', [])]
    if s == 'count_min':
        if c.get('agg') == 'max': v = max(mc(tab, arm, k) for k in conds) - b0
        else: v = F.pooled(tab, arm, conds, 'mean_count'); v = None if v is None else v - b0
        return (v is not None and v >= c['min']), v
    if s == 'argmax_in':
        vals = {k: mc(tab, arm, k) for k in conds}; k = max(vals, key=lambda q: vals[q] if vals[q] is not None else -1e9)
        return k in [str(t) for t in c['targets']], dict(argmax=k, peak=vals[k] - b0)
    if s == 'rel_to_peak':
        pk = max(mc(tab, arm, k) for k in conds) - b0
        rel = {str(k): (mc(tab, arm, k) - b0) / pk if pk > 0 else None for k in c['a']}
        if c['mode'] == 'all_le': ok = all(v is not None and v <= c['max'] for v in rel.values())
        else: ok = all(v is not None and v >= c['min'] for v in rel.values())
        return ok, dict(peak=pk, rel={k: round(v, 4) if v is not None else None for k, v in rel.items()})
    if s == 'le_ref':
        ref = max(mc(tab, arm, k) for k in c['ref']); k_se = c.get('k', 2.0)
        bad = {str(k): round(mc(tab, arm, k), 4) for k in c['a'] if mc(tab, arm, k) > ref + k_se * trial_se(rows, arm, k)}
        return not bad, dict(ref=ref, violations=bad)
    if s == 'linear_excess':
        pa, pb = mc(tab, arm, c['single'][0]), mc(tab, arm, c['single'][1]); pred = pa + pb - b0
        X = {str(k): mc(tab, arm, k) - pred for k in c['a']}
        if c['mode'] == 'all_le': ok = all(v <= c['max'] for v in X.values())
        elif c['mode'] == 'all_abs_le': ok = all(abs(v) <= c['max'] for v in X.values())
        else:
            kp = max(c['a'], key=lambda q: mc(tab, arm, q)); obs = mc(tab, arm, kp)
            ok = X[str(kp)] >= c['min'] and (obs >= c['min_ratio'] * pred if pred > 0 else obs > 0)
            return ok, dict(at=str(kp), observed=obs, prediction=pred, excess=X[str(kp)])
        return ok, dict(prediction=pred, max_X=round(max(X.values()), 4), min_X=round(min(X.values()), 4),
                        worst={k: round(v, 4) for k, v in sorted(X.items(), key=lambda kv: -abs(kv[1]))[:3]})
    if s == 'dsi':
        bb = mc(tab, c['arm_b'], base) if base else 0.0
        a, b = mc(tab, arm, c['at']) - b0, mc(tab, c['arm_b'], c['at']) - bb
        v = (a - b) / (a + b) if (a + b) > 0 else 0.0
        return (v >= c['min'] if c['sign'] == 'pos' else v <= -c['min']), round(v, 4)
    # ---- added 2026-12-12 for c03 (Barlow-Levick veto); earlier stats unchanged
    if s == 'rate_each_le':      # every condition in `a`: fraction of trials with >= 1 spike <= max
        vals = {str(k): (tab.get(arm, {}).get(str(k)) or {}).get('rate') for k in c['a']}
        return all(v is not None and v <= c['max'] for v in vals.values()), dict(max_rate=max(vals.values()), rates=vals)
    if s == 'count_each_le':     # every condition in `a`: mean count <= max
        vals = {str(k): mc(tab, arm, k) for k in c['a']}
        return all(v is not None and v <= c['max'] for v in vals.values()), vals
    if s == 'ratio_le':          # pooled mean count over `a` / pooled over `b` <= max
        a, b = F.pooled(tab, arm, [str(x) for x in c['a']], 'mean_count'), F.pooled(tab, arm, [str(x) for x in c['b']], 'mean_count')
        v = a / b if b else None
        return (v is not None and v <= c['max']), dict(a=a, b=b, ratio=None if v is None else round(v, 4))
    if s == 'dsi_cond':          # (count(a) - count(b)) / (count(a) + count(b)) >= min, same arm, two conditions
        a, b = mc(tab, arm, c['a']), mc(tab, arm, c['b'])
        v = (a - b) / (a + b) if (a + b) > 0 else 0.0
        return v >= c['min'], round(v, 4)
    return F.judge(tab, c)


def curve_md(tab):
    L = ['', '## Mean spikes per trial by condition', '']
    arms = list(tab.keys()); conds = []
    for a in arms:
        for k in tab[a]:
            if k not in conds: conds.append(k)
    def key(k):
        try: return (0, float(k.split('=')[1]))
        except Exception: return (1, k)
    conds.sort(key=key)
    L.append('| condition | ' + ' | '.join(arms) + ' |'); L.append('|---|' + '---|' * len(arms))
    for k in conds: L.append('| %s | %s |' % (k, ' | '.join('%.3f' % tab[a][k]['mean_count'] if k in tab[a] else '' for a in arms)))
    return L


def main():
    a1, a2, a3, outdir = sys.argv[1:5]
    crit = json.load(open(a3)); os.makedirs(outdir, exist_ok=True)
    if a2 == '-': pairs = [(json.load(open(p['trials']))['trials'], json.load(open(p['spikes']))) for p in json.load(open(a1))]
    else: pairs = [(json.load(open(a1))['trials'], json.load(open(a2)))]
    rows = F.score_trials(pairs, crit); tab = F.table(rows); res = []
    for c in crit['criteria']:
        ok, val = judge(tab, rows, c)
        res.append(dict(id=c['id'], role=c.get('role', 'gate'), stat=c['stat'], arm=c['arm'], value=val, verdict='PASS' if ok else 'FAIL', spec=c))
    h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12]
    json.dump(dict(scorer='fscore_curve.py', scorer_sha256_12=h(__file__), fscore_sha256_12=h(F.__file__), criteria_file=a3,
                   window_ms=crit['window_ms'], table=tab, criteria=res), open(os.path.join(outdir, 'score.json'), 'w'), indent=1, default=str)
    L = ['# Functional score (fscore_curve.py %s on fscore.py %s)' % (h(__file__), h(F.__file__)), '',
         'Window %s ms after trial onset; counts are spikes of the arm\'s readout cell.' % crit['window_ms'], '',
         '| criterion | role | arm | stat | value | verdict |', '|---|---|---|---|---|---|']
    for r in res: L.append('| %s | %s | %s | %s | %s | **%s** |' % (r['id'], r['role'], r['arm'], r['stat'], json.dumps(r['value'], default=str), r['verdict']))
    L += curve_md(tab)
    open(os.path.join(outdir, 'score.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:len(res) + 6]))


if __name__ == '__main__':
    main()
