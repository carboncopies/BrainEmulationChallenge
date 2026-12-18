#!/usr/bin/env python3
"""Build the data of the requirement explorer (index.html in this folder).

    build.py SETTINGS.json [DEFINITIONS_DIR] [--out data/NAME] [--standalone FILE.html]

Works for any paroptim settings file: any model, pathway and label. The page
takes its words (title, units, parameter names, definition controls) from the
settings' "explorer" block; without one it uses plain defaults (README.md).

SETTINGS.json is a paroptim settings file (parameters, parameter space,
feasibility, model, cost, replicates, Phase 2 folder).

DEFINITIONS_DIR (optional) holds one folder per definition of the label, as
NetmorphParOptim/relabel_definitions.sh writes them:

    DEFINITIONS_DIR/max12-cf50/phase0.xlsx       Phase 0 labeled with that definition
    DEFINITIONS_DIR/max12-cf50/phase0.json       its definition ({"definition": {...}})
    DEFINITIONS_DIR/max12-cf50/replicates/       the seed replicates labeled with it

Without it there is one definition: the settings' labeled sheets, with the
seed-replicate scatter of the settings' "replicates" table.

For each definition this fits the settings' random forest to the labels and
predicts every feasible point of the parameter grid: the mean of the trees and
their spread (95% interval / 3.92, an SD). With the seed-replicate scatter the
page turns these into the probability that one grown run reaches K (the rule
of paroptim.reach_probability), so any K, reliability and build offset can be
tried in the browser without refitting.

Output, served next to index.html:
    data/catalog.json        the datasets in data/ (this one added or replaced)
    data/NAME/index.json     parameters and levels, page words, definitions,
                             model checks, replicate scatter, Phase 2 runs
    data/NAME/<def>.bin.gz   per grid point: prediction, then tree SD, one
                             byte each (value = byte x pred_step or sd_step,
                             1/254 of the range), gzip; 255 = infeasible
--standalone FILE.html: also writes one HTML file with this dataset inside,
which opens from disk (double-click) without a server.
"""

import argparse
import base64
import glob
import gzip
import json
import math
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import paroptim  # noqa: E402
import parspace  # noqa: E402

Q_MAX = 254            # largest quantized value: 1/254 of the range, finer than the seed scatter
INFEASIBLE = 255


def nice_step(span, n=30):
    """A round step (1, 2 or 5 x 10^k) that cuts span into about n parts."""
    if span <= 0:
        return 1
    raw = span / n
    e = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 5, 10):
        if raw <= m * e:
            return m * e
    return 10 * e


def pooled_sd(groups):
    ss = sum(((g - g.mean()) ** 2).sum() for g in groups if len(g) > 1)
    dof = sum(len(g) - 1 for g in groups if len(g) > 1)
    return (float(np.sqrt(ss / dof)) if dof else None), dof


def scatter_from_runs(st, phase0, repdir, target, edges):
    """Pooled SD among replicate runs in repdir (replicates_rows.csv plus one
    replicates-labeled-*RS*.xlsx per seed; Phase 0's own run is left out: another
    build), by band of the settings' "replicates_band" column, and over all."""
    rows_csv = os.path.join(repdir, 'replicates_rows.csv')
    files = sorted(glob.glob(os.path.join(repdir, 'replicates-labeled-*RS*.xlsx')))
    if not os.path.exists(rows_csv) or not files:
        return None
    rows = pd.read_csv(rows_csv)['orig_row'].values
    runs = []
    for f in files:
        r = paroptim.add_derived(st, paroptim.read_sheet(f))
        if len(r) != len(rows) or not np.allclose(r[st.parameters].values, phase0.loc[rows, st.parameters].values):
            sys.exit(f'{f} does not hold the replicate samples in order')
        runs.append(pd.DataFrame({'row': rows, 'value': r[target].values}))
    runs = pd.concat(runs)
    runs = runs[runs.value >= 0]
    col = st.get('replicates_band', 'pyramidal')
    out = []
    if edges and col in phase0.columns:
        band = pd.cut(phase0.loc[runs.row, col], edges, right=False)
        for iv in band.cat.categories:
            sel = (band == iv).values
            sd, dof = pooled_sd([g.value.values for _, g in runs[sel].groupby('row')])
            if dof:
                out.append({'band': [float(iv.left), float(iv.right)], 'sd': sd, 'dof': dof})
    sd, dof = pooled_sd([g.value.values for _, g in runs.groupby('row')])
    return {'column': col, 'bands': out, 'all': sd, 'dof': dof, 'runs': len(runs), 'seeds': len(files)}


