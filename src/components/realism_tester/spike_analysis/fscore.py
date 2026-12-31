#!/usr/bin/env python3
"""fscore.py: generic functional scorer for Atlas circuits (the realism tester has no functional metrics yet).
Written for c01 XOR; meant to be reused unchanged by c02 Reichardt and later stamp/hybrid circuits.
It knows nothing about any circuit. Everything circuit-specific comes from three JSON files:

  trials.json   {"trials": [{"id": 0, "t_on_ms": 20.0, "arm": "design", "condition": "01",
                             "expected": 1, "readout": [37], "meta": {...}}, ...]}
                expected: 1 = response wanted, 0 = silence wanted, null = report only.
                readout: cell ids whose spikes are counted for this trial (any id type; compared as str).
  spikes.json   {"<cell id>": [t_ms, ...], ...}   (NES GetSpikeTimes flattened; one file per simulation)
  criteria.json {"window_ms": [5, 40], "respond_min_spikes": 1,
                 "criteria": [
                   {"id": "TT-1", "arm": "design", "conditions": ["01","10","00","11"], "stat": "frac_correct",
                    "min": 0.95, "each": true, "role": "gate"},
                   {"id": "NULL", "arm": "null", "conditions": [...], "stat": "any_condition_below",
                    "max": 0.95, "role": "gate"},
                   {"id": "SEL", "arm": "design", "stat": "rate_diff", "a": ["01"], "b": ["00"], "min": 0.5, "role": "report"}]}

Stats (per arm, per condition): n, n_respond (>= respond_min_spikes in the window), rate, Wilson 95 % CI,
n_correct (vs expected), frac_correct, mean spike count, median first-spike latency, false positives
(expected 0 and responded) and false negatives (expected 1 and silent).
Criterion stats:
  frac_correct          each=true: every listed condition >= min; each=false: pooled >= min
  rate_min / rate_max   rate of the pooled conditions >= min / <= max
  any_condition_below   PASS if at least one listed condition has frac_correct < max (falsifier "must fail")
  rate_diff             rate(a) - rate(b) >= min
  count_ratio           mean count(a) / mean count(b) >= min  (e.g. non-linear summation in c02)
Output: score.json and a markdown table (score.md). Exit code 0 always; PASS/FAIL is in the files.
usage: fscore.py trials.json spikes.json criteria.json OUTDIR   (several spikes files: give a JSON list of
       {"spikes": path, "trials": path} pairs as the first argument and '-' as the second)
"""
import sys, os, json, math, hashlib

def wilson(k, n, z=1.96):
    if n == 0: return [None, None]
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 4), round((c + h) / d, 4)]

def count(spk, cells, t0, w):
    ts = sorted(t for c in cells for t in spk.get(str(c), []) if t0 + w[0] <= t < t0 + w[1])
    return len(ts), (ts[0] - t0 if ts else None)

def score_trials(pairs, crit):
    w = crit['window_ms']; kmin = crit.get('respond_min_spikes', 1); rows = []
    for trials, spk in pairs:
        spk = {str(k): v for k, v in spk.items()}
        for tr in trials:
            n, lat = count(spk, tr.get('readout', []), tr['t_on_ms'], w)
            resp = int(n >= kmin); exp = tr.get('expected')
            rows.append(dict(id=tr['id'], arm=tr['arm'], condition=str(tr['condition']), expected=exp, n_spikes=n,
                             respond=resp, correct=(None if exp is None else int(resp == exp)), latency_ms=lat, meta=tr.get('meta', {})))
    return rows

