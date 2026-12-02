"""Aggregate tuning runs + transfer tests (PREREGISTRATION_B.md sections 4, 6). Writes analysis_b.json and prints a table.
Transfer: each run's best point that reached loss 0 is re-evaluated (no re-tuning) on (a) its own assembly, all events; (b) the other assembly, tuning set and all events."""
import sys, os, json, glob, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tune
OTHER = {'s66666': 's77777', 's77777': 's66666'}
def evals(args):
    key, x, which = args; o = tune.objectives(tune.simulate(key, np.array(x), which=which)); v = tune.violations(o)
    rows = tune.simulate(key, np.array(x), which='all') if which == 'all' else None
    p50 = float(np.mean([m['complete'] for ev, m in rows if ev['kind'] == 'p50'])) if rows else None
    return dict(loss=float(sum(v.values())), failed=[k for k, val in v.items() if val > 0], o=o, p50_complete=p50)
def main():
    runs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(HERE, 'runs', '*.json')))]
    tab = {}
    for r in runs:
        t = tab.setdefault((r['method'], r['key']), []); t.append(r)
    out = dict(summary={}, transfer=[])
    print('%-8s %-7s %-9s %-24s %-10s %s' % ('method', 'key', 'success', 'evals to success', 'median', 'best loss (failures)'))
    for (m, k), rs in sorted(tab.items()):
        ev = [r['first_success'] if r['first_success'] else np.inf for r in rs]; succ = sum(np.isfinite(ev))
        med = float(np.median([e if np.isfinite(e) else 400 for e in ev]))
        out['summary']['%s %s' % (m, k)] = dict(n=len(rs), success=int(succ), evals=[None if not np.isfinite(e) else int(e) for e in ev], median_censored400=med,
                                                best_losses=[round(r['best_loss'], 3) for r in rs], wall_s=[r['wall_s'] for r in rs])
        print('%-8s %-7s %d/%-7d %-24s %-10s %s' % (m, k, succ, len(rs), [None if not np.isfinite(e) else int(e) for e in ev], med, [round(r['best_loss'], 2) for r in rs]))
    # post-hoc STRICT success (DEVIATIONS_B 1): loss 0 AND every completing event <= 150 ms; from the eval logs
    print('STRICT (post hoc): first eval with loss 0 and dur_max <= 150')
    for (m, k), rs in sorted(tab.items()):
        st = []
        for r in rs:
            fs = None; bestx = None
            for l in open(os.path.join(HERE, 'runs', '%s_%s_%d.jsonl' % (m, k, r['seed']))):
                e = json.loads(l)
                if e['loss'] == 0 and e['o'].get('dur_max') is not None and e['o']['dur_max'] <= 150: fs = e['n']; bestx = e['x']; break
            st.append(fs); r['strict_x'] = bestx
        out['summary']['%s %s' % (m, k)]['strict_evals'] = st
        print('  %-8s %-7s %d/%d %s' % (m, k, sum(s is not None for s in st), len(st), st))
    allm = {}
    for (m, k), rs in tab.items():
        for r in rs: allm.setdefault(m, []).append(r['first_success'] or 400)
    out['pooled_median_censored'] = {m: float(np.median(v)) for m, v in allm.items()}; print('pooled median (censored 400):', out['pooled_median_censored'])
    jobs, meta = [], []
    for r in runs:
        if r['best_loss'] != 0: continue
        x = [r['best_x'][n] for n in tune.NAMES]
        for key, which in ((r['key'], 'all'), (OTHER[r['key']], 'tune'), (OTHER[r['key']], 'all')):
            jobs.append((key, x, which)); meta.append(dict(run='%s_%s_%d' % (r['method'], r['key'], r['seed']), on=key, which=which, x=r['best_x']))
    with Pool(8) as p: res = p.map(evals, jobs)
    for m_, r_ in zip(meta, res): m_.update(r_); out['transfer'].append(m_)
    for m_ in out['transfer']:
        print('%-22s on %-7s %-4s loss %6.2f fail %s p50 %s' % (m_['run'], m_['on'], m_['which'], m_['loss'], m_['failed'], m_['p50_complete']))
    json.dump(out, open(os.path.join(HERE, 'analysis_b.json'), 'w'), indent=1, default=float)
if __name__ == '__main__': main()