def scatter_from_table(st):
    """The settings' seed-replicate table (seed_replicates.py analyze) in the page's form."""
    s = paroptim.replicate_stats(st)
    if s is None:
        return None
    bands = []
    for _, r in s.iterrows():
        e = paroptim._band_edges(r.band)
        if e:
            bands.append({'band': list(e), 'sd': float(r.pooled_sd), 'dof': int(r.runs - r.samples)})
    allrow = s[s.band == 'all']
    a = allrow.iloc[0] if len(allrow) else None
    return {'column': st.get('replicates_band', 'pyramidal'), 'bands': bands,
            'all': float(a.pooled_sd) if a is not None else float(s.pooled_sd.max()),
            'dof': int(a.runs - a.samples) if a is not None else None,
            'runs': int(a.runs) if a is not None else None, 'seeds': None}


# --- Words of the page ------------------------------------------------------------

def describe_recall(D):
    """Plain words for a recall_patterns definition (gen_autonm_labels.py -PATTERN...)."""
    mn, mx, cue, cf = D['min_size'], D['max_size'], D['cue_size'], D['cue_fraction']
    size = f'{mn}' if mn == mx else f'{mn} to {mx}'
    share = (f', so a pattern of {mx} can share up to {mx - mn} cells with others' if mx > mn
             else ', so patterns are disjoint')
    tries = len(D.get('search_seeds') or []) or 20
    return (f'A pattern is {size} pyramidal cells. A cue (any {cue} of its cells) recalls it when activity '
            f'spreads through usable Pyr-Pyr pairs until {D["recall_size"]} of its cells fire; a cell fires '
            f'when {cue} or more of its inputs fire. The pattern counts when at least {round(cf * 100)}% of '
            f'its cues recall it. Every pattern keeps {mn} cells that belong to no other pattern{share}. '
            f'The count is the most such patterns a greedy search finds in {tries} tries.')


DESCRIBERS = {'recall_patterns': describe_recall}


def describe(D, ex, target):
    if not D:
        return ex.get('label_text', f'The label is {target}, as the labeler wrote it.')
    f = DESCRIBERS.get(ex.get('describer', target))
    if f:
        return f(D)
    keep = {k: v for k, v in D.items() if not isinstance(v, (list, dict))}
    return f'{target} with ' + ', '.join(f'{k} = {v}' for k, v in keep.items()) + '.'


def labeler_command(st, ex, D):
    """The labeler flags that produce definition D, from the settings' labeler_args
    with the flags of explorer.labeler_flags set to D's values."""
    args = list(st.get('labeler_args', []))
    flags = ex.get('labeler_flags', {})
    kv = dict(zip(args[::2], args[1::2]))
    for flag, key in flags.items():
        if key in D:
            kv[flag] = str(D[key])
    name = os.path.basename(st.get('labeler', 'the labeler'))
    return f'{name} ... ' + ' '.join(f'{k} {v}' for k, v in kv.items())


def definition_of_run(st, ex, defs):
    """The tag of the definition the settings' labeler_args produce (Phase 2 runs used it)."""
    if len(defs) == 1:
        return defs[0]['tag']
    args = st.get('labeler_args', [])
    kv = dict(zip(args[::2], args[1::2]))
    want = {key: float(kv[flag]) for flag, key in ex.get('labeler_flags', {}).items() if flag in kv}
    for d in defs:
        D = d['definition']
        if want and all(k in D and abs(float(D[k]) - v) < 1e-9 for k, v in want.items()):
            return d['tag']
    return None


def page_words(st, ex, P, labels, integer, top):
    """The explorer block with defaults filled in. See README.md for each key."""
    T = st.target
    req = st.get('requirement', {})
    cost = req.get('cost', [P[0]])
    span = float(max(top, max(labels)))
    w = dict(ex)
    w.setdefault('title', f'{st.name} requirement explorer')
    w.setdefault('subtitle', st.get('description', ''))
    w.setdefault('unit', [T, T])
    w.setdefault('k_label', f'Required {T} (K)')
    w.setdefault('goal', 'a grown network reaches {k} {unit}')
    step = w.get('k_step') or (1 if integer and span <= 40 else nice_step(span))
    w['k_step'] = step
    w.setdefault('k_max', float(math.ceil(span * 1.1 / step) * step))
    w.setdefault('k_default', req.get('K', step * round(np.median(labels) / step) or step))
    w.setdefault('names', {})
    w.setdefault('cost_options', [cost] + ([cost[::-1]] if len(cost) > 1 else []))
    w.setdefault('axes', [])
    w.setdefault('default_definition', {})
    w.setdefault('fixed_text', '')
    w.setdefault('offset_hint', 'For a Netmorph or NES build that grows differently from the one the samples came from.')
    w.setdefault('search', w['subtitle'])
    w['reliability_default'] = str(req.get('reliability', 0.9))
    w['integer'] = integer
    return w


