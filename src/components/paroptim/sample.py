#!/usr/bin/env python3
"""Phase 0: Latin hypercube samples of an example's parameter space.

Reads the "sampling" block of the settings file:

  "sampling": {
    "columns":    ["days", "pyramidal", ...],   names as the labeler expects them
    "l_bounds":   [20, 16, ...],                lowest level
    "u_bounds":   [26, 136, ...],               one increment ABOVE the highest level
    "increments": [1, 8, ...],
    "n": 700, "seed": 2727,
    "output": "ParameterSpace_700_samples.xlsx"
  }

Each sampled value is replaced by the lowest level of its bin, as in Marianna
Gabrielyan's Phase0_Netmorph_ParSpace.py (which this reproduces exactly). Writes
the samples and, next to them, <samples>_parspace.json with the levels of every
parameter: all later steps build their prediction grid from that file. Never
overwrites.

Usage: sample.py SETTINGS.json
"""

import argparse
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import qmc

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paroptim  # noqa: E402
import parspace  # noqa: E402


def lhs(columns, l_bounds, u_bounds, increments, n, seed):
    l, u, inc = (np.asarray(v, float) for v in (l_bounds, u_bounds, increments))
    x = qmc.scale(qmc.LatinHypercube(d=len(columns), rng=seed).random(n=n), l, u)
    # Lowest level of the bin each value falls in. The same arithmetic as the
    # original: levels are built by adding the increment step by step.
    out = np.empty_like(x)
    for j in range(len(columns)):
        nbins = int(round((u[j] - l[j]) / inc[j]))
        edges = [l[j]]
        for _ in range(nbins):
            edges.append(edges[-1] + inc[j])
        idx = np.clip(np.searchsorted(edges, x[:, j], side='right') - 1, 0, nbins - 1)
        out[:, j] = np.asarray(edges)[idx]
    df = pd.DataFrame(out, columns=columns)
    for j, c in enumerate(columns):
        if float(inc[j]).is_integer() and float(l[j]).is_integer():
            df[c] = df[c].astype(int)
    return df


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    a = ap.parse_args()
    st = paroptim.Settings(a.settings)
    s = st.get('sampling')
    if not s:
        sys.exit(f'{a.settings} has no "sampling" block.')
    df = lhs(s['columns'], s['l_bounds'], s['u_bounds'], s['increments'], s['n'], s['seed'])
    out = st.file(s['output'])
    paroptim.write_new(df, out)
    ps = os.path.splitext(out)[0] + '_parspace.json'
    if os.path.exists(ps):
        sys.exit(f'{ps} exists: not overwriting it.')
    parspace.save_parspace(ps, s['columns'], s['l_bounds'], s['u_bounds'], s['increments'])
    print(f'Wrote {out} ({len(df)} samples) and {ps}')
    print(df.describe().loc[['min', 'max']].to_string())


if __name__ == '__main__':
    main()
