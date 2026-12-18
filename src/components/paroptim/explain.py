#!/usr/bin/env python3
"""How each parameter drives the label: SHAP values and partial dependence.

The explanation steps of Marianna Gabrielyan's Phase2_Optim notebook, on the
random forest fitted to the training split (as in analyze.py). Writes to
<outdir>/explain/:

  shap_beeswarm.png      every training sample's SHAP value per parameter
  shap_dependence.png    SHAP value against parameter value, one panel each
  shap_waterfall_0.png   the explanation of the first training sample
  partial_dependence.png average prediction as one parameter varies, the others
                         as in the test samples, with the individual curves (ICE)
  shap_importance.csv    mean |SHAP| per parameter

Needs the shap package (pip install shap) for the SHAP figures; the partial
dependence plot needs only scikit-learn.

Usage: explain.py SETTINGS.json
"""

import argparse
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.inspection import PartialDependenceDisplay  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paroptim  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('settings')
    a = ap.parse_args()
    st = paroptim.Settings(a.settings)
    P, T = st.parameters, st.target
    out = lambda f: os.path.join(st.outdir('explain'), f)
    ok, _ = paroptim.load_labeled(st)
    Xtr, Xte, ytr, yte = paroptim.split(st, ok)
    rf = paroptim.fit(st, Xtr, ytr, oob=False)

    ncol = 3
    nrow = int(np.ceil(len(P) / ncol))
    fig, ax = plt.subplots(nrow, ncol, figsize=(5 * ncol, 4 * nrow))
    PartialDependenceDisplay.from_estimator(rf, Xte, P, kind='both', subsample=200, random_state=0, ax=ax.ravel()[:len(P)],
                                            ice_lines_kw={'alpha': 0.08, 'color': '0.5'}, pd_line_kw={'color': 'darkred', 'lw': 2})
    for x in ax.ravel()[len(P):]:
        x.set_visible(False)
    fig.suptitle(f'Partial dependence of predicted {T} (red: average; grey: individual test samples)')
    fig.tight_layout(); fig.savefig(out('partial_dependence.png'), dpi=120); plt.close(fig)

    try:
        import shap
    except ImportError:
        print('shap is not installed: wrote the partial dependence plot only. pip install shap for the rest.')
        return
    sv = shap.TreeExplainer(rf)(Xtr)
    plt.figure()
    shap.plots.beeswarm(sv, show=False, max_display=len(P))
    plt.title(f'SHAP values for {T}, training samples'); plt.tight_layout(); plt.savefig(out('shap_beeswarm.png'), dpi=120); plt.close('all')
    plt.figure()
    shap.plots.waterfall(sv[0], show=False, max_display=len(P))
    plt.tight_layout(); plt.savefig(out('shap_waterfall_0.png'), dpi=120); plt.close('all')
    fig, ax = plt.subplots(nrow, ncol, figsize=(6 * ncol, 4.5 * nrow))
    for x, p in zip(ax.ravel(), P):
        shap.plots.scatter(sv[:, p], ax=x, color=sv, show=False)
    for x in ax.ravel()[len(P):]:
        x.set_visible(False)
    fig.tight_layout(); fig.savefig(out('shap_dependence.png'), dpi=110); plt.close('all')
    imp = pd.Series(np.abs(sv.values).mean(axis=0), index=P).sort_values(ascending=False)
    imp.rename('mean_abs_shap').to_csv(out('shap_importance.csv'))
    print(f'Mean |SHAP| ({T}):'); print(imp.round(3).to_string())
    print('Output in', st.outdir('explain'))


if __name__ == '__main__':
    main()
