#!/usr/bin/env python3
"""Recommend parameter sets: the cheapest that meet the requirement with margin.

A parameter set "meets" threshold K when the probability that one grown run
reaches K is at least the requirement's reliability (default 0.9). That
probability (paroptim.reach_probability) combines the trees' spread with the
seed-replicate scatter for that network size, so it allows for simulation
noise, which the trees' interval alone leaves out (Phase 2, 2026-12-18: the one
set that missed K had a lower bound at K but a prediction of only 4.2).

Replaces the DiCE step of Marianna Gabrielyan's Phase2_Optim and
Generate_DiCE_Counterfactuals notebooks. Her ConservativeModel asked DiCE for
parameter sets whose lower bound (the 2.5th percentile of the trees'
predictions) lies in the desired range. Here the grid is small enough to
predict everywhere, so every feasible grid point is checked and the ones that
meet each threshold are ranked by cost. "Good" depends on both: how much is
needed (each threshold K in the requirement) and what it costs (smaller
networks are cheaper to grow and simulate).

Reads the "requirement" block of the settings file:

  "requirement": {
    "thresholds": [2, 3, 4, 5, 6, 8, 10],   label values to reach
    "cost": "pyramidal",                    column, or list of columns, to minimise in that order
    "top": 10,                              parameter sets listed per threshold (default 10)
    "reliability": 0.9,                     required probability that a run reaches K
    "build_offset": 0                       added to predictions, e.g. when the model's
                                            samples came from another build
  }

The model is fitted to all labeled samples. Writes to <outdir>/recommend/:

  cheapest.csv        per threshold: the lowest cost at which the lower bound reaches it,
                      and how many feasible grid points reach it at that cost
  recommended.csv     per threshold: the top parameter sets (lowest cost first, then
                      the highest lower bound), with prediction and interval
  for_simulation.xlsx the same parameter sets, deduplicated, to grow and check

With --dice N, also asks DiCE (pip install dice-ml) for counterfactuals of N
labeled samples that miss the smallest threshold: the nearest parameter changes
that reach it. Those are written to dice_counterfactuals.csv.

Usage: recommend.py SETTINGS.json [--dice N]
"""

import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paroptim  # noqa: E402


class ConservativeModel:
    """Predicts the lower bound of the trees' 95% interval (Marianna's wrapper for DiCE)."""

    def __init__(self, rf):
        self.rf = rf

    def predict(self, X):
        return np.percentile(paroptim.tree_predictions(self.rf, X), 2.5, axis=1)


def dice(st, rf, ok, k, n, levels):
    import dice_ml
    P, T = st.parameters, st.target
    d = dice_ml.Data(dataframe=ok[P + [T]], continuous_features=P, outcome_name=T)
    m = dice_ml.Model(model=ConservativeModel(rf), backend='sklearn', model_type='regressor')
    exp = dice_ml.Dice(d, m, method='random')
    queries = ok[ok[T] < k].sort_values(T, ascending=False).head(n)[P]
    rows = []
    for i, q in queries.iterrows():
        r = exp.generate_counterfactuals(q.to_frame().T, total_CFs=5, desired_range=[float(k), float(ok[T].max() * 2)],
                                         permitted_range={p: [float(levels[p].min()), float(levels[p].max())] for p in P},
                                         random_seed=1)
        cf = r.cf_examples_list[0].final_cfs_df
        if cf is None:
            continue
        for _, c in cf.iterrows():
            rows.append({'query_row': i, **{f'query_{p}': q[p] for p in P}, 'query_label': ok.loc[i, T],
                         **{p: c[p] for p in P}, 'lower_bound': c[T]})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    ap.add_argument('--dice', type=int, default=0, metavar='N')
    a = ap.parse_args()
    st = paroptim.Settings(a.settings)
    P, T = st.parameters, st.target
    req = st.get('requirement')
    if not req or not req.get('thresholds'):
        sys.exit(f'{a.settings} has no "requirement" with "thresholds".')
    cost = [req['cost']] if isinstance(req.get('cost'), str) else list(req.get('cost', []))
    top = req.get('top', 10)
    out = lambda f: os.path.join(st.outdir('recommend'), f)

    ok, _ = paroptim.load_labeled(st)
    rf = paroptim.fit(st, ok[P], ok[T], oob=False)
    g = paroptim.grid(st, ok)
    g = g[g.feasible].reset_index(drop=True)
    g['pred'], g['lo'], g['hi'] = paroptim.interval(rf, g[P])
    g['noise_sd'] = paroptim.noise_sd(st, g)
    rel, offset = paroptim.reliability(st)
    integer = paroptim.is_integer_label(ok[T])
    print(f'Reliability {rel:g}, build offset {offset:g}, '
          f'seed scatter {"by band" if g.noise_sd.nunique() > 1 else "%.3g" % g.noise_sd.iloc[0]}, '
          f'{"integer" if integer else "continuous"} label')

    cheapest, rec = [], []
    for k in req['thresholds']:
        g['p_reach'] = paroptim.reach_probability(g.pred, g.lo, g.hi, g.noise_sd, k, integer, offset)
        meet = g[g.p_reach >= rel]
        if meet.empty:
            cheapest.append({'threshold': k, 'grid_points_meeting': 0})
            continue
        best = meet.sort_values(cost + ['p_reach'], ascending=[True] * len(cost) + [False])
        c0 = best.iloc[0]
        at_cost = meet[(meet[cost] == c0[cost]).all(axis=1)]
        cheapest.append({'threshold': k, 'grid_points_meeting': len(meet),
                         **{f'min_{c}': c0[c] for c in cost}, 'points_at_min_cost': len(at_cost),
                         'best_p_reach_at_min_cost': float(at_cost.p_reach.max())})
        rec.append(best.head(top).assign(threshold=k))
    cheapest = pd.DataFrame(cheapest)
    cheapest.to_csv(out('cheapest.csv'), index=False)
    print(cheapest.to_string(index=False))
    if rec:
        rec = pd.concat(rec, ignore_index=True)[['threshold'] + P + ['pred', 'lo', 'hi', 'noise_sd', 'p_reach']]
        rec.to_csv(out('recommended.csv'), index=False)
        sim = rec.drop_duplicates(subset=P)[P]
        path = out('for_simulation.xlsx')
        if os.path.exists(path):
            os.remove(path)  # a result of this script, not a sample sheet: replaced on every run
        sim.to_excel(path, index=False)
        print(f'{len(rec)} recommendations, {len(sim)} distinct parameter sets. Output in {st.outdir("recommend")}')
    if a.dice:
        import parspace
        levels = parspace.load_levels(st.file(st.s['parspace']))
        cf = dice(st, rf, ok, min(req['thresholds']), a.dice, levels)
        cf.to_csv(out('dice_counterfactuals.csv'), index=False)
        print(f'{len(cf)} DiCE counterfactuals written.')


if __name__ == '__main__':
    main()
