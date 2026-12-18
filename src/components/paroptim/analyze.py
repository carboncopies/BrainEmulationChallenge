#!/usr/bin/env python3
"""Fit the random forest to the labeled samples and check whether it is good enough.

The steps of Marianna Gabrielyan's Phase1_Optim / Phase2_Optim notebooks that
come before sample selection, plus the checks of "Is the model good enough?" in
the process document. Writes to <outdir>/analyze/:

  fig1_target.png              distribution of the label, failed samples counted
  fig2_correlation.png         rank correlation of parameters and label
  fig3_predicted_vs_simulated  out-of-bag (training) and test predictions, with the
                               95% interval of the trees
  fig4_learning_curve.png      test error against the number of training samples
  fig5_grid_vs_simulated.png   predictions on the full grid against the simulated
                               label (extrapolation check)
  error_by_band.csv            model error per band of predicted values
  checks.md                    the good-enough checks, met or not
  summary.json                 all numbers

The seed-replicate check uses <replicates>/replicate_stats_<tag>.csv (or
replicate_stats.csv) from seed_replicates.py analyze --tag <tag>, when the
settings name a "replicates" directory. The tag is the setting "replicates_tag"
with {target} replaced by the label (default: "{target}").

Usage: analyze.py SETTINGS.json
"""

import argparse
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.ensemble import RandomForestRegressor  # noqa: E402
from sklearn.metrics import r2_score  # noqa: E402
from sklearn.model_selection import ShuffleSplit  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paroptim  # noqa: E402

DEFAULT_CHECKS = {'oob_r2_min': 0.8, 'coverage_target': 0.95, 'coverage_slack': 0.02,
                  'rel_err_tolerance': 0.35, 'learning_curve_flat': 0.05, 'replicate_ratio_max': 1.5}


