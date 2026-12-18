#!/usr/bin/env python3
"""Select the next samples to simulate (Phase 1), and write the batch that grows them.

Use it when analyze.py says the model is not good enough yet: its error is well
above the seed-replicate scatter and the learning curve still falls. The model is
fitted to all labeled samples; the samples are drawn from the feasible grid points
not simulated yet. Reads the "selection" block of the settings file:

  "selection": {
    "strategy": "frontier",        or "bins" (default)
    -- strategy "bins": Marianna Gabrielyan's Phase1_Optim notebook. Even cover of
       the predicted label; improves the model everywhere.
    "bins":    [0, 2, 4, 6, 8],     lower edges of the predicted label; the last bin has no upper limit
    "per_bin": 60,                  samples drawn from each bin
    -- strategy "frontier": the grid points that decide the recommendation. For each
       required value K, the points whose chance of reaching K is still undecided
       (p_range) and whose cost is near the cheapest that reaches K (window), drawn
       with weight on the model's own doubt (the trees' spread: the part more samples
       can reduce; the seed scatter they cannot).
    "thresholds": [2, 3, 4, 5, 6, 8, 10],   default: requirement.thresholds
    "per_threshold": 20,
    "p_range": [0.05, 0.97],        chance of reaching K (paroptim.reach_probability)
    "window": 2,                    levels of the first cost column below the cheapest at 50%
                                    and above the cheapest at the requirement's reliability
    -- both
    "seed":    2024,                random draw
    "exclude": ["Phase0_700_samples_nm2026.11.0.xlsx"],  sample sheets already simulated
    "output":  "phase1_nm2026.11.0/Phase1_recall_frontier.xlsx",
    "randomseed": 20240628          Netmorph seed of the batch (default: that of Phase 0)
  }

Changes from the notebook:
- Parameter sets already simulated (the labeled sheets and the "exclude" sheets)
  are removed by an anti-join. The notebook's concat/drop_duplicates kept them.
- Grid points outside the settings' feasibility rule are not drawn.
- A bin with fewer points than per_bin gives all it has, and the report says so.

Writes (never overwrites), next to "output":
  <output>.xlsx              the samples, with only the columns the labeler takes
                             (it refuses unknown columns)
  <output>_predictions.csv   the same rows with pred, lo, hi (the trees' 95%
                             interval) and bin, or K and p_reach
  <output>_selection.json    what was drawn and why
  run_<output>.sh            grows and labels them on NES with the settings'
                             labeler, modelfile and labeler_args, in <output>_RS<seed>/

After the batch: add the labeled sheet it writes (<output>-labeled-*-RS<seed>.xlsx)
to "labeled" in the settings and run analyze.py again. Other label definitions
come from the stored Netmorph output: relabel_patterns.py (see the example's README).

Usage: select_samples.py SETTINGS.json [--strategy bins|frontier] [--dry-run]
"""

import argparse
import json
import os
import shlex
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paroptim  # noqa: E402


def draw_bins(st, sel, g, rng):
    edges = list(sel['bins']) + [np.inf]
    picks, report = [], []
    for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        b = g[(g.pred >= lo) & (g.pred < hi)]
        k = min(sel['per_bin'], len(b))
        picks.append(b.iloc[rng.choice(len(b), size=k, replace=False)].assign(bin=i))
        report.append({'bin': i, 'from': lo, 'to': None if np.isinf(hi) else hi,
                       'grid_points': len(b), 'drawn': k, 'short': sel['per_bin'] - k})
    return pd.concat(picks, ignore_index=True), report, ['bin']


