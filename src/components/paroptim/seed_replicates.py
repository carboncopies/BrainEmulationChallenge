#!/usr/bin/env python3
"""Seed replicates: how much do repeated simulations of the same parameters scatter?

No model can predict a single simulation more precisely than simulations of
the same parameters repeat. This script measures that scatter, the noise floor,
by rerunning a few labeled samples with new random seeds, and compares it with
the error of the random forest. Step 7 of "Is the model good enough?" in the
process document (ML Optimization of Netmorph Parameters).

Three steps:

1. select: pick samples spread over the parameter space from a labeled
   spreadsheet, and write a replicate directory with the samples to rerun and
   a shell script that runs them with each seed:

     seed_replicates.py select LABELED.xlsx OUTDIR --params days KC.shape.radius ... \
         --labeler ../../Drosophilla_model/gen_autonm_labels.py \
         --modelfile ../../Drosophilla_model/nesvbp-mushroombody

2. Run OUTDIR/run_replicates.sh where NES runs (on the VM, so that the
   labeler's RAM check looks at the right machine). Each seed runs in its own
   subdirectory, because the labeler keeps its batch state in the current
   directory. Results: OUTDIR/replicates-labeled-[<date>-]RS<seed>.xlsx.

3. analyze: pooled scatter between runs, by band of a column such as the
   number of neurons, against the model's out-of-bag error:

     seed_replicates.py analyze LABELED.xlsx OUTDIR --params ... \
         --target "drivable_PNKC / n_KC" --band n_KC --band-edges 16 40 96 129

The target is a column name or a pandas expression of columns. A seed equal to
the seed of the original batch checks whether runs reproduce exactly (Netmorph
does not always, with identical seeds: a known bug). Those runs count towards
the scatter as well.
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

ROWS_CSV = 'replicates_rows.csv'      # replicate row -> row in the labeled spreadsheet
SAMPLES_XLSX = 'replicates.xlsx'      # parameter columns only, as the labeler expects
SETTINGS_JSON = 'replicates.json'


def read_labeled(path):
    df = pd.read_excel(path)
    df.columns = [str(c).strip() for c in df.columns]
    return df


def spread_rows(X, n, first):
    """Pick n rows of X that are spread out: each next row is the one farthest
    (in min-max scaled parameter space) from the rows picked so far."""
    Z = (X - X.min()) / (X.max() - X.min()).replace(0, 1)
    Z = Z.values
    picked = [first]
    dist = np.linalg.norm(Z - Z[first], axis=1)
    while len(picked) < n:
        nxt = int(np.argmax(dist))
        picked.append(nxt)
        dist = np.minimum(dist, np.linalg.norm(Z - Z[nxt], axis=1))
    return picked


def cmd_select(a):
    df = read_labeled(a.labeled)
    missing = [p for p in a.params if p not in df.columns]
    if missing:
        sys.exit('Columns not in %s: %s' % (a.labeled, missing))
    if len(a.seeds) < 1:
        sys.exit('Give at least one seed.')
    # Start from the row nearest the middle of the space, then spread out.
    X = df[a.params]
    mid = ((X - X.mean()) / X.std()).pow(2).sum(axis=1).values.argmin()
    pos = spread_rows(X, a.n, int(mid))
    rows = df.index[pos]
    os.makedirs(a.outdir, exist_ok=True)
    df.loc[rows, a.params].to_excel(os.path.join(a.outdir, SAMPLES_XLSX), index=False)
    pd.DataFrame({'orig_row': rows}).to_csv(os.path.join(a.outdir, ROWS_CSV), index=False)
    with open(os.path.join(a.outdir, SETTINGS_JSON), 'w') as f:
        json.dump({'labeled': os.path.abspath(a.labeled), 'params': a.params, 'seeds': a.seeds}, f, indent=2)

    # Paths relative to the seed subdirectories, so that the replicate directory
    # works in any checkout with the same layout (select on the laptop, run on the VM).
    seeddir = os.path.join(a.outdir, 'seed')
    labeler = os.path.relpath(a.labeler, seeddir)
    modelfile = os.path.relpath(a.modelfile, seeddir)
    lines = ['#!/bin/bash',
             '# Rerun the samples in %s with each seed, one subdirectory per seed.' % SAMPLES_XLSX,
             '# Written by seed_replicates.py select. Run it where NES runs.',
             'cd "$(dirname "$0")"',
             'PYTHON=${PYTHON:-python3}']
    for s in a.seeds:
        args = ['"$PYTHON"', shlex.quote(labeler), '-excel', '../' + SAMPLES_XLSX,
                '-modelfile', shlex.quote(modelfile), '-ExpsDB', './ExpsDB.json',
                '-randomseed', str(s), '-deleteresident'
                ] + paroptim.metadata_args(a.labeler, 'seed_replicates/%s' % os.path.basename(os.path.abspath(a.outdir)),
                                           'paroptim,seed-replicates',
                                           'Seed replicates: the measured seed-to-seed scatter of the parameter model')
        if a.batchlimit:
            args += ['-batchlimit', str(a.batchlimit)]
        args += a.extra
        lines.append('mkdir -p seed%d && (cd seed%d && %s > run.log 2>&1) &' % (s, s, ' '.join(args)))
    lines += ['wait', 'ls -l replicates-labeled-*RS*.xlsx']
    sh = os.path.join(a.outdir, 'run_replicates.sh')
    with open(sh, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    os.chmod(sh, 0o755)

    print('Picked %d samples (rows %s) of %s.' % (len(rows), list(rows), a.labeled))
    print(df.loc[rows, a.params].describe().loc[['min', 'max']].to_string())
    print('Wrote %s, %s and %s.' % (SAMPLES_XLSX, ROWS_CSV, os.path.basename(sh)))
    print('Next: run %s where NES runs; it starts all %d seeds at once.' % (sh, len(a.seeds)))


def pooled_sd(groups):
    """Pooled SD over samples (each with >= 2 runs), and its degrees of freedom."""
    ss = sum(((g - g.mean()) ** 2).sum() for g in groups if len(g) > 1)
    dof = sum(len(g) - 1 for g in groups if len(g) > 1)
    return (np.sqrt(ss / dof) if dof else np.nan), dof


def sd_ci(sd, dof, level=0.95):
    from scipy.stats import chi2
    if not dof:
        return np.nan, np.nan
    lo = np.sqrt(dof * sd ** 2 / chi2.ppf(1 - (1 - level) / 2, dof))
    hi = np.sqrt(dof * sd ** 2 / chi2.ppf((1 - level) / 2, dof))
    return lo, hi


def suffix(a):
    return '_' + a.tag if a.tag else ''


def cmd_analyze(a):
    from scipy.stats import ttest_rel
    from sklearn.ensemble import RandomForestRegressor
    df = read_labeled(a.labeled)
    y = df.eval(a.target) if a.target not in df.columns else df[a.target]
    rows = pd.read_csv(os.path.join(a.outdir, ROWS_CSV))['orig_row'].values

    runs = [pd.DataFrame({'orig_row': rows, 'seed': 0, 'value': y.loc[rows].values})]
    seeds = []
    for f in sorted(glob.glob(os.path.join(a.outdir, 'replicates-labeled-*RS*.xlsx'))):
        seed = int(re.search(r'-RS(\d+)\.xlsx$', f).group(1))
        r = read_labeled(f)
        if len(r) != len(rows) or not np.allclose(r[a.params].values, df.loc[rows, a.params].values):
            sys.exit('%s does not hold the samples of %s in order.' % (f, ROWS_CSV))
        v = r.eval(a.target) if a.target not in r.columns else r[a.target]
        runs.append(pd.DataFrame({'orig_row': rows, 'seed': seed, 'value': v.values}))
        seeds.append(seed)
    if not seeds:
        sys.exit('No replicates-labeled-*RS*.xlsx in %s yet.' % a.outdir)
    runs = pd.concat(runs, ignore_index=True)
    if a.replicates_only:
        # The original batch may differ from the replicates by more than seed: another
        # build, another machine state. Then measure the scatter among the replicates only.
        runs = runs[runs.seed != 0].reset_index(drop=True)
    runs.to_csv(os.path.join(a.outdir, 'replicate_runs%s.csv' % suffix(a)), index=False)

    # Model error: out-of-bag predictions of a random forest on the whole labeled set.
    rf = RandomForestRegressor(n_estimators=1000, oob_score=True, random_state=27, n_jobs=-1)
    done = y >= 0  # failed samples carry -1: leave them out of the model
    rf.fit(df.loc[done, a.params], y[done])
    oob = pd.Series(rf.oob_prediction_, df.index[done])
    print('Random forest on %d completed samples (%d failed left out): OOB R2 %.3f' % (done.sum(), (~done).sum(), rf.oob_score_))

    band_col = a.band

    per = runs.groupby('orig_row')['value']
    stats = []
    bands = pd.cut(df[band_col], a.band_edges, right=False).astype(str) if band_col else pd.Series('all', index=df.index)
    for b in sorted(bands.loc[rows].unique()) + (['all'] if band_col else []):
        rr = rows if b == 'all' else [r for r in rows if bands.loc[r] == b]
        groups = [per.get_group(r).values for r in rr]
        sd, dof = pooled_sd(groups)
        lo, hi = sd_ci(sd, dof)
        idx = oob.index if b == 'all' else bands.index[(bands == b) & done]
        rmse = np.sqrt(((y.loc[idx] - oob.loc[idx]) ** 2).mean())
        stats.append({'band': b, 'samples': len(rr), 'runs': sum(len(g) for g in groups),
                      'pooled_sd': sd, 'ci95_low': lo, 'ci95_high': hi, 'oob_rmse': rmse})
    stats = pd.DataFrame(stats)
    stats.to_csv(os.path.join(a.outdir, 'replicate_stats%s.csv' % suffix(a)), index=False)
    print('\nScatter between runs (pooled SD) and model error (OOB RMSE)%s:'
          % ((' by ' + band_col) if band_col else ''))
    print(stats.round(3).to_string(index=False))

    new = runs[runs.seed.isin([s for s in seeds if s != a.original_seed])]
    if len(new):
        m = new.groupby('orig_row')['value'].mean()
        t = ttest_rel(m.values, y.loc[m.index].values)
        print('\nNew seeds vs the original batch: mean difference %+.3f, p = %.2f (paired t-test)'
              % ((m - y.loc[m.index]).mean(), t.pvalue))
    if a.original_seed in seeds:
        rep = runs[runs.seed == a.original_seed].set_index('orig_row')['value']
        same = np.isclose(rep.values, y.loc[rep.index].values)
        print('Original seed %d rerun: %d of %d samples reproduce the original value.'
              % (a.original_seed, same.sum(), len(same)))

    plot(a, df, y, oob, runs, rows, seeds, stats)


def plot(a, df, y, oob, runs, rows, seeds, stats):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    lowq, highq = np.percentile(y.loc[oob.index] - oob, [2.5, 97.5])
    order = sorted(rows, key=lambda r: tuple(df.loc[r, c] for c in ([a.band] if a.band else []) + a.params))
    f, ax = plt.subplots(figsize=(max(8, 0.9 * len(order) + 2), 5.5))
    for i, r in enumerate(order):
        lab = (lambda s: s) if i == 0 else (lambda s: None)
        ax.errorbar(i, oob[r], yerr=[[-lowq], [highq]], fmt='s', color='tab:red', ms=7, capsize=5, alpha=0.7,
                    label=lab('Model (out-of-bag) with 95% interval'))
        ax.scatter(i - 0.15, y[r], marker='D', s=60, color='black', zorder=3, label=lab('Original batch'))
        s = runs[(runs.orig_row == r) & (runs.seed != 0)]
        new = s[s.seed != a.original_seed]
        ax.scatter(np.full(len(new), i + 0.15), new.value, s=50, color='tab:blue', zorder=3,
                   label=lab('New seeds'))
        rep = s[s.seed == a.original_seed]
        if len(rep):
            ax.scatter(np.full(len(rep), i + 0.15), rep.value, s=80, facecolors='none', edgecolors='tab:orange',
                       linewidths=2, zorder=4, label='Original seed, rerun')
    h, l = ax.get_legend_handles_labels()
    d = dict(zip(l, h))
    ax.legend(d.values(), d.keys(), fontsize=10)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(['#%d' % r + ('\n%s %g' % (a.band, df.loc[r, a.band]) if a.band else '') for r in order],
                       fontsize=9)
    ax.set_ylabel(a.target)
    allsd = stats[stats.band == 'all'].iloc[0] if (stats.band == 'all').any() else stats.iloc[0]
    ax.set_title('Seed replicates: pooled SD %.3f, model OOB RMSE %.3f' % (allsd.pooled_sd, allsd.oob_rmse))
    ax.grid(True, color='#DDDDDD')
    f.tight_layout()
    out = os.path.join(a.outdir, 'seed_replicates%s.png' % suffix(a))
    f.savefig(out, dpi=130)
    print('\nWrote %s, replicate_stats.csv and replicate_runs.csv in %s.' % (os.path.basename(out), a.outdir))


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('select', help='pick samples and write the replicate directory')
    s.add_argument('labeled', help='labeled spreadsheet of the original batch')
    s.add_argument('outdir')
    s.add_argument('--params', nargs='+', required=True, help='parameter columns, as the labeler expects them')
    s.add_argument('--n', type=int, default=12, help='samples to rerun (default 12)')
    s.add_argument('--seeds', type=int, nargs='+', default=[20261201, 20261202],
                   help='new random seeds (default 20261201 20261202); add the original seed to test reproducibility')
    s.add_argument('--labeler', required=True, help="the example's gen_autonm_labels.py")
    s.add_argument('--modelfile', required=True, help="the example's Netmorph model file")
    s.add_argument('--batchlimit', type=int, default=0, help='passed to the labeler (default: none)')
    s.add_argument('--extra', nargs=argparse.REMAINDER, default=[], help='further labeler arguments, last')
    s.set_defaults(func=cmd_select)
    z = sub.add_parser('analyze', help='scatter between runs against the model error')
    z.add_argument('labeled')
    z.add_argument('outdir')
    z.add_argument('--params', nargs='+', required=True)
    z.add_argument('--target', required=True, help='column or pandas expression, e.g. "drivable_PNKC / n_KC"')
    z.add_argument('--band', help='column to split the results by, e.g. n_KC')
    z.add_argument('--band-edges', type=float, nargs='+', help='band edges, lower edge included')
    z.add_argument('--replicates-only', action='store_true',
                   help='scatter among the replicate runs only, without the original batch')
    z.add_argument('--tag', help='appended to the output file names, e.g. the target, to keep several analyses')
    z.add_argument('--original-seed', type=int, default=20240628, help='seed of the original batch')
    z.set_defaults(func=cmd_analyze)
    a = p.parse_args()
    if getattr(a, 'band', None) and not a.band_edges:
        p.error('--band needs --band-edges')
    a.func(a)


if __name__ == '__main__':
    main()
