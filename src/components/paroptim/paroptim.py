"""Shared code for the Netmorph parameter-optimization scripts.

The process (see README.md): sample the parameter space (sample.py), label the
samples by growing them (the example's gen_autonm_labels.py), fit a random
forest and check whether it is good enough (analyze.py), select more samples if
not (select_samples.py), explain the model (explain.py), and find the cheapest
parameter sets that meet the requirement (recommend.py).

Every script takes one settings file, a JSON file kept next to the example's
data, which holds everything that differs between examples and pathways:
parameters, parameter space, labeled files, label (target), feasibility rule,
model settings, selection bins, and the requirement. Paths in it are relative
to the settings file. See README.md for the keys.
"""

import json
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

import parspace

DEFAULT_MODEL = {'n_estimators': 100, 'random_state': 42, 'test_size': 0.2, 'split_seed': 27}


class Settings:
    """An example's settings file. Paths are resolved relative to the file."""

    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.dir = os.path.dirname(self.path)
        with open(self.path) as f:
            self.s = json.load(f)
        for key in ('parameters', 'target', 'labeled', 'parspace'):
            if key not in self.s:
                raise KeyError(f'{path}: missing "{key}"')

    def get(self, key, default=None):
        return self.s.get(key, default)

    def file(self, rel):
        return rel if os.path.isabs(rel) else os.path.join(self.dir, rel)

    @property
    def name(self):
        return self.s.get('name', os.path.splitext(os.path.basename(self.path))[0])

    @property
    def parameters(self):
        return list(self.s['parameters'])

    @property
    def target(self):
        return self.s['target']

    @property
    def model(self):
        return {**DEFAULT_MODEL, **self.s.get('model', {})}

    def outdir(self, sub=''):
        d = self.file(os.path.join(self.s.get('outdir', 'results_' + self.name.replace(' ', '_')), sub))
        os.makedirs(d, exist_ok=True)
        return d


def read_sheet(path):
    df = pd.read_excel(path)
    df.columns = [str(c).strip() for c in df.columns]  # 'dm.weight ' must not become a new column
    return df


def load_labeled(st: Settings):
    """All labeled sheets of the settings, concatenated, with a 'source' column.
    Returns (completed, failed): failed samples have a label below 'failed_below'
    (default 0: the labeler writes -1 for a sample that failed)."""
    frames = []
    for rel in st.s['labeled']:
        df = read_sheet(st.file(rel))
        missing = [c for c in st.parameters + [st.target] if c not in df.columns]
        if missing:
            raise KeyError(f'{rel}: no column(s) {missing}')
        frames.append(df.assign(source=os.path.basename(rel)))
    df = pd.concat(frames, ignore_index=True)
    failed = df[df[st.target] < st.get('failed_below', 0)]
    ok = df[df[st.target] >= st.get('failed_below', 0)]
    f = st.get('filter', {})
    if f.get('min') is not None:
        ok = ok[ok[st.target] >= f['min']]
    if f.get('max') is not None:
        ok = ok[ok[st.target] <= f['max']]
    return ok.reset_index(drop=True), failed.reset_index(drop=True)


def split(st: Settings, ok):
    m = st.model
    return train_test_split(ok[st.parameters], ok[st.target], test_size=m['test_size'], random_state=m['split_seed'])


def fit(st: Settings, X, y, oob=True):
    m = st.model
    rf = RandomForestRegressor(n_estimators=m['n_estimators'], bootstrap=True, oob_score=oob,
                               random_state=m['random_state'], n_jobs=-1)
    return rf.fit(X, y)


def tree_predictions(rf, X, chunk=50000):
    """Predictions of every tree, shape (len(X), trees), in chunks to bound memory."""
    Xa = X.to_numpy() if hasattr(X, 'to_numpy') else np.asarray(X)
    out = []
    for i in range(0, len(Xa), chunk):
        out.append(np.stack([t.predict(Xa[i:i + chunk]) for t in rf.estimators_], axis=1))
    return np.concatenate(out)


def interval(rf, X, lo=2.5, hi=97.5):
    """Mean prediction and the 2.5th/97.5th percentiles of the trees (the model's 95% interval).
    This spread is the model's uncertainty only, not the simulation noise."""
    T = tree_predictions(rf, X)
    return T.mean(axis=1), np.percentile(T, lo, axis=1), np.percentile(T, hi, axis=1)


def grid(st: Settings, samples):
    """Full grid of the Phase 0 parameter space, range-checked against the samples,
    with a 'feasible' column from the settings' feasibility rule."""
    levels = parspace.load_levels(st.file(st.s['parspace']))
    g = parspace.build_grid(levels, st.parameters)
    parspace.check_in_range(g, samples, st.parameters)
    g['feasible'] = feasible(st, g)
    return g


def feasible(st: Settings, df):
    """True where the settings' feasibility expression holds (pandas eval syntax;
    parameter names with dots in backticks), or everywhere if there is none."""
    rule = st.get('feasibility')
    if not rule:
        return pd.Series(True, index=df.index)
    return df.eval(rule['expression']).astype(bool)


def check_feasibility_rule(st: Settings, ok, failed):
    """How well the rule separates the samples that grew from those that failed."""
    if not st.get('feasibility'):
        return None
    return {'rule': st.get('feasibility')['expression'],
            'failed_samples': len(failed),
            'failed_ruled_out': int((~feasible(st, failed)).sum()) if len(failed) else 0,
            'completed_ruled_out': int((~feasible(st, ok)).sum())}


def key(df, cols, decimals=6):
    """One string per row of rounded parameter values, to compare parameter sets."""
    return df[cols].astype(float).round(decimals).astype(str).agg('|'.join, axis=1)


def drop_known(candidates, known, cols):
    """Candidates whose parameter set is not among the known ones (an anti-join)."""
    return candidates[~key(candidates, cols).isin(set(key(known, cols)))]


def write_new(df, path):
    """Write a spreadsheet, refusing to overwrite."""
    with open(path, 'xb') as f:
        df.to_excel(f, index=False)
