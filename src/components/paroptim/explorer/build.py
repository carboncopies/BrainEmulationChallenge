#!/usr/bin/env python3
"""Build the data of the requirement explorer (index.html in this folder).

    build.py SETTINGS.json DEFINITIONS_DIR [--out data/NAME]

SETTINGS.json is a paroptim settings file (parameters, parameter space,
feasibility, model, cost, Phase 2 folder). DEFINITIONS_DIR holds one folder
per definition of the pattern label, as relabel_definitions.sh writes them:

    DEFINITIONS_DIR/max12-cf50/phase0.xlsx       Phase 0 labeled with that definition
    DEFINITIONS_DIR/max12-cf50/phase0.json       its definition (relabel_patterns.py)
    DEFINITIONS_DIR/max12-cf50/replicates/       the seed replicates labeled with it

For each definition this fits the settings' random forest to the Phase 0
labels and predicts every feasible point of the parameter grid: the mean of
the trees, and their spread (95% interval / 3.92, an SD). It measures the
seed-replicate scatter by band of the settings' "replicates_band" column. The
page combines the two into the probability that one grown run reaches K (the
same rule as paroptim.reach_probability), so any K, reliability and build
offset can be tried in the browser without refitting.

Output (served next to index.html):
    data/NAME/index.json     parameters and levels, definitions, model checks,
                             replicate scatter, Phase 2 runs
    data/NAME/<def>.json     per grid point: prediction x 10 and tree SD x 50,
                             one byte each, base64; 255 = infeasible
"""

import argparse
import base64
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import paroptim  # noqa: E402
import parspace  # noqa: E402

PRED_SCALE, SD_SCALE = 10, 50   # one byte each: prediction to 0.1, SD to 0.02


def pooled_sd(groups):
    ss = sum(((g - g.mean()) ** 2).sum() for g in groups if len(g) > 1)
    dof = sum(len(g) - 1 for g in groups if len(g) > 1)
    return (float(np.sqrt(ss / dof)) if dof else None), dof


def replicate_scatter(st, phase0, repdir, target, edges):
    """Pooled SD among the replicate runs (Phase 0's own run left out: another build),
    by band of the band column, and 'all'."""
    rows_csv = os.path.join(repdir, 'replicates_rows.csv')
    files = sorted(glob.glob(os.path.join(repdir, 'replicates-labeled-*RS*.xlsx')))
    if not os.path.exists(rows_csv) or not files:
        return None
    rows = pd.read_csv(rows_csv)['orig_row'].values
    runs = []
    for f in files:
        r = paroptim.read_sheet(f)
        if len(r) != len(rows) or not np.allclose(r[st.parameters].values, phase0.loc[rows, st.parameters].values):
            sys.exit(f'{f} does not hold the replicate samples in order')
        runs.append(pd.DataFrame({'row': rows, 'value': r[target].values}))
    runs = pd.concat(runs)
    runs = runs[runs.value >= 0]
    col = st.get('replicates_band', 'pyramidal')
    band = pd.cut(phase0.loc[runs.row, col], edges, right=False)
    out = []
    for iv in band.cat.categories:
        sel = (band == iv).values
        sd, dof = pooled_sd([g.value.values for _, g in runs[sel].groupby('row')])
        if dof:
            out.append({'band': [float(iv.left), float(iv.right)], 'sd': sd, 'dof': dof})
    sd, dof = pooled_sd([g.value.values for _, g in runs.groupby('row')])
    return {'column': col, 'bands': out, 'all': sd, 'dof': dof, 'runs': len(runs), 'seeds': len(files)}