def draw_frontier(st, sel, g, rng, integer):
    req = st.get('requirement', {})
    cost = [req['cost']] if isinstance(req.get('cost'), str) else list(req.get('cost', [st.parameters[0]]))
    c0 = cost[0]
    levels = np.sort(g[c0].unique())
    rel, offset = paroptim.reliability(st)
    p_lo, p_hi = sel.get('p_range', [0.05, 0.97])
    window = int(sel.get('window', 2))
    per = int(sel.get('per_threshold', 20))
    g = g.assign(noise_sd=paroptim.noise_sd(st, g), tree_sd=(g.hi - g.lo) / 3.92)
    taken = np.zeros(len(g), bool)
    picks, report = [], []
    for k in sel.get('thresholds', req.get('thresholds', [])):
        p = paroptim.reach_probability(g.pred, g.lo, g.hi, g.noise_sd, k, integer, offset)
        reach50, reachrel = g[c0][p >= 0.5], g[c0][p >= rel]
        if reach50.empty:
            report.append({'K': k, 'candidates': 0, 'drawn': 0, 'note': 'no grid point reaches K even at 50%'})
            continue
        i_lo = max(0, int(np.searchsorted(levels, reach50.min())) - window)
        top = reachrel.min() if not reachrel.empty else levels[-1]
        i_hi = min(len(levels) - 1, int(np.searchsorted(levels, top)) + window)
        cand = (g[c0] >= levels[i_lo]) & (g[c0] <= levels[i_hi]) & (p >= p_lo) & (p <= p_hi) & ~taken
        idx = np.flatnonzero(cand.values)
        n = min(per, len(idx))
        if n:
            w = g.tree_sd.values[idx] + 1e-9
            pick = rng.choice(idx, size=n, replace=False, p=w / w.sum())
            taken[pick] = True
            picks.append(g.iloc[pick].assign(K=k, p_reach=p[pick]))
        report.append({'K': k, f'cheapest {c0} at 50%': float(reach50.min()),
                       f'cheapest {c0} at {rel:.0%}': float(reachrel.min()) if not reachrel.empty else None,
                       f'{c0} window': [float(levels[i_lo]), float(levels[i_hi])],
                       'candidates': int(len(idx)), 'drawn': int(n)})
    if not picks:
        sys.exit('No undecided grid points near the frontier: widen p_range or window.')
    return pd.concat(picks, ignore_index=True), report, ['K', 'p_reach', 'noise_sd']