def learning_curve(st, ok, sizes, splits=10):
    """Test RMSE and median relative error against training-set size, mean and sd over random 80/20 splits."""
    P, T, m = st.parameters, st.target, st.model
    cv = ShuffleSplit(n_splits=splits, test_size=0.2, random_state=0)
    rows = []
    for n in sizes:
        rmse, rel = [], []
        for tr, te in cv.split(ok):
            tr = tr[:n]
            rf = RandomForestRegressor(n_estimators=m['n_estimators'], random_state=m['random_state'], n_jobs=-1)
            rf.fit(ok.loc[tr, P], ok.loc[tr, T])
            p, y = rf.predict(ok.loc[te, P]), ok.loc[te, T].to_numpy()
            rmse.append(np.sqrt(np.mean((p - y) ** 2)))
            rel.append(np.median(np.abs(p - y) / np.maximum(np.abs(y), 1)))
        rows.append({'n': int(n), 'rmse': float(np.mean(rmse)), 'rmse_sd': float(np.std(rmse)),
                     'median_rel_err': float(np.mean(rel)), 'median_rel_err_sd': float(np.std(rel))})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    a = ap.parse_args()
    st = paroptim.Settings(a.settings)
    P, T = st.parameters, st.target
    out = lambda f: os.path.join(st.outdir('analyze'), f)
    C = {**DEFAULT_CHECKS, **st.get('checks', {})}
    ok, failed = paroptim.load_labeled(st)
    S = {'settings': os.path.basename(st.path), 'labeled': st.s['labeled'], 'target': T,
         'completed': len(ok), 'failed': len(failed),
         'target_quantiles': {str(q): float(ok[T].quantile(q)) for q in (0, .01, .1, .25, .5, .75, .9, .99, 1)}}

    # 1. Label distribution
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bins = 60 if ok[T].nunique() > 60 else np.arange(ok[T].min() - 0.5, ok[T].max() + 1.5)
    ax.hist(ok[T], bins=bins, color='0.55')
    ax.axvline(ok[T].median(), color='tab:blue', lw=1.2, label=f'median {ok[T].median():g}')
    req = st.get('requirement', {})
    for k in req.get('thresholds', []):
        ax.axvline(k, color='tab:red', ls='--', lw=1, alpha=0.6)
    ax.set_xlabel(T); ax.set_ylabel('samples'); ax.legend()
    ax.set_title(f'{st.name}: {len(ok)} completed samples, {len(failed)} failed')
    fig.tight_layout(); fig.savefig(out('fig1_target.png'), dpi=130); plt.close(fig)

    # 2. Rank correlation
    corr = ok[P + [T]].corr(method='spearman')
    fig, ax = plt.subplots(figsize=(7.5, 6.2))
    im = ax.imshow(corr, cmap='RdBu_r', vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha='right'); ax.set_yticks(range(len(corr)), corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f'{corr.iat[i, j]:.2f}', ha='center', va='center', fontsize=8)
    fig.colorbar(im); ax.set_title('Spearman correlation, completed samples')
    fig.tight_layout(); fig.savefig(out('fig2_correlation.png'), dpi=130); plt.close(fig)
    S['spearman_with_target'] = corr[T].drop(T).round(3).to_dict()

    # 3. Random forest
    Xtr, Xte, ytr, yte = paroptim.split(st, ok)
    rf = paroptim.fit(st, Xtr, ytr)
    yte_pred, lo_te, hi_te = paroptim.interval(rf, Xte)
    _, lo_tr, hi_tr = paroptim.interval(rf, Xtr)
    oob = rf.oob_prediction_
    rel_te = np.abs(yte_pred - yte) / np.maximum(np.abs(yte), 1)
    rel_oob = np.abs(oob - ytr) / np.maximum(np.abs(ytr), 1)
    coverage = float(np.mean((yte >= lo_te) & (yte <= hi_te)))
    S['model'] = {'settings': st.model, 'train': len(Xtr), 'test': len(Xte),
                  'oob_r2': rf.oob_score_, 'test_r2': r2_score(yte, yte_pred),
                  'oob_rmse': float(np.sqrt(np.mean((oob - ytr) ** 2))),
                  'test_rmse': float(np.sqrt(np.mean((yte_pred - yte) ** 2))),
                  'test_median_rel_err': float(np.median(rel_te)), 'test_90pct_rel_err': float(np.percentile(rel_te, 90)),
                  'test_in_interval': coverage,
                  'importance': dict(zip(P, np.round(rf.feature_importances_, 4)))}
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.errorbar(ytr, oob, yerr=[np.maximum(oob - lo_tr, 0), np.maximum(hi_tr - oob, 0)], fmt='o', ms=3,
                color='tab:blue', alpha=0.3, elinewidth=0.6, label='Training, out-of-bag prediction (95% interval of the trees)')
    ax.scatter(yte, yte_pred, s=16, color='darkred', edgecolors='black', lw=0.4, zorder=5, label='Test prediction')
    lim = [min(ok[T].min(), oob.min()), max(ok[T].max(), oob.max())]
    ax.plot(lim, lim, 'k--', lw=1, label='Perfect fit')
    ax.set_xlabel(f'Simulated {T}'); ax.set_ylabel(f'Predicted {T}')
    ax.set_title(f'Random forest: OOB R² {rf.oob_score_:.3f}, test R² {S["model"]["test_r2"]:.3f}')
    ax.legend(loc='upper left'); fig.tight_layout(); fig.savefig(out('fig3_predicted_vs_simulated.png'), dpi=130); plt.close(fig)

    # 4. Learning curve
    nmax = len(ok) - int(np.ceil(0.2 * len(ok)))
    lc = learning_curve(st, ok, np.unique(np.linspace(min(100, nmax), nmax, 8).astype(int)))
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    ax[0].errorbar(lc.n, lc.rmse, yerr=lc.rmse_sd, fmt='o-', color='darkred', capsize=3)
    ax[0].set_xlabel('training samples'); ax[0].set_ylabel(f'test RMSE of {T}'); ax[0].set_title('Learning curve: RMSE')
    ax[1].errorbar(lc.n, 100 * lc.median_rel_err, yerr=100 * lc.median_rel_err_sd, fmt='o-', color='darkred', capsize=3)
    ax[1].set_xlabel('training samples'); ax[1].set_ylabel('median relative error (%)'); ax[1].set_ylim(bottom=0)
    ax[1].set_title('Learning curve: relative error')
    fig.tight_layout(); fig.savefig(out('fig4_learning_curve.png'), dpi=130); plt.close(fig)
    S['learning_curve'] = lc.round(4).to_dict('records')
    # Relative drop of the RMSE over the last doubling of the training set
    half = lc[lc.n <= lc.n.iloc[-1] / 2]
    lc_drop = float(1 - lc.rmse.iloc[-1] / half.rmse.iloc[-1]) if len(half) else float('nan')

    # 5. Grid, feasibility, extrapolation check
    g = paroptim.grid(st, ok)
    g['pred'], g['lo'], g['hi'] = paroptim.interval(rf, g[P])
    S['feasibility'] = paroptim.check_feasibility_rule(st, ok, failed)
    S['grid'] = {'points': len(g), 'feasible': int(g.feasible.sum()),
                 'pred_quantiles': {str(q): float(g.pred.quantile(q)) for q in (0, .1, .25, .5, .75, .9, 1)}}
    fig, ax = plt.subplots(figsize=(9, 4.5))
    edges = np.histogram_bin_edges(np.concatenate([ok[T], g.pred]), bins=60)
    ax.hist(ok[T], bins=edges, density=True, alpha=0.5, color='0.4', label=f'simulated ({len(ok)} samples)')
    ax.hist(g.pred, bins=edges, density=True, alpha=0.5, color='tab:blue', label=f'predicted on the full grid ({len(g):,} points)')
    ax.set_xlabel(T); ax.set_ylabel('density'); ax.set_title('Grid predictions vs simulated label'); ax.legend()
    fig.tight_layout(); fig.savefig(out('fig5_grid_vs_simulated.png'), dpi=130); plt.close(fig)

    # Error per band of predicted values (about five bands of equal count)
    be = list(np.unique(np.quantile(ok[T], [0, .2, .4, .6, .8]))) + [np.inf]
    rows = []
    for lo, hi in zip(be[:-1], be[1:]):
        mtr, mte = (oob >= lo) & (oob < hi), (yte_pred >= lo) & (yte_pred < hi)
        rows.append({'band': f'{lo:g}-{hi:g}' if np.isfinite(hi) else f'>={lo:g}',
                     'train': int(mtr.sum()), 'test': int(mte.sum()),
                     'oob_median_rel_err': float(np.median(rel_oob[mtr])) if mtr.any() else None,
                     'oob_median_abs_err': float(np.median(np.abs(oob - ytr)[mtr])) if mtr.any() else None,
                     'test_in_interval': float(np.mean(((yte >= lo_te) & (yte <= hi_te))[mte])) if mte.any() else None})
    pd.DataFrame(rows).to_csv(out('error_by_band.csv'), index=False)
    S['bands'] = rows

    # Good-enough checks (process document, "Is the model good enough?")
    checks = [
        ('Out-of-bag R²', f'{rf.oob_score_:.3f}', f'above {C["oob_r2_min"]}', rf.oob_score_ > C['oob_r2_min']),
        ('Test samples inside the trees\' 95% interval', f'{coverage:.0%}', f'about {C["coverage_target"]:.0%}',
         coverage >= C['coverage_target'] - C['coverage_slack']),
        ('Median relative error (test)', f'{S["model"]["test_median_rel_err"]:.1%}', f'below {C["rel_err_tolerance"]:.0%}',
         S['model']['test_median_rel_err'] < C['rel_err_tolerance']),
        ('Learning curve levelled off', f'RMSE fell {lc_drop:.0%} over the last doubling', f'below {C["learning_curve_flat"]:.0%}',
         lc_drop < C['learning_curve_flat']),
    ]
    rep = st.get('replicates')
    rep_stats = None
    tag = st.get('replicates_tag', '{target}').format(target=T)
    for f in ([f'replicate_stats_{tag}.csv', 'replicate_stats.csv'] if rep else []):
        if os.path.exists(st.file(os.path.join(rep, f))):
            rep_stats = st.file(os.path.join(rep, f))
            break
    if rep_stats:
        r = pd.read_csv(rep_stats)
        allrow = r[r.band == 'all'].iloc[0] if (r.band == 'all').any() else r.iloc[-1]
        ratio = S['model']['oob_rmse'] / allrow.pooled_sd if allrow.pooled_sd > 0 else float('inf')
        S['replicates'] = {'file': os.path.basename(rep_stats), 'pooled_sd': float(allrow.pooled_sd), 'ci95': [float(allrow.ci95_low), float(allrow.ci95_high)],
                           'model_oob_rmse_over_replicate_sd': ratio}
        checks.append(('Model error near the seed-replicate scatter', f'OOB RMSE {S["model"]["oob_rmse"]:.3g} = {ratio:.2f} × replicate SD {allrow.pooled_sd:.3g}',
                       f'at most {C["replicate_ratio_max"]} ×', ratio <= C['replicate_ratio_max']))
    else:
        checks.append(('Model error near the seed-replicate scatter', 'not measured', 'close', None))
    if req.get('thresholds'):
        k = min(req['thresholds'])
        near = (yte >= 0.5 * k) & (yte <= 2 * k)
        c_near = float(np.mean(((yte >= lo_te) & (yte <= hi_te))[near])) if near.any() else float('nan')
        checks.append(('Interval coverage near the smallest threshold', f'{c_near:.0%} of {int(near.sum())} test samples',
                       f'about {C["coverage_target"]:.0%}', bool(near.any()) and c_near >= C['coverage_target'] - C['coverage_slack']))
    else:
        checks.append(('Holds where the requirement is met', 'no threshold in the settings', '-', None))
    S['checks'] = [{'check': c, 'result': r, 'criterion': k, 'met': m} for c, r, k, m in checks]
    with open(out('checks.md'), 'w') as f:
        f.write(f'# Good-enough checks: {st.name}\n\n| Check | Result | Criterion | Met |\n| --- | --- | --- | --- |\n')
        for c, r, k, m in checks:
            f.write(f'| {c} | {r} | {k} | {"open" if m is None else ("yes" if m else "no")} |\n')
    with open(out('summary.json'), 'w') as f:
        json.dump(S, f, indent=2, default=float)
    print(open(out('checks.md')).read())
    print(f'Model: OOB R² {rf.oob_score_:.3f}, test R² {S["model"]["test_r2"]:.3f}, '
          f'grid {len(g):,} points ({int(g.feasible.sum()):,} feasible). Output in {st.outdir("analyze")}')


if __name__ == '__main__':
    main()