# --- Main ---------------------------------------------------------------------------

def quantize(x, step):
    return np.clip(np.round(x / step), 0, Q_MAX).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    ap.add_argument('definitions', nargs='?', help='folder with one subfolder per label definition (optional)')
    ap.add_argument('--out', help='output folder (default: data/<settings name>)')
    ap.add_argument('--band-edges', type=float, nargs='+',
                    help='bands of the replicate scatter (default: the settings\' "replicates_band_edges")')
    ap.add_argument('--standalone', help='also write one HTML file with this dataset inside')
    a = ap.parse_args()

    st = paroptim.Settings(a.settings)
    P, T = st.parameters, st.target
    ex = st.get('explorer', {})
    out = a.out or os.path.join(HERE, 'data', st.name)
    os.makedirs(out, exist_ok=True)
    for old in glob.glob(os.path.join(out, '*.bin.gz')) + glob.glob(os.path.join(out, '*.json')):
        os.remove(old)
    edges = a.band_edges or st.get('replicates_band_edges')

    levels = parspace.load_levels(st.file(st.s['parspace']))
    g = parspace.build_grid(levels, P)
    feas = paroptim.feasible(st, g).values
    n = len(g)
    # The page rebuilds the grid from the levels: the first parameter varies slowest.
    lv = {p: [float(x) for x in levels[p]] for p in P}
    idx = np.zeros(n, dtype=np.int64)
    for p in P:
        idx = idx * len(lv[p]) + np.searchsorted(lv[p], g[p].values)
    if not np.array_equal(idx, np.arange(n)):
        sys.exit('grid order is not row-major over the levels; the page could not decode it')

    # The definitions: folders, or the settings' own labeled sheets
    sources = []
    if a.definitions:
        for f in sorted(glob.glob(os.path.join(a.definitions, '*', 'phase0.xlsx'))):
            d = os.path.dirname(f)
            with open(os.path.join(d, 'phase0.json')) as fh:
                D = json.load(fh).get('definition', {})
            sources.append((os.path.basename(d), D, paroptim.add_derived(st, paroptim.read_sheet(f)), os.path.join(d, 'replicates')))
        if not sources:
            sys.exit(f'{a.definitions}: no */phase0.xlsx')
    else:
        ok, failed = paroptim.load_labeled(st)
        sources.append(('default', ex.get('definition', {}), pd.concat([ok, failed], ignore_index=True), None))

    fits, all_labels = [], []
    for tag, D, df, repdir in sources:
        df = df.reset_index(drop=True)
        ok = df[df[T] >= st.get('failed_below', 0)]
        X, y = ok[P], ok[T]
        all_labels += list(y.values)
        rf = paroptim.fit(st, X, y)
        oob = rf.oob_prediction_
        Xtr, Xte, ytr, yte = paroptim.split(st, ok)
        rft = paroptim.fit(st, Xtr, ytr, oob=False)
        _, tlo, thi = paroptim.interval(rft, Xte)
        cover = float(((yte.values >= tlo) & (yte.values <= thi)).mean())
        pred, lo, hi = paroptim.interval(rf, g[P])
        rep = scatter_from_runs(st, df, repdir, T, edges) if repdir else scatter_from_table(st)
        fits.append(dict(tag=tag, D=D, ok=ok, y=y, df=df, rf=rf, oob=oob, cover=cover,
                         pred=pred, sd=(hi - lo) / 3.92, rep=rep))

    top = max(float(f['pred'][feas].max()) for f in fits)
    pred_step = max(top, 1e-9) / Q_MAX
    sd_step = max(max(float(f['sd'][feas].max()) for f in fits), 1e-9) / Q_MAX
    integer = paroptim.is_integer_label(all_labels)
    words = page_words(st, ex, P, all_labels, integer, top)

    defs = []
    for f in fits:
        pq, sq = quantize(f['pred'], pred_step), quantize(f['sd'], sd_step)
        pq[~feas] = INFEASIBLE
        sq[~feas] = INFEASIBLE
        with open(os.path.join(out, f'{f["tag"]}.bin.gz'), 'wb') as fh:
            fh.write(gzip.compress(pq.tobytes() + sq.tobytes(), 9, mtime=0))
        y, rep = f['y'], f['rep']
        info = {'tag': f['tag'], 'definition': f['D'], 'text': describe(f['D'], words, T),
                'command': labeler_command(st, words, f['D']),
                'samples': int(len(f['ok'])), 'failed': int(len(f['df']) - len(f['ok'])),
                'label': {'median': float(y.median()), 'min': float(y.min()), 'max': float(y.max())},
                'oob_r2': float(f['rf'].oob_score_), 'oob_rmse': float(np.sqrt(((y - f['oob']) ** 2).mean())),
                'test_coverage': f['cover'], 'replicates': rep,
                'grid_max_pred': float(f['pred'][feas].max())}
        defs.append(info)
        print(f'{f["tag"]}: {len(f["ok"])} samples, median {y.median():g}, OOB R2 {info["oob_r2"]:.3f}, '
              f'coverage {f["cover"]:.0%}, scatter {rep["all"] if rep else float("nan"):.3g}')

    # Phase 2 runs, shown beside the parameter sets that were grown
    phase2 = []
    run_tag = definition_of_run(st, words, defs)
    cd = st.get('confirm_dir')
    for res in sorted(glob.glob(st.file(os.path.join(cd or st.outdir(), 'confirm_K*', 'confirm_results.csv')))):
        r = pd.read_csv(res)
        k = float(re.search(r'confirm_K([\d.]+)', res).group(1))
        for _, row in r.iterrows():
            phase2.append({'K': k, 'tag': run_tag, 'params': {p: float(row[p]) for p in P},
                           'values': str(row['values']), 'folder': os.path.relpath(os.path.dirname(res), st.dir)})

    index = {'name': st.name, 'description': st.get('description', ''), 'target': T,
             'parameters': P, 'levels': lv, 'grid_points': n, 'feasible_points': int(feas.sum()),
             'feasibility': st.get('feasibility'), 'trees': st.model['n_estimators'],
             'pred_step': pred_step, 'sd_step': sd_step, 'infeasible': INFEASIBLE,
             'explorer': words, 'requirement': st.get('requirement', {}), 'definitions': defs,
             'phase2': phase2, 'settings_file': os.path.relpath(st.path, os.path.join(HERE, '..', '..', '..', '..'))}
    with open(os.path.join(out, 'index.json'), 'w') as fh:
        json.dump(index, fh, indent=1)

    # The catalog of datasets in the data folder
    cat_path = os.path.join(os.path.dirname(os.path.abspath(out)), 'catalog.json')
    cat = []
    if os.path.exists(cat_path):
        with open(cat_path) as fh:
            cat = [c for c in json.load(fh) if c['name'] != st.name]
    cat.append({'name': st.name, 'title': words['title'], 'folder': os.path.basename(os.path.abspath(out))})
    cat.sort(key=lambda c: c['title'])
    with open(cat_path, 'w') as fh:
        json.dump(cat, fh, indent=1)
    size = sum(os.path.getsize(p) for p in glob.glob(os.path.join(out, '*')))
    print(f'Wrote {out} ({size / 1e6:.1f} MB): {len(defs)} definition(s), {n} grid points '
          f'({int(feas.sum())} feasible); catalog {cat_path} has {len(cat)} dataset(s).')

    if a.standalone:
        with open(os.path.join(HERE, 'index.html')) as fh:
            html = fh.read()
        bins = {}
        for d in defs:
            with open(os.path.join(out, f'{d["tag"]}.bin.gz'), 'rb') as fh:
                bins[d['tag']] = base64.b64encode(fh.read()).decode()
        emb = {'catalog': [{'name': st.name, 'title': words['title'], 'folder': st.name}],
               'index': index, 'bins': bins}
        js = json.dumps(emb, separators=(',', ':')).replace('</', '<\\/')
        marker = '<!--EMBED-->'
        if marker not in html:
            sys.exit(f'index.html has no {marker} marker')
        html = html.replace(marker, f'<script>window.EXPLORER_EMBED = {js};</script>', 1)
        with open(a.standalone, 'w') as fh:
            fh.write(html)
        print(f'Wrote {a.standalone} ({os.path.getsize(a.standalone) / 1e6:.1f} MB): opens from disk, no server needed.')


if __name__ == '__main__':
    main()