def table(rows):
    out = {}
    for r in rows:
        d = out.setdefault(r['arm'], {}).setdefault(r['condition'], dict(n=0, n_respond=0, n_correct=0, n_scored=0, counts=[], lats=[], fp=0, fn=0))
        d['n'] += 1; d['n_respond'] += r['respond']; d['counts'].append(r['n_spikes'])
        if r['latency_ms'] is not None: d['lats'].append(r['latency_ms'])
        if r['correct'] is not None:
            d['n_scored'] += 1; d['n_correct'] += r['correct']
            d['fp'] += int(r['expected'] == 0 and r['respond'] == 1); d['fn'] += int(r['expected'] == 1 and r['respond'] == 0)
    for arm in out.values():
        for d in arm.values():
            c = d.pop('counts'); l = sorted(d.pop('lats'))
            d['rate'] = round(d['n_respond'] / d['n'], 4) if d['n'] else None; d['rate_ci95'] = wilson(d['n_respond'], d['n'])
            d['frac_correct'] = round(d['n_correct'] / d['n_scored'], 4) if d['n_scored'] else None
            d['frac_correct_ci95'] = wilson(d['n_correct'], d['n_scored']) if d['n_scored'] else [None, None]
            d['mean_count'] = round(sum(c) / len(c), 4) if c else None
            d['median_latency_ms'] = round(l[len(l) // 2], 3) if l else None
    return out

def pooled(tab, arm, conds, key):
    ds = [tab.get(arm, {}).get(str(c)) for c in conds]; ds = [d for d in ds if d]
    if not ds: return None
    if key == 'rate': n = sum(d['n'] for d in ds); return sum(d['n_respond'] for d in ds) / n if n else None
    if key == 'frac_correct': n = sum(d['n_scored'] for d in ds); return sum(d['n_correct'] for d in ds) / n if n else None
    if key == 'mean_count': n = sum(d['n'] for d in ds); return sum(d['mean_count'] * d['n'] for d in ds) / n if n else None

def judge(tab, c):
    arm = c['arm']; s = c['stat']; conds = c.get('conditions', list(tab.get(arm, {}).keys()))
    if s == 'frac_correct':
        if c.get('each', True):
            vals = {k: (tab.get(arm, {}).get(str(k)) or {}).get('frac_correct') for k in conds}
            ok = all(v is not None and v >= c['min'] for v in vals.values()); return ok, vals
        v = pooled(tab, arm, conds, 'frac_correct'); return (v is not None and v >= c['min']), v
    if s in ('rate_min', 'rate_max'):
        v = pooled(tab, arm, conds, 'rate'); return (v is not None and (v >= c['min'] if s == 'rate_min' else v <= c['max'])), v
    if s == 'any_condition_below':
        vals = {k: (tab.get(arm, {}).get(str(k)) or {}).get('frac_correct') for k in conds}
        return any(v is not None and v < c['max'] for v in vals.values()), vals
    if s == 'rate_diff':
        a, b = pooled(tab, arm, c['a'], 'rate'), pooled(tab, arm, c['b'], 'rate')
        return (a is not None and b is not None and a - b >= c['min']), dict(a=a, b=b)
    if s == 'count_ratio':
        a, b = pooled(tab, arm, c['a'], 'mean_count'), pooled(tab, arm, c['b'], 'mean_count')
        return (a is not None and b and a / b >= c['min']), dict(a=a, b=b)
    raise ValueError('unknown stat ' + s)

def main():
    a1, a2, a3, outdir = sys.argv[1:5]
    crit = json.load(open(a3)); os.makedirs(outdir, exist_ok=True)
    if a2 == '-': pairs = [(json.load(open(p['trials']))['trials'], json.load(open(p['spikes']))) for p in json.load(open(a1))]
    else: pairs = [(json.load(open(a1))['trials'], json.load(open(a2)))]
    rows = score_trials(pairs, crit); tab = table(rows); res = []
    for c in crit['criteria']:
        ok, val = judge(tab, c); res.append(dict(id=c['id'], role=c.get('role', 'gate'), stat=c['stat'], arm=c['arm'], value=val, verdict='PASS' if ok else 'FAIL', spec=c))
    me = hashlib.sha256(open(__file__, 'rb').read()).hexdigest()[:12]
    json.dump(dict(scorer='fscore.py', scorer_sha256_12=me, criteria_file=a3, window_ms=crit['window_ms'], table=tab, criteria=res, rows=rows),
              open(os.path.join(outdir, 'score.json'), 'w'), indent=1, default=str)
    L = ['# Functional score (fscore.py %s)' % me, '', 'Window %s ms after onset; response = >= %d spike(s) in the readout cells.' % (crit['window_ms'], crit.get('respond_min_spikes', 1)), '',
         '| arm | condition | n | rate (95 % CI) | frac correct (95 % CI) | FP | FN | mean spikes | median latency ms |', '|---|---|---|---|---|---|---|---|---|']
    for arm, cs in tab.items():
        for k, d in cs.items():
            L.append('| %s | %s | %d | %s %s | %s %s | %d | %d | %s | %s |' % (arm, k, d['n'], d['rate'], d['rate_ci95'], d['frac_correct'], d['frac_correct_ci95'], d['fp'], d['fn'], d['mean_count'], d['median_latency_ms']))
    L += ['', '| criterion | role | stat | value | verdict |', '|---|---|---|---|---|']
    for r in res: L.append('| %s | %s | %s | %s | **%s** |' % (r['id'], r['role'], r['stat'], json.dumps(r['value'], default=str), r['verdict']))
    open(os.path.join(outdir, 'score.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__':
    main()