def definition_of(d):
    with open(os.path.join(d, 'phase0.json')) as f:
        return json.load(f)['definition']


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    ap.add_argument('definitions')
    ap.add_argument('--out', help='output folder (default: data/<settings name>)')
    ap.add_argument('--band-edges', type=float, nargs='+', default=[16, 48, 88, 129],
                    help='bands of the replicate scatter (default: 16 48 88 129, as for the Phase 1 decision)')
    a = ap.parse_args()

    st = paroptim.Settings(a.settings)
    P, T = st.parameters, st.target
    out = a.out or os.path.join(HERE, 'data', st.name)
    os.makedirs(out, exist_ok=True)

    levels = parspace.load_levels(st.file(st.s['parspace']))
    g = parspace.build_grid(levels, P)
    feas = paroptim.feasible(st, g).values
    n = len(g)
    # The page rebuilds the grid from the levels: the first parameter varies slowest.
    order_check = parspace.build_grid({p: levels[p] for p in P}, P)
    assert np.allclose(order_check[P].values, g[P].values)
    lv = {p: [float(x) for x in levels[p]] for p in P}
    idx = np.zeros(n, dtype=np.int64)
    for p in P:
        idx = idx * len(lv[p]) + np.searchsorted(lv[p], g[p].values)
    if not np.array_equal(idx, np.arange(n)):
        sys.exit('grid order is not row-major over the levels; the page could not decode it')

    defs = []
    for d in sorted(glob.glob(os.path.join(a.definitions, '*', 'phase0.xlsx'))):
        d = os.path.dirname(d)
        tag = os.path.basename(d)
        df = paroptim.read_sheet(os.path.join(d, 'phase0.xlsx'))
        ok = df[df[T] >= 0]
        X, y = ok[P], ok[T]
        rf = paroptim.fit(st, X, y)
        oob = rf.oob_prediction_
        Xtr, Xte, ytr, yte = paroptim.split(st, ok)
        rft = paroptim.fit(st, Xtr, ytr, oob=False)
        _, tlo, thi = paroptim.interval(rft, Xte)
        cover = float(((yte.values >= tlo) & (yte.values <= thi)).mean())
        pred, lo, hi = paroptim.interval(rf, g[P])
        sd = (hi - lo) / 3.92
        pb = np.clip(np.round(pred * PRED_SCALE), 0, 254).astype(np.uint8)
        sb = np.clip(np.round(sd * SD_SCALE), 0, 254).astype(np.uint8)
        pb[~feas] = 255
        sb[~feas] = 255
        with open(os.path.join(out, f'{tag}.json'), 'w') as f:
            json.dump({'pred': base64.b64encode(pb.tobytes()).decode(),
                       'sd': base64.b64encode(sb.tobytes()).decode()}, f)
        rep = replicate_scatter(st, df, os.path.join(d, 'replicates'), T, a.band_edges)
        D = definition_of(d)
        info = {'tag': tag, 'definition': D, 'samples': int(len(ok)), 'failed': int((df[T] < 0).sum()),
                'label': {'median': float(y.median()), 'min': float(y.min()), 'max': float(y.max())},
                'oob_r2': float(rf.oob_score_), 'oob_rmse': float(np.sqrt(((y - oob) ** 2).mean())),
                'test_coverage': cover, 'replicates': rep,
                'grid_max_pred': float(pred[feas].max())}
        defs.append(info)
        print(f'{tag}: {len(ok)} samples, median {y.median():g}, OOB R2 {rf.oob_score_:.3f}, '
              f'coverage {cover:.0%}, scatter {rep["all"] if rep else float("nan"):.2f}')

    # Phase 2 runs, to show beside the parameter sets that were grown.
    phase2 = []
    cd = st.get('confirm_dir')
    for res in sorted(glob.glob(st.file(os.path.join(cd or st.outdir(), 'confirm_K*', 'confirm_results.csv')))):
        r = pd.read_csv(res)
        k = float(re.search(r'confirm_K([\d.]+)', res).group(1))
        args = st.get('labeler_args', [])
        kv = dict(zip(args[::2], args[1::2]))
        for _, row in r.iterrows():
            phase2.append({'K': k, 'definition': {'max_size': int(kv.get('-PATTERNMAXSIZE', 8)),
                                                  'cue_fraction': float(kv.get('-CUEFRACTION', 1))},
                           'params': {p: float(row[p]) for p in P}, 'values': str(row['values']),
                           'folder': os.path.relpath(os.path.dirname(res), st.dir)})

    cost = st.get('requirement', {}).get('cost', [P[0]])
    with open(os.path.join(out, 'index.json'), 'w') as f:
        json.dump({'name': st.name, 'description': st.get('description', ''), 'target': T,
                   'parameters': P, 'levels': lv, 'grid_points': n, 'feasible_points': int(feas.sum()),
                   'feasibility': st.get('feasibility'), 'cost': cost,
                   'pred_scale': PRED_SCALE, 'sd_scale': SD_SCALE,
                   'requirement': st.get('requirement', {}), 'definitions': defs, 'phase2': phase2,
                   'settings_file': os.path.basename(st.path)}, f, indent=1)
    print(f'Wrote {out}: {len(defs)} definitions, {n} grid points ({int(feas.sum())} feasible).')


if __name__ == '__main__':
    main()
