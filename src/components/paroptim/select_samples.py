#!/usr/bin/env python3
"""Select the next samples to simulate (Phase 1, 2, ...).

The selection step of Marianna Gabrielyan's Phase1_Optim notebook. It fits the
random forest to all labeled samples, predicts the label on the full grid of
the Phase 0 parameter space, and draws samples evenly across bins of the
predicted label. Reads the "selection" block of the settings file:

  "selection": {
    "bins":    [0, 2500, 5000, 7500, 10000],  lower edges; the last bin has no upper limit
    "per_bin": 60,                            samples drawn from each bin
    "seed":    2024,                          random draw
    "exclude": ["ParameterSpace_700_samples.xlsx", ...],  parameter sets already simulated
    "output":  "Phase1_....xlsx"
  }

Changes from the notebook:
- Parameter sets already simulated (the labeled sheets and the "exclude" sheets)
  are removed by an anti-join. The notebook's concat/drop_duplicates kept them.
- Grid points outside the settings' feasibility rule are not drawn.
- A bin with fewer points than per_bin gives all it has, and the report says so.

The output has the parameter columns the labeler needs (those of the first
"exclude" sheet, e.g. with interneuron, set to the value of the Phase 0 samples
if it is constant there), plus pred, lo, hi (the trees' 95% interval) and bin.
Never overwrites.

Usage: select_samples.py SETTINGS.json [--dry-run]
"""

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paroptim  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    ap.add_argument('--dry-run', action='store_true', help='report the bins, write nothing')
    a = ap.parse_args()
    st = paroptim.Settings(a.settings)
    P, T = st.parameters, st.target
    sel = st.get('selection')
    if not sel:
        sys.exit(f'{a.settings} has no "selection" block.')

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

    edges = list(sel['bins']) + [np.inf]
    rng = np.random.default_rng(sel.get('seed', 0))
    picks, report = [], []
    for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        b = g[(g.pred >= lo) & (g.pred < hi)]
        k = min(sel['per_bin'], len(b))
        picks.append(b.iloc[rng.choice(len(b), size=k, replace=False)].assign(bin=i))
        report.append({'bin': i, 'from': lo, 'to': None if np.isinf(hi) else hi,
                       'grid_points': len(b), 'drawn': k, 'short': sel['per_bin'] - k})
    out = pd.concat(picks, ignore_index=True)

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
    out = out[cols + ['pred', 'lo', 'hi', 'bin']]
    assert not paroptim.key(out, P).isin(set(paroptim.key(known, P))).any()
    assert not paroptim.key(out, P).duplicated().any()

    rep = {'settings': os.path.basename(st.path), 'target': T, 'labeled_samples': len(ok), 'failed_samples': len(failed),
           'grid_points': n_grid, 'already_simulated': n_known, 'infeasible': n_infeasible,
           'candidates': len(g), 'bins': report, 'selected': len(out)}
    print(pd.DataFrame(report).to_string(index=False))
    print(f'{len(out)} samples selected from {len(g):,} candidate grid points '
          f'({n_known} already simulated and {n_infeasible:,} infeasible left out).')
    if a.dry_run:
        return
    path = st.file(sel['output'])
    paroptim.write_new(out, path)
    with open(os.path.splitext(path)[0] + '_selection.json', 'x') as f:
        json.dump(rep | {'selection': sel, 'model': st.model}, f, indent=2, default=float)
    print('Wrote', path)


if __name__ == '__main__':
    main()
