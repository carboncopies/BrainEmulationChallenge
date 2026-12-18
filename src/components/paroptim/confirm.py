#!/usr/bin/env python3
"""Phase 2: grow recommended parameter sets and check that they meet the requirement.

  confirm.py select SETTINGS.json K [--n 8] [--seeds S1 S2 S3]
      Picks the n cheapest feasible parameter sets whose probability of reaching
      K in one run is at least the requirement's reliability (see recommend.py), at most one per combination of the
      'spread' columns (default: pyramidal and shape.radius) so that the sets
      differ. Writes <outdir>/confirm_K<K>/confirm.xlsx and run_confirm.sh, which
      grows each set with each seed through the example's labeler, one
      subdirectory per seed. Run that where NES runs.

  confirm.py analyze SETTINGS.json K
      Reads the labeled sheets the runs wrote (confirm-labeled-*RS<seed>.xlsx)
      and reports, per parameter set: the label of each run, how many runs reach
      K, the model's prediction, and the probability it gave (with the current
      settings), so that the noise allowance can be checked against the runs. Writes confirm_results.csv and a figure.

The settings need "labeler" and "modelfile" (paths relative to the settings
file), and a "requirement" with "cost" (see README.md). The labeler is run with
the settings' "labeler_args", if any.
"""

import argparse
import glob
import json
import os
import re
import shlex
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paroptim  # noqa: E402

SHEET = 'confirm.xlsx'


def confirm_dir(st, k):
    """<confirm_dir>/confirm_K<K>: the settings' "confirm_dir" (default: outdir). Phase 2
    runs are data worth keeping, so the settings can put them outside the results folder."""
    base = st.get('confirm_dir')
    if base is None:
        return st.outdir(f'confirm_K{k:g}')
    d = st.file(os.path.join(base, f'confirm_K{k:g}'))
    os.makedirs(d, exist_ok=True)
    return d


