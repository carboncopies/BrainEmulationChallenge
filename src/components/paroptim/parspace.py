"""Parameter-space definition shared by Phase 0 (sampling) and Phases 1-2 (prediction grid).

Why this exists: the prediction grid in Phase 1/2 must cover the same parameter
levels as the Phase 0 samples the model was trained on. A random forest cannot
extrapolate. If the grid ranges are typed in by hand (np.arange(...)) and they do
not match the samples, every grid point outside the sampled range gets a
meaningless prediction, and the samples picked for the next round are wrong.

So: Phase 0 writes the parameter space once, to <samples>_parspace.json
(save_parspace). Phase 1/2 build the grid from that file (load_levels,
build_grid), or from the levels found in the samples (levels_from_samples) when
there is no file, and always run check_in_range before predicting.
"""

import json

import numpy as np
import pandas as pd

_DECIMALS = 10  # rounding for float levels, so 0.1 + 0.2 is stored as 0.3


def _clean(x):
    """Round a level and return an int if it is integral, else a float."""
    x = round(float(x), _DECIMALS)
    return int(x) if x == int(x) else x


def save_parspace(path, columns, l_bounds, u_bounds, increments):
    """Write the parameter space used for Latin hypercube sampling to a JSON file.

    Uses the Phase 0 convention: u_bounds is one increment ABOVE the largest
    level (the sampled value is replaced by the lower edge of its bin).
    For each column the file holds min, max (largest level actually used),
    step and the explicit list of levels.
    """
    if not (len(columns) == len(l_bounds) == len(u_bounds) == len(increments)):
        raise ValueError('columns, l_bounds, u_bounds and increments must have the same length')
    space = {}
    for col, lb, ub, inc in zip(columns, l_bounds, u_bounds, increments):
        n = int(round((ub - lb) / inc))  # number of bins = number of levels
        if n < 1:
            raise ValueError(f'{col}: no levels between {lb} and {ub} with step {inc}')
        levels = [_clean(lb + k * inc) for k in range(n)]
        space[col] = {
            'min': levels[0],
            'max': levels[-1],
            'step': _clean(inc),
            'levels': levels,
        }
    with open(path, 'w') as f:
        json.dump({'columns': list(columns), 'parameters': space}, f, indent=2)
        f.write('\n')
    return space


def load_levels(path):
    """Read a *_parspace.json file. Returns {column: np.array of levels}, in file order."""
    with open(path) as f:
        data = json.load(f)
    return {col: np.array(data['parameters'][col]['levels']) for col in data['columns']}


def levels_from_samples(df, columns):
    """Fallback when there is no *_parspace.json: the sorted unique values of each column.

    Only use this if the samples contain every level you want in the grid.
    """
    return {col: np.unique(df[col].dropna().to_numpy()) for col in columns}


def build_grid(levels, columns=None):
    """Full Cartesian product of the levels, as a DataFrame with columns in the given order.

    columns defaults to all keys of levels. A subset may be given (e.g. without
    'interneuron').
    """
    if columns is None:
        columns = list(levels.keys())
    columns = list(columns)
    missing = [c for c in columns if c not in levels]
    if missing:
        raise KeyError(f'No levels for column(s): {missing}')
    mesh = np.meshgrid(*[np.asarray(levels[c]) for c in columns], indexing='ij')
    return pd.DataFrame({c: m.ravel() for c, m in zip(columns, mesh)})


def check_in_range(grid, samples, columns):
    """Raise ValueError if any grid column goes outside the min..max of the samples.

    The samples should be the data the model is trained on. Prints a one-line
    summary if every column is inside the sampled range.
    """
    bad = []
    for col in columns:
        if col not in samples.columns:
            bad.append(f"  {col}: not a column of the samples")
            continue
        gmin, gmax = float(grid[col].min()), float(grid[col].max())
        smin, smax = float(samples[col].min()), float(samples[col].max())
        tol = 1e-9 * max(1.0, abs(smin), abs(smax))  # float noise such as 0.9999999999999999
        if gmin < smin - tol or gmax > smax + tol:
            bad.append(f"  {col}: grid {gmin:g}..{gmax:g}, samples {smin:g}..{smax:g}")
    if bad:
        raise ValueError(
            'Prediction grid goes outside the range of the training samples '
            '(predictions there would be extrapolation):\n' + '\n'.join(bad)
            + '\nBuild the grid from the same parameter-space definition as the samples.'
        )
    print(f'Grid range check OK: {len(columns)} columns, {len(grid):,} grid points, '
          f'all within the range of {len(samples):,} samples.')