def write_runner(st, sel, path):
    """run_<stem>.sh: grow and label the samples with the settings' labeler (as confirm.py does)."""
    d, stem = os.path.dirname(path), os.path.splitext(os.path.basename(path))[0]
    seed = int(sel.get('randomseed', 20240628))
    run = os.path.join(d, f'{stem}_RS{seed}')
    labeler = os.path.relpath(st.file(st.s['labeler']), run)
    modelfile = os.path.relpath(st.file(st.s['modelfile']), run)
    args = ['"$PYTHON"', shlex.quote(labeler), '-excel', shlex.quote('../' + os.path.basename(path)),
            '-modelfile', shlex.quote(modelfile), '-ExpsDB', './ExpsDB.json', '-randomseed', str(seed),
            '-deleteresident']
    args += paroptim.metadata_args(st.file(st.s['labeler']), f'{st.name}/{stem}', f'paroptim,phase1,{st.name}',
                                   f'Phase 1 samples of {st.name}: training data of the parameter model')
    args += [shlex.quote(x) for x in st.get('labeler_args', [])]
    sh = os.path.join(d, f'run_{stem}.sh')
    lines = ['#!/bin/bash',
             f'# Phase 1 for {st.name}: grow and label the samples in {os.path.basename(path)} on NES.',
             '# Written by select_samples.py. Run it where NES runs; it can be stopped and run again',
             '# (the labeler continues where it stopped; -rerunfailed retries failed samples).',
             'cd "$(dirname "$0")"',
             'PYTHON=${PYTHON:-python3}',
             f'mkdir -p {stem}_RS{seed} && cd {stem}_RS{seed} && {" ".join(args)} "$@" 2>&1 | tee -a run.log',
             f'ls -l ../{stem}-labeled-*RS{seed}.xlsx']
    with open(sh, 'x') as f:
        f.write('\n'.join(lines) + '\n')
    os.chmod(sh, 0o755)
    return sh, seed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    ap.add_argument('--strategy', choices=['bins', 'frontier'], help='overrides selection.strategy')
    ap.add_argument('--dry-run', action='store_true', help='report what would be drawn, write nothing')
    a = ap.parse_args()
    st = paroptim.Settings(a.settings)
    P, T = st.parameters, st.target
    sel = st.get('selection')
    if not sel:
        sys.exit(f'{a.settings} has no "selection" block.')
    strategy = a.strategy or sel.get('strategy', 'bins')

    ok, failed = paroptim.load_labeled(st)
    rf = paroptim.fit(st, ok[P], ok[T], oob=False)  # all labeled samples: this model is for selection
    g = paroptim.grid(st, ok)
    known = pd.concat([ok[P], failed[P]] + [paroptim.read_sheet(st.file(f))[P] for f in sel.get('exclude', [])])
    n_grid = len(g)
    g = paroptim.drop_known(g, known, P)
    n_known = n_grid - len(g)
    n_infeasible = int((~g.feasible).sum())
    g = g[g.feasible].reset_index(drop=True)
    g['pred'], g['lo'], g['hi'] = paroptim.interval(rf, g[P])

    rng = np.random.default_rng(sel.get('seed', 0))
    if strategy == 'bins':
        out, report, extra_cols = draw_bins(st, sel, g, rng)
    else:
        out, report, extra_cols = draw_frontier(st, sel, g, rng, paroptim.is_integer_label(ok[T]))

    # Columns the labeler needs, in the order of the Phase 0 sample sheet
    cols = P
    if sel.get('exclude'):
        ref = paroptim.read_sheet(st.file(sel['exclude'][0]))
        cols = [c for c in ref.columns if c in P or ref[c].nunique() == 1]
        for c in cols:
            if c not in P:
                out[c] = ref[c].iloc[0]
        extra = [c for c in ref.columns if c not in cols]
        if extra:
            print(f'Note: {sel["exclude"][0]} has columns that vary but are not model parameters: {extra}. '
                  'They are left out; check that the labeler does not need them.')
    out = out[cols + ['pred', 'lo', 'hi'] + extra_cols]
    assert not paroptim.key(out, P).isin(set(paroptim.key(known, P))).any()
    assert not paroptim.key(out, P).duplicated().any()

    rep = {'settings': os.path.basename(st.path), 'target': T, 'strategy': strategy,
           'labeled_samples': len(ok), 'failed_samples': len(failed),
           'grid_points': n_grid, 'already_simulated': n_known, 'infeasible': n_infeasible,
           'candidates': len(g), 'report': report, 'selected': len(out)}
    with pd.option_context('display.width', 200):
        print(pd.DataFrame(report).to_string(index=False))
    print(f'{strategy}: {len(out)} samples selected from {len(g):,} candidate grid points '
          f'({n_known} already simulated and {n_infeasible:,} infeasible left out).')
    if a.dry_run:
        return
    path = st.file(sel['output'])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    paroptim.write_new(out[cols], path)
    out.to_csv(os.path.splitext(path)[0] + '_predictions.csv', index=False)
    sh, seed = write_runner(st, sel, path)
    with open(os.path.splitext(path)[0] + '_selection.json', 'x') as f:
        json.dump(rep | {'selection': sel, 'model': st.model, 'runner': os.path.basename(sh)}, f, indent=2, default=float)
    stem = os.path.splitext(os.path.basename(path))[0]
    print(f'Wrote {path} and {sh}.\n'
          f'Next: run {sh} where NES runs; then add {stem}-labeled-<date>-RS{seed}.xlsx to "labeled" '
          f'in {os.path.basename(st.path)} and run analyze.py.')


if __name__ == '__main__':
    main()