def cmd_select(st, a):
    P, T = st.parameters, st.target
    req = st.get('requirement', {})
    cost = [req['cost']] if isinstance(req.get('cost'), str) else list(req.get('cost', ['pyramidal']))
    # one pick per combination of these columns, so the sets differ (default: Pyr-Pyr's
    # pyramidal and shape.radius, else the replicates_band column, else the first cost column)
    spread = (a.spread or st.get('confirm_spread')
              or [c for c in ('pyramidal', 'shape.radius') if c in P]
              or [c for c in [st.get('replicates_band'), cost[0]] if c in P][:1])
    ok, _ = paroptim.load_labeled(st)
    rf = paroptim.fit(st, ok[P], ok[T], oob=False)
    g = paroptim.grid(st, ok)
    g = g[g.feasible].reset_index(drop=True)
    g['pred'], g['lo'], g['hi'] = paroptim.interval(rf, g[P])
    g['noise_sd'] = paroptim.noise_sd(st, g)
    rel, offset = paroptim.reliability(st)
    g['p_reach'] = paroptim.reach_probability(g.pred, g.lo, g.hi, g.noise_sd, a.k, paroptim.is_integer_label(ok[T]), offset)
    meet = g[g.p_reach >= rel].sort_values(cost + ['p_reach'], ascending=[True] * len(cost) + [False])
    if meet.empty:
        sys.exit(f'No feasible grid point reaches {a.k} with probability {rel} or more.')
    pick = (meet.drop_duplicates(subset=spread) if spread else meet).head(a.n).reset_index(drop=True)
    d = confirm_dir(st, a.k)
    path = os.path.join(d, SHEET)
    if os.path.exists(path):
        sys.exit(f'{path} exists: not overwriting it.')
    pick[P].to_excel(path, index=False)
    pick[P + ['pred', 'lo', 'hi', 'noise_sd', 'p_reach']].to_csv(os.path.join(d, 'confirm_predictions.csv'), index=False)

    seeddir = os.path.join(d, 'seed')
    labeler = os.path.relpath(st.file(st.s['labeler']), seeddir)
    modelfile = os.path.relpath(st.file(st.s['modelfile']), seeddir)
    extra = list(st.get('labeler_args', []))
    lines = ['#!/bin/bash',
             f'# Phase 2 for {st.name}: grow the parameter sets in {SHEET} with each seed.',
             '# Written by confirm.py select. Run it where NES runs.',
             'cd "$(dirname "$0")"',
             'PYTHON=${PYTHON:-python3}']
    for s in a.seeds:
        args = ['"$PYTHON"', shlex.quote(labeler), '-excel', '../' + SHEET, '-modelfile', shlex.quote(modelfile),
                '-ExpsDB', './ExpsDB.json', '-randomseed', str(s), '-deleteresident'
                ] + paroptim.metadata_args(st.file(st.s['labeler']), f'{st.name}/phase2_confirm_K{a.k:g}',
                                           f'paroptim,phase2,{st.name}',
                                           f'Phase 2 test of {st.name}, K = {a.k:g}: evidence for the recommended parameters'
                ) + [shlex.quote(x) for x in extra]
        lines.append(f'mkdir -p seed{s} && (cd seed{s} && {" ".join(args)} > run.log 2>&1) &')
    lines += ['wait', 'ls -l confirm-labeled-*RS*.xlsx']
    sh = os.path.join(d, 'run_confirm.sh')
    with open(sh, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    os.chmod(sh, 0o755)
    with open(os.path.join(d, 'confirm.json'), 'w') as f:
        json.dump({'settings': os.path.basename(st.path), 'target': T, 'K': a.k, 'seeds': a.seeds,
                   'cost': cost, 'spread': spread, 'reliability': rel, 'build_offset': offset,
                   'grid_points_meeting_K': len(meet)}, f, indent=2)
    print(pick[P + ['pred', 'lo', 'hi', 'noise_sd', 'p_reach']].round(2).to_string())
    print(f'{len(pick)} parameter sets x {len(a.seeds)} seeds = {len(pick) * len(a.seeds)} runs. '
          f'Wrote {path} and {sh}.')


def cmd_analyze(st, a):
    T = st.target
    d = confirm_dir(st, a.k)
    pred = pd.read_csv(os.path.join(d, 'confirm_predictions.csv'))
    runs = []
    for f in sorted(glob.glob(os.path.join(d, 'confirm-labeled-*RS*.xlsx'))):
        seed = int(re.search(r'-RS(\d+)\.xlsx$', f).group(1))
        r = paroptim.add_derived(st, paroptim.read_sheet(f))
        if len(r) != len(pred) or not np.allclose(r[st.parameters].values, pred[st.parameters].values):
            sys.exit(f'{f} does not hold the parameter sets of {SHEET} in order.')
        runs.append(pd.DataFrame({'set': range(len(r)), 'seed': seed, 'value': r[T].values}))
    if not runs:
        sys.exit(f'No confirm-labeled-*RS*.xlsx in {d} yet.')
    runs = pd.concat(runs, ignore_index=True)
    per = runs.groupby('set')['value']
    out = pred.copy()
    out['runs'] = per.size()
    out['failed'] = per.apply(lambda v: int((v < 0).sum()))
    out['values'] = per.apply(lambda v: ','.join(str(int(x)) for x in v))
    out['mean'] = per.apply(lambda v: float(v[v >= 0].mean()) if (v >= 0).any() else np.nan)
    out['reach_K'] = per.apply(lambda v: int((v >= a.k).sum()))
    # The probability of reaching K under the current settings (also for sets picked
    # before the noise allowance existed), and how many runs it expected to reach K.
    ok, _ = paroptim.load_labeled(st)
    rel, offset = paroptim.reliability(st)
    out['noise_sd'] = paroptim.noise_sd(st, out)
    out['p_reach'] = paroptim.reach_probability(out.pred, out.lo, out.hi, out.noise_sd, a.k,
                                                paroptim.is_integer_label(ok[T]), offset)
    out.to_csv(os.path.join(d, 'confirm_results.csv'), index=False)
    print(out.drop(columns=['hi']).round(2).to_string())
    n, m = int(out.runs.sum() - out.failed.sum()), int(out.reach_K.sum())
    print(f'\n{m} of {n} completed runs reach {T} >= {a.k:g} '
          f'({int((out.reach_K == out.runs).sum())} of {len(out)} parameter sets in every run); '
          f'the noise allowance expected {float((out.p_reach * (out.runs - out.failed)).sum()):.1f}. '
          f'Sets that meet reliability {rel:g}: {int((out.p_reach >= rel).sum())} of {len(out)}.')

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(max(7, 0.9 * len(out) + 2), 4.8))
    for i in range(len(out)):
        ax.errorbar(i, out.pred[i], yerr=[[max(out.pred[i] - out.lo[i], 0)], [max(out.hi[i] - out.pred[i], 0)]], fmt='s', color='tab:red',
                    ms=6, capsize=4, alpha=0.7, label='model prediction, 95% interval of the trees' if i == 0 else None)
        v = runs[runs.set == i].value
        ax.scatter(i + 0.15 + 0.08 * np.arange(len(v)), v, color='tab:blue', zorder=3, label='grown (one per seed)' if i == 0 else None)
    ax.axhline(a.k, color='k', ls='--', lw=1, label=f'K = {a.k:g}')
    ax.set_xticks(range(len(out)))
    ax.set_xticklabels([f'#{i}\n' + '\n'.join(f'{c} {out.loc[i, c]:g}' for c in ('pyramidal', 'shape.radius', 'days'))
                        for i in range(len(out))], fontsize=8)
    ax.set_ylabel(T); ax.legend(fontsize=9); ax.set_title(f'Phase 2: {m} of {n} runs reach {T} >= {a.k:g}')
    fig.tight_layout(); fig.savefig(os.path.join(d, 'confirm.png'), dpi=130)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('select')
    s.add_argument('settings'); s.add_argument('k', type=float)
    s.add_argument('--n', type=int, default=8, help='parameter sets (default 8)')
    s.add_argument('--seeds', type=int, nargs='+', default=[20261211, 20261212, 20261213])
    s.add_argument('--spread', nargs='+', help='at most one set per combination of these columns')
    z = sub.add_parser('analyze')
    z.add_argument('settings'); z.add_argument('k', type=float)
    a = ap.parse_args()
    st = paroptim.Settings(a.settings)
    (cmd_select if a.cmd == 'select' else cmd_analyze)(st, a)


if __name__ == '__main__':
    main()
