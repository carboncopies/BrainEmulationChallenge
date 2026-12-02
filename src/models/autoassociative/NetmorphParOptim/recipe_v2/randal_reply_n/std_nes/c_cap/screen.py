#!/usr/bin/env python3
"""Reduced-model screen (PREREGISTRATION_cap.md): designs x STD {(0.4,500),(0.6,500)} x stress {1.09,1.15,1.21} x both models.
Cues: 20 random per class (seed 101, members only) + the M2025 cue set (drawn from the member list). Writes screen.json. <= 8 processes."""
import sys, json, itertools, hashlib, numpy as np
from multiprocessing import Pool
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/std_nes/c_cap/'; sys.path.insert(0, HERE)
import design_c as DC
DROP = {66666: (), 77777: (0,)}
DESIGNS = [('F', T4, c) for T4, c in itertools.product((10.0, 11.0, 12.0), (2.4, 2.6, 2.8, 3.0))] + [('P', 12.0, None)]
STDS = [(0.4, 500.0), (0.6, 500.0)]; STRESS = [1.09, 1.15, 1.21]

def design(seed, fam, T4, c):
    S, Z, Xbg = DC.make(seed, fam, T4, c, DROP[seed]); return S, Z

def job(a):
    seed, fam, T4, c, std, st = a
    import rnt_c as R
    S, Z = design(seed, fam, T4, c); key = 's%d' % seed; kp = S['keep']
    b = R.build_c(key, Z, stress=st); A17 = b['A']; Am = [A17[j] for j in kp]
    cl1, m1 = R.random_events(20, 101, members=kp); cl2, m2 = R.events_key(key, Am, 'M2025-', A17=A17)
    ras = R.sim3(b, cl1 + cl2, R.default_cv(), std=std)
    rows = R.score(ras, m1 + m2, members=kp); s = R.summary(rows)
    s['dropped_spiked'] = sum(r['dropped_spiked'] for r in rows); s['median_last_p50'] = float(np.median([r['last_ms'] for r in rows if r['kind'] == 'p50' and r['complete']] or [0]))
    return dict(seed=seed, fam=fam, T4=T4, c=c, U=std[0], tau=std[1], stress=st, **{k: list(v) if isinstance(v, tuple) else v for k, v in s.items()})

def ok(r):
    f = lambda p: p[0] / p[1]
    return f(r['p75_ce']) >= 0.9 and f(r['p50_ce']) >= 0.6 and r['p25_any'][0] == 0 and r['p1_any'][0] == 0

if __name__ == '__main__':
    seen = {}; jobs = []
    for seed in (66666, 77777):
        for fam, T4, c in DESIGNS:
            S, Z = design(seed, fam, T4, c); h = hashlib.md5(np.round(Z, 6).tobytes()).hexdigest()
            if h in seen: print('duplicate', seed, fam, T4, c, '=', seen[h]); continue
            seen[h] = (seed, fam, T4, c)
            for std, st in itertools.product(STDS, STRESS): jobs.append((seed, fam, T4, c, std, st))
    print(len(jobs), 'jobs', flush=True)
    with Pool(8) as p: res = p.map(job, jobs, chunksize=1)
    for r in res: r['ok'] = ok(r)
    json.dump(res, open(HERE + 'screen.json', 'w'), indent=1)
    # per design x U: cells passing (3 stress x 2 models)
    agg = {}
    for r in res:
        k = (r['fam'], r['T4'], r['c'], r['U']); agg.setdefault(k, []).append(r)
    for k, rs in sorted(agg.items(), key=lambda kv: -sum(x['ok'] for x in kv[1])):
        print(k, 'pass %d/%d' % (sum(x['ok'] for x in rs), len(rs)), ' | '.join('s%d st%.2f 75:%d/%d 50:%d/%d 25any:%d 1any:%d drop:%d' % (x['seed'] % 100000, x['stress'], *x['p75_ce'], *x['p50_ce'], x['p25_any'][0], x['p1_any'][0], x['dropped_spiked']) for x in sorted(rs, key=lambda x: (x['seed'], x['stress']))))
