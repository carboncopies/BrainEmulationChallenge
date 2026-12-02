#!/usr/bin/env python3
"""days_b surrogate: days + interneuron axon B_inf, tau(log), E. Fits on non-holdout (i%5!=4), reports holdout RMSE in seed SD,
standardised effects (linear + quadratic, per stat), best predicted reach/ball in the box. usage: surrogate_b.py"""
import csv, glob, json, os, sys, itertools
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); CS = os.path.join(H, '..', 'faster_path', 'C_samples')
INP = [('days', 20, 25, False), ('all_interneuron_axons.B_inf', 5, 40, False), ('all_interneuron_axons.tau', 4e5, 5e6, True), ('all_interneuron_axons.E', 0.1, 0.8, False)]
SHORT = ['days', 'B_inf', 'tau', 'E']
STATS = {'p_PP': 'conn_prob.pyramidal.to.pyramidal', 'p_IP': 'conn_prob.interneuron.to.pyramidal', 'spp_PP': 'syn_per_pair.pyramidal.to.pyramidal',
         'spp_IP': 'syn_per_pair.interneuron.to.pyramidal', 'reach_I': 'reach_max.axon.interneuron', 'logball': 'ball_index.axon.all',
         'len_ax_P': 'length.axon.pyramidal', 'len_ax_I': 'length.axon.interneuron'}
def sc(r):
    out = []
    for n, lo, hi, lg in INP:
        v = float(r[n]); out.append((np.log(v) - np.log(lo)) / (np.log(hi) - np.log(lo)) if lg else (v - lo) / (hi - lo))
    return out
def feats(X, quad):
    Z = 2 * X - 1; cols = [np.ones(len(Z))] + [Z[:, i] for i in range(4)]
    if quad: cols += [Z[:, i] * Z[:, j] for i in range(4) for j in range(i, 4)]
    return np.stack(cols, 1)
def fit(X, y, quad, lam):
    F = feats(X, quad); A = F.T @ F + lam * np.eye(F.shape[1]); A[0, 0] -= lam; return np.linalg.solve(A, F.T @ y)
def loo(X, y, quad, lam):
    F = feats(X, quad); A = F.T @ F + lam * np.eye(F.shape[1]); A[0, 0] -= lam; Hm = F @ np.linalg.solve(A, F.T); r = (y - Hm @ y) / (1 - np.diag(Hm)); return float(np.sqrt(np.mean(r ** 2)))
design = {r['id']: r for r in csv.DictReader(open(os.path.join(H, 'design', 'samples.csv')))}
S = json.load(open(os.path.join(H, 'scores.json')))
noise = {k: v['base10_sd'] for k, v in json.load(open(os.path.join(CS, 'results.json')))['noise'].items()}
sd = {k: noise.get(key.replace('conn_prob', 'conn_prob'), None) for k, key in STATS.items()}
ids = sorted(i for i in S if i in design and S[i].get('metrics'))
X = np.array([sc(design[i]) for i in ids]); Y = {}
for k, key in STATS.items():
    v = np.array([S[i]['metrics'][key]['mean'] for i in ids]); Y[k] = np.log10(v) if k == 'logball' else v
hold = np.array([int(i[1:]) % 5 == 4 for i in ids]); tr = ~hold
# seed SD: e2e's surrogate has the same helper; fall back to residual SD of the training fit if missing
sys.path.insert(0, os.path.join(H, '..', 'e2e'))
res = dict(n=len(ids), n_train=int(tr.sum()), n_hold=int(hold.sum()), stats={})
g = np.random.RandomState(1).rand(200000, 4)
for k in STATS:
    y = Y[k]; best = None
    for quad in (False, True):
        for lam in (1e-3, 1e-2, 1e-1, 1):
            e = loo(X[tr], y[tr], quad, lam)
            if best is None or e < best[0]: best = (e, quad, lam)
    e, quad, lam = best; w = fit(X[tr], y[tr], quad, lam)
    rm = float(np.sqrt(np.mean((feats(X[hold], quad) @ w - y[hold]) ** 2))) if hold.any() else None
    wl = fit(X[tr], y[tr], False, 1e-2)
    pred = feats(g, quad) @ w
    res['stats'][k] = dict(quad=quad, lam=lam, loo_rmse=e, holdout_rmse=rm, y_sd_all=float(y.std()), y_min=float(y.min()), y_max=float(y.max()),
                           lin_effects_per_range=dict(zip(SHORT, [float(2 * c) for c in wl[1:5]])),   # change over the full range of the input (Z spans 2)
                           pred_min=float(pred.min()), pred_max=float(pred.max()))
# joint target check on predictions
P = {k: feats(g, res['stats'][k]['quad']) @ fit(X[tr], Y[k][tr], res['stats'][k]['quad'], res['stats'][k]['lam']) for k in ('reach_I', 'logball', 'spp_IP', 'p_PP')}
ok = (P['reach_I'] >= 390) & (P['logball'] <= np.log10(2))
res['pred_frac_reach390'] = float((P['reach_I'] >= 390).mean()); res['pred_frac_ball2'] = float((P['logball'] <= np.log10(2)).mean()); res['pred_frac_both'] = float(ok.mean())
i = int(np.argmax(P['reach_I'])); res['best_reach_pred'] = dict(reach=float(P['reach_I'][i]), ball=float(10 ** P['logball'][i]), x_unit=g[i].tolist())
res['grown'] = {i: dict(reach=float(Y['reach_I'][n]), ball=float(10 ** Y['logball'][n]), spp_IP=float(Y['spp_IP'][n]), p_PP=float(Y['p_PP'][n])) for n, i in enumerate(ids)}
json.dump(res, open(os.path.join(H, 'surrogate_b.json'), 'w'), indent=1)
for k, v in res['stats'].items(): print(k, 'loo %.3g hold %s ysd %.3g' % (v['loo_rmse'], v['holdout_rmse'], v['y_sd_all']), {a: round(b, 3) for a, b in v['lin_effects_per_range'].items()})
print({k: res[k] for k in ('pred_frac_reach390', 'pred_frac_ball2', 'pred_frac_both')})
