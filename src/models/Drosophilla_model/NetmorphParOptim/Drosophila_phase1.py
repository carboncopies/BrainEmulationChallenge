#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 14 00:29:17 2026

@author: tiffanyma

Phase 1 of the Netmorph parameter optimization for the mushroom body (PN -> KC),
following Marianna's process document "ML Optimization of Netmorph Parameters"
(sections 1.1 to 1.3) and her Phase1_Optim.ipynb in
src/models/autoassociative/NetmorphParOptim/.

- A random forest on the 6 sampled parameters, judged on out-of-bag (OOB)
  predictions for the training set and on a held-out test set.
- A learning curve, permutation importance, and a "good enough" summary.
- The prediction grid is built from the parameter space of the samples
  (parspace.py), never from typed-in ranges, and is checked against the range
  of the training samples before predicting.
- The grid predictions are compared with the simulated values.

The PCA cells are kept as a check only: Latin hypercube inputs are uncorrelated,
so the PC1-PC4 model loses information. The grid uses the 6-parameter model.

Run it as a script, or cell by cell (#%%) in Spyder or VS Code.
Needs: pandas, numpy, matplotlib, seaborn, scikit-learn, forestci, openpyxl.
Figures and the grid predictions go to phase1_output/ next to this script.
"""
#%%
#Phase 1: Preliminary Data Analysis
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import warnings
warnings.filterwarnings('ignore')
import os
import sys
from sklearn.model_selection import train_test_split, learning_curve, ShuffleSplit
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
import forestci as fci

# Files are read from and written next to this script, wherever it is run from.
try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:  # running cells interactively without __file__
    HERE = os.getcwd()
OUTDIR = os.path.join(HERE, 'phase1_output')
os.makedirs(OUTDIR, exist_ok=True)

# parspace.py is shared with the autoassociative example.
sys.path.insert(0, os.path.join(HERE, '..', '..', 'autoassociative', 'NetmorphParOptim'))
import parspace

def savefig(fig, name):
    fig.savefig(os.path.join(OUTDIR, name), dpi=130, bbox_inches='tight')

SAMPLES = 'MushroomBody_ParSpace_700_samples_nm2026.11.0-labeled-RS20240628.xlsx'
# Written by mushroombody_parameter.py: the levels the samples were drawn from.
PARSPACE_JSON = 'MushroomBody_ParSpace_700_samples_parspace.json'

df = pd.read_excel(os.path.join(HERE, SAMPLES))
df.columns = [str(c).strip() for c in df.columns]  # e.g. 'dm.weight ' -> 'dm.weight'

print(df.shape) #700 rows
print(df.columns) #prints parameters

#%%
parameters = ['days', 'KC.shape.radius', 'KC.shape.thickness',
            'KC.minneuronseparation', 'dm.weight', 'KC.pyramidal']
df['frac_usable']   = df['usable_PNKC'] / df['pairs_PNKC'] #dividing number of usable KCs by total KCs
df['frac_drivable'] = df['drivable_PNKC'] / df['n_KC'] #dividing number of driven KCs by total KCs

target = 'frac_drivable'   # or 'frac_usable' or 'usable_PNKC'
columnsA = parameters + [target]

#%%
f, ax = plt.subplots(figsize=(9, 6))
corrmat = df[columnsA].corr()
# sort by strength of relationship, so strong negative correlations aren't pushed to the bottom
order = corrmat[target].abs().sort_values(ascending=False).index
cm = corrmat.loc[order, order].values
sns.set(font_scale=1.25)
hm = sns.heatmap(cm, cbar=True, annot=True, square=True, fmt='.2f',
                 annot_kws={'size': 10},
                 yticklabels=order.values, xticklabels=order.values)
savefig(f, 'Correlation_Matrix.png')
plt.show()
sns.reset_orig()


#%%Create training and test datasets

X_train, X_test, y_train, y_test = train_test_split(
    df[parameters], df[target], test_size=0.2, random_state=27)
X_train.shape
print(X_train.head())
print(y_train.head())

#%%Random Forest Regression
clf = RandomForestRegressor(n_estimators=1000, bootstrap=True, oob_score=True, random_state=27, n_jobs=-1)
clf.fit(X_train, y_train)

print('Training R2 =', clf.score(X_train, y_train)) #model score on train rows (optimistic: the forest has seen them)
print('OOB R2=', clf.oob_score_) #out of bag
print('Test R2=', clf.score(X_test, y_test)) #model score on test roles

# Judge the training set on out-of-bag predictions: each training row is
# predicted only by the trees that did not see it. clf.predict(X_train) would
# look far better than the model really is (training R2 0.99).
pred = clf.oob_prediction_

resid1 = y_train - pred
lowq = resid1.quantile(0.025)
highq = resid1.quantile(0.975)
print('Lower quantile:', lowq, '  Upper quantile:', highq)

train_res = X_train.copy() # made a copy so X_train keeps only the 6 features
train_res['Pred_' + target] = pred
train_res['Lower'] = (pred + lowq).clip(0, 1)    # fractions live between 0 and 1
train_res['Upper'] = (pred + highq).clip(0, 1)
train_res[target] = y_train
train_res['Relative_percent_diff'] = np.where(
    y_train == 0, 0, 100 * (y_train - pred).abs() / y_train) #computes for each training row, how far the OOB prediction is from the true value
train_res.head()

nonzero = train_res.loc[train_res['Relative_percent_diff'] != 0, 'Relative_percent_diff']
f = plt.figure(figsize=(8, 5))
plt.hist(nonzero, bins=30, edgecolor='black')
plt.xlabel('Relative percent difference (%)')
plt.ylabel('Number of training rows')
plt.title('Training-set relative error (out-of-bag), ' + target)
savefig(f, 'Training_relative_error_OOB.png')
plt.show()

V_ij_unbiased = fci.random_forest_error(
    forest=clf,
    X_train_shape=X_train[parameters].shape,
    X_test=X_train[parameters],
    inbag=None,
    calibrate=True,
    memory_constrained=False,
    memory_limit=None,
    y_output=0)

train_res['Pred_' + target + '_SE'] = np.sqrt(np.clip(V_ij_unbiased, 0, None))

#%% Predict on test data
pred_test = clf.predict(X_test)

test_res = X_test.copy() # keeps X_test at 6 features
test_res['Pred_' + target] = pred_test
test_res['Lower'] = (pred_test + lowq).clip(0, 1)
test_res['Upper'] = (pred_test + highq).clip(0, 1)
test_res[target] = y_test
test_res['Abs_diff'] = (y_test - pred_test).abs()

# Coverage should be near 0.95 if the interval is well calibrated
inside_test = ((test_res[target] >= test_res['Lower']) & #compares each row's frac_drivable with its lower bound
               (test_res[target] <= test_res['Upper'])).mean() #compares each row's frac_drivable with its upper bound
print('Share of test rows inside the interval:', round(inside_test, 3))

test_res.round(3).head()
print(test_res[['Pred_' + target, 'Lower', 'Upper', target, 'Abs_diff']].round(3).head().to_string())

#%% Calculate variance
V_ij_unbiased = fci.random_forest_error(
    forest=clf,
    X_train_shape=X_train[parameters].shape,
    X_test=X_test[parameters],
    inbag=None,
    calibrate=True,
    memory_constrained=False,
    memory_limit=None,
    y_output=0)

test_res['Pred_' + target + '_SE'] = np.sqrt(np.clip(V_ij_unbiased, 0, None))

se = test_res['Pred_' + target + '_SE']
print('Mean standard error of the prediction: %.4f (std across test rows: %.4f)' % (se.mean(), se.std()))

#%%Predicted-versus-simulated plot
pcol = 'Pred_' + target

f, ax = plt.subplots(figsize=(8, 8))
# The 95% interval is a fixed offset from the prediction, so it is a straight
# band around y = x: a simulation x is inside if its prediction lies in
# [x - highq, x - lowq]. (A band built from sorted rows comes out jagged.)
xs = np.array([0, 1])
ax.fill_between(xs, xs - highq, xs - lowq, color='red', alpha=0.15,
                label='95%% prediction interval (%.2f to +%.2f)' % (lowq, highq))
ax.scatter(train_res[target], train_res[pcol], color='blue', s=15, alpha=0.6,
           label='Training set, out-of-bag (n=%d)' % len(train_res))
ax.errorbar(test_res[target], test_res[pcol], yerr=test_res[pcol + '_SE'], fmt='o', color='red',
            label='Test set (n=%d, ±1 SE), %.0f%% inside interval' % (len(test_res), 100 * inside_test))
ax.plot([0, 1], [0, 1], 'b--', linewidth=3, alpha=0.2)

ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_aspect('equal')
ax.grid(which='major', color='#DDDDDD', linewidth=0.8)
ax.set_title('Predicted vs Simulated Drivable KC Fraction (PN→KC)', size=18, fontweight='bold')
ax.set_xlabel('Simulated fraction of drivable KCs (' + target + ')', size=16)
ax.set_ylabel('Predicted fraction (' + pcol + ')', size=16)
ax.legend(loc='upper left', prop={'size': 12}, framealpha=0.)
savefig(f, 'Predicted_vs_simulated.png')
plt.show()

#%% Learning curve: would more samples of the same kind help?
# Test error against the number of training samples, mean ± sd over 10 random
# 80/20 splits. If it has leveled off, more samples will not help.
cv = ShuffleSplit(n_splits=10, test_size=0.2, random_state=0)
n_train_max = len(df) - int(np.ceil(0.2 * len(df)))
train_sizes = np.unique(np.linspace(50, n_train_max, 8).astype(int))
lc_sizes, lc_train_scores, lc_test_scores = learning_curve(
    RandomForestRegressor(n_estimators=300, random_state=27, n_jobs=-1),
    df[parameters], df[target], train_sizes=train_sizes, cv=cv,
    scoring='neg_root_mean_squared_error')
lc_rmse = -lc_test_scores

f, ax = plt.subplots(figsize=(7, 4.5))
ax.errorbar(lc_sizes, lc_rmse.mean(axis=1), yerr=lc_rmse.std(axis=1), fmt='o-', capsize=4)
ax.set_xlabel('Number of training samples')
ax.set_ylabel('Test RMSE of ' + target)
ax.set_title('Learning curve (10 random splits per size)')
ax.grid(True, color='#DDDDDD')
savefig(f, 'Learning_curve.png')
plt.show()
for n, r in zip(lc_sizes, lc_rmse.mean(axis=1)):
    print('%4d training samples: test RMSE %.3f' % (n, r))

#%% Permutation importance: which parameters the model relies on
# Shuffle one parameter in the test set and see how much test R2 drops.
# A drop above 1 means the model does worse than predicting the mean.
pi = permutation_importance(clf, X_test, y_test, n_repeats=20, random_state=0, n_jobs=-1)
imp = pd.Series(pi.importances_mean, parameters).sort_values()
imp_sd = pd.Series(pi.importances_std, parameters)[imp.index]
f, ax = plt.subplots(figsize=(8, 4))
ax.barh(imp.index, imp.values, xerr=imp_sd.values, color='tab:blue')
ax.set_xlabel('Drop in test R² when the parameter is shuffled')
ax.set_title('Permutation importance (6-parameter model)')
savefig(f, 'Permutation_importance.png')
plt.show()
print(imp.sort_values(ascending=False).round(3).to_string())

#%% Is the model good enough? (process document, section 1.2)
# Scatter between repeated runs of the same parameters (seed replicates of
# 12 samples, 2026-12-09, pooled SD). No model can predict one run better.
REPLICATE_SD = 0.089

trees = np.array([t.predict(X_test.values) for t in clf.estimators_]).T
sigma = (np.percentile(trees, 97.5, axis=1) - np.percentile(trees, 2.5, axis=1)) / 3.92
rmse_oob = np.sqrt((resid1 ** 2).mean())
rmse_test = np.sqrt(((y_test - pred_test) ** 2).mean())
print('OOB R2:                                %.3f   (process: above 0.8)' % clf.oob_score_)
print('Test rows inside the 95%% interval:     %.0f%%   (should be near 95%%)' % (100 * inside_test))
print("Relative error (Marianna's measure):   %.0f%%   (tolerance for this example: about 10%%)"
      % (100 * np.mean(sigma / pred_test)))
print('Mean |error| / simulated value (test): %.1f%%' % (100 * np.mean(np.abs(y_test - pred_test) / y_test)))
print('RMSE: OOB %.3f, test %.3f, against seed-replicate scatter %.3f' % (rmse_oob, rmse_test, REPLICATE_SD))
print('Learning curve: last step lowered the test RMSE by %.3f' % (lc_rmse.mean(axis=1)[-2] - lc_rmse.mean(axis=1)[-1]))

#%%Principal Componenet Analysis on Training Dataset (check only)
# Latin hypercube samples are uncorrelated by design, so each principal
# component carries about the same share of the variance and none can be
# dropped. The PC1-PC4 model below confirms this; the grid uses the 6-parameter model.
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

X_scaled = StandardScaler().fit_transform(X_train[parameters])
pca = PCA(n_components=len(parameters)).fit(X_scaled)
var = pca.explained_variance_ratio_

fig, ax = plt.subplots()
ax.plot(range(1, len(var) + 1), var * 100, 'o-')
for n, v in enumerate(var):
    ax.text(n + 1, v * 100, str(round(v * 100, 1)) + '%', fontsize=10)

plt.title('Scree plot: variance ratio of each principal component')
plt.xlabel('Principal component')
plt.ylabel('Variance ratio (%)')
plt.xticks(range(1, len(var) + 1))
plt.grid(True)
savefig(fig, 'PCA_scree.png')
plt.show()

#%% PCA heat map
X_scaled = StandardScaler().fit_transform(X_train[parameters])
pca = PCA(n_components=len(parameters)).fit(X_scaled)

pc_names = ['PC%d' % (i + 1) for i in range(len(parameters))]
pcs = pd.DataFrame(pca.transform(X_scaled), columns=pc_names, index=X_train.index)

DF_PCY = pd.concat([pcs, y_train.rename(target)], axis=1)

corr_matrix = DF_PCY.corr()
f = plt.figure(figsize=(8, 7))
sns.heatmap(corr_matrix, cmap='coolwarm', vmin=-1, vmax=1, cbar=True,
            annot=True, square=True, fmt='.2f', annot_kws={'size': 10})
plt.title('Principal components vs ' + target)
savefig(f, 'PCA_vs_target.png')
plt.show()

# What each component is made of
loadings = pd.DataFrame(pca.components_.T, index=parameters, columns=pc_names)
print(loadings.round(2))

#%%
scaler = StandardScaler().fit(X_train[parameters])
pca = PCA(n_components=len(parameters)).fit(scaler.transform(X_train[parameters])) #fit PCA on training data only

pc_names = ['PC%d' % (i + 1) for i in range(len(parameters))]
pcs_train = pd.DataFrame(pca.transform(scaler.transform(X_train[parameters])),
                         columns=pc_names, index=X_train.index)
pcs_test  = pd.DataFrame(pca.transform(scaler.transform(X_test[parameters])),
                         columns=pc_names, index=X_test.index)

clms = ['PC1', 'PC2', 'PC3', 'PC4'] #train random forest on PC1 to PC4

clf1 = RandomForestRegressor(n_estimators=1000, bootstrap=True, oob_score=True, random_state=27, n_jobs=-1)
clf1.fit(pcs_train[clms], y_train)

#compare whether PCA model loses predictivity compared to the 6 parameter model
print('PCA model: OOB R2 =', round(clf1.oob_score_, 3),
      ' Test R2 =', round(clf1.score(pcs_test[clms], y_test), 3))
print('6-parameter model: OOB R2 =', round(clf.oob_score_, 3),
      ' Test R2 =', round(clf.score(X_test[parameters], y_test), 3))

resid = y_train - clf1.oob_prediction_ #frac_drivable minus out-of-bag PCA prediction
lowq1, highq1 = resid.quantile(0.025), resid.quantile(0.975)
print('Interval offsets:', round(lowq1, 3), round(highq1, 3)) #the 2.5th and 97.5th percentiles of oob residuals

#%% PCA model on the test set
DF_X4Y_test = pd.concat([pcs_test[clms], y_test.rename(target)], axis=1)
DF_X4Y_test['Pred_PCA'] = clf1.predict(DF_X4Y_test[clms])
DF_X4Y_test['Residual'] = DF_X4Y_test[target] - DF_X4Y_test['Pred_PCA']

fig, ax = plt.subplots(figsize=(8, 8))
ax.fill_between(xs, xs - highq1, xs - lowq1, color='r', alpha=0.15, label='95% prediction interval')
ax.scatter(y_train, clf1.oob_prediction_, color='blue', s=15, alpha=0.6, label='Training set, out-of-bag')
ax.scatter(DF_X4Y_test[target], DF_X4Y_test['Pred_PCA'], s=25, color='r', label='Test set')
ax.plot([0, 1], [0, 1], 'b--', linewidth=3, alpha=0.2)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect('equal')
ax.set_xlabel('Simulated fraction of drivable KCs (' + target + ')')
ax.set_ylabel('Predicted fraction (PC1-PC4 inputs)')
ax.set_title('PCA model (check only): PC1-PC4 inputs')
ax.legend(loc='upper left')
savefig(fig, 'PCA_predicted_vs_simulated.png')
plt.show()

#%%
fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(clf1.oob_prediction_, resid, s=15, color='blue', alpha=0.6, label='Training (OOB)')
ax.scatter(DF_X4Y_test['Pred_PCA'], DF_X4Y_test['Residual'], s=25, color='r', label='Test')
ax.set_xlabel('Predicted ' + target); ax.set_ylabel('Residual (true − predicted)')
ax.axhline(0, color='k', linestyle='--', label='Zero residual')
ax.axhline(lowq1, color='gray', linestyle=':', label=f'95% interval ({lowq1:.3f}, {highq1:.3f})')
ax.axhline(highq1, color='gray', linestyle=':')
ax.set_title('Residuals vs. predicted ' + target + ' (PCA model, PC1 to PC4)', fontweight='bold')
ax.legend()
savefig(fig, 'PCA_residuals.png')
plt.show()

#%% Create full grid from the parameter space of the samples
# Never type the grid ranges in: a random forest cannot extrapolate, and grid
# points outside the sampled ranges get the prediction of the nearest edge.
# mushroombody_parameter.py writes the parameter space to PARSPACE_JSON; without
# that file, the levels found in the samples are used.
parspace_path = os.path.join(HERE, PARSPACE_JSON)
if os.path.exists(parspace_path):
    levels = parspace.load_levels(parspace_path)
    print('Levels from', PARSPACE_JSON)
else:
    levels = parspace.levels_from_samples(df, parameters)
    print(PARSPACE_JSON, 'not found: using the levels found in the samples')
for c in parameters:
    print(f'  {c}: {len(levels[c])} levels, {levels[c].min():g} .. {levels[c].max():g}')

pred_grid = parspace.build_grid(levels, parameters)
parspace.check_in_range(pred_grid, df, parameters)   # raises ValueError if the grid goes outside the samples' range
assert not pred_grid.duplicated().any()
print('Grid shape:', pred_grid.shape)

#%% Predict frac_drivable on the whole grid with the 6-parameter model
grid_res = pred_grid[parameters].copy()
grid_res['Pred_' + target] = clf.predict(pred_grid[parameters])
grid_res['Lower'] = (grid_res['Pred_' + target] + lowq).clip(0, 1)
grid_res['Upper'] = (grid_res['Pred_' + target] + highq).clip(0, 1)

# The forestci standard error measures how much the trees disagree. It is not
# the prediction interval, and it is slow on the whole grid (tens of minutes),
# so it is off by default.
GRID_SE = False
if GRID_SE:
    se = []
    for i in range(0, len(pred_grid), 20_000):
        V = fci.random_forest_error(forest=clf,
                                    X_train_shape=X_train[parameters].shape,
                                    X_test=pred_grid[parameters].iloc[i:i+20_000],
                                    inbag=None, calibrate=True,
                                    memory_constrained=True, memory_limit=2000)
        se.append(np.sqrt(np.clip(V, 0, None)))
    grid_res['Pred_SE'] = np.concatenate(se)

print(grid_res['Pred_' + target].describe().round(3))

grid_res = grid_res.sort_values('Pred_' + target, ascending=False)
print(grid_res.head())
grid_res.to_csv(os.path.join(OUTDIR, 'grid_predictions.csv.gz'), index=False)

#%% Compare the grid predictions with the simulated values
# The grid should cover about the same range as the simulated samples. A grid
# that piles up in a narrow band the data never showed points to extrapolation.
bins = np.linspace(0, 1, 41)
f, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(df[target], bins=bins, density=True, alpha=0.5, color='gray',
        label='Simulated samples (n=%d)' % len(df))
ax.hist(grid_res['Pred_' + target], bins=bins, density=True, alpha=0.5, color='tab:blue',
        label='Grid predictions (n=%d)' % len(grid_res))
ax.set_xlabel(target); ax.set_ylabel('Density')
ax.set_title('Predicted ' + target + ' across the full parameter grid')
ax.legend()
savefig(f, 'Grid_vs_simulated.png')
plt.show()

#%% Mean prediction over KC radius and dm.weight
heat = grid_res.pivot_table(index='KC.shape.radius', columns='dm.weight',
                            values='Pred_' + target, aggfunc='mean')
f, ax = plt.subplots(figsize=(9, 6))
sns.heatmap(heat, cmap='viridis', annot=True, fmt='.2f', annot_kws={'size': 8}, ax=ax,
            cbar_kws={'label': 'Mean predicted ' + target})
ax.invert_yaxis()
ax.set_title('Grid predictions: mean over the other parameters')
savefig(f, 'Grid_radius_dmweight.png')
plt.show()
