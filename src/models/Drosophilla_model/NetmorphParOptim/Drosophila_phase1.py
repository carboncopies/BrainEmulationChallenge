#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 14 00:29:17 2026

@author: tiffanyma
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
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import forestci as fci

df = pd.read_excel('MushroomBody_ParSpace_700_samples_nm2026.11.0-labeled-RS20240628.xlsx')

print(df.shape) #700 rows and 9 columns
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
plt.show()
f.savefig('Correlation_Matrix.png')


#%%Create training and test datasets

X_train, X_test, y_train, y_test = train_test_split(
    df[parameters], df[target], test_size=0.2, random_state=27)
X_train.shape
print(X_train.head())
print(y_train.head())

#%%Random Forest Regression
clf = RandomForestRegressor(n_estimators=1000, bootstrap=True, oob_score=True, random_state=27)
clf.fit(X_train, y_train)

print('Training R2 =', clf.score(X_train, y_train)) #model score on train rows
print('OOB R2=', clf.oob_score_) #out of bag
print('Test R2=', clf.score(X_test, y_test)) #model score on test roles

pred = clf.predict(X_train)

resid1 = y_train - clf.oob_prediction_
lowq = resid1.quantile(0.025)
highq = resid1.quantile(0.975)
print('Lower quantile:', lowq, '  Upper quantile:', highq)

train_res = X_train.copy() # made a copy so X_train keeps only the 6 features
train_res['Pred_' + target] = pred
train_res['Lower'] = (pred + lowq).clip(0, 1)    # fractions live between 0 and 1
train_res['Upper'] = (pred + highq).clip(0, 1)
train_res[target] = y_train
train_res['Relative_percent_diff'] = np.where(
    y_train == 0, 0, 100 * (y_train - pred).abs() / y_train) #computes for each training row, how far the model's prediction is from the true value
train_res.head()

nonzero = train_res.loc[train_res['Relative_percent_diff'] != 0, 'Relative_percent_diff']
plt.figure(figsize=(8, 5))
plt.hist(nonzero, bins=30, edgecolor='black')
plt.xlabel('Relative percent difference (%)')
plt.ylabel('Number of training rows')
plt.title('Training-set relative error, ' + target)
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
print(test_res[['Pred_frac_drivable', 'Lower', 'Upper', 'frac_drivable', 'Abs_diff']].round(3).head().to_string())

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
pcol = 'Pred_' + target #Pred came from clf.predict

tr = train_res.sort_values(target) # sorted by the x-values so the band draws cleanly
te = test_res

f, ax = plt.subplots(figsize=(8, 8))
ax.scatter(tr[target], tr[pcol], color='blue', s=15, label='Training set')
ax.errorbar(te[target], te[pcol], yerr=te[pcol + '_SE'], fmt='o', color='red',
            label='Test set (±1 SE of the prediction)')
ax.fill_between(tr[target], tr['Lower'], tr['Upper'], color='red', alpha=0.25,
                label='95% prediction interval')
ax.plot([0, 1], [0, 1], 'b--', linewidth=3, alpha=0.2)   

ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_aspect('equal')
ax.grid(which='major', color='#DDDDDD', linewidth=0.8)
ax.set_title('Predicted vs Simulated Drivable KC Fraction (PN→KC)', size=18, fontweight='bold')
ax.set_xlabel('Simulated fraction of drivable KCs (' + target + ')', size=16)
ax.set_ylabel('Predicted fraction (' + pcol + ')', size=16)
ax.legend(loc='upper left', prop={'size': 14}, framealpha=0.)
plt.show()

#%%Principal Componenet Analysis on Training Dataset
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
plt.show()

#%% PCA heat map
X_scaled = StandardScaler().fit_transform(X_train[parameters])
pca = PCA(n_components=len(parameters)).fit(X_scaled)

pc_names = ['PC%d' % (i + 1) for i in range(len(parameters))]
pcs = pd.DataFrame(pca.transform(X_scaled), columns=pc_names, index=X_train.index)

DF_PCY = pd.concat([pcs, y_train.rename(target)], axis=1)   

corr_matrix = DF_PCY.corr()
plt.figure(figsize=(8, 7))
sns.heatmap(corr_matrix, cmap='coolwarm', vmin=-1, vmax=1, cbar=True,
            annot=True, square=True, fmt='.2f', annot_kws={'size': 10})
plt.title('Principal components vs ' + target)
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

clf1 = RandomForestRegressor(n_estimators=1000, bootstrap=True, oob_score=True, random_state=27)
clf1.fit(pcs_train[clms], y_train)

#compare whether PCA model loses predictivity compared to the 6 parameter model
print('PCA model: OOB R2 =', round(clf1.oob_score_, 3),
      ' Test R2 =', round(clf1.score(pcs_test[clms], y_test), 3))
print('6-parameter model: OOB R2 =', round(clf.oob_score_, 3),
      ' Test R2 =', round(clf.score(X_test[parameters], y_test), 3))

pca_res = pcs_train[clms].copy()
pca_res[target] = y_train
pca_res['Pred_PCA'] = clf1.predict(pcs_train[clms])
resid = y_train - clf1.oob_prediction_ #frac_drivable minus random forest prediction
lowq1, highq1 = resid.quantile(0.025), resid.quantile(0.975)
pca_res['Lower'] = (pca_res['Pred_PCA'] + lowq1).clip(0, 1)
pca_res['Upper'] = (pca_res['Pred_PCA'] + highq1).clip(0, 1)
print('Interval offsets:', round(lowq1, 3), round(highq1, 3)) #the 2.5th and 97.5th percentiles of oob residuals

V = fci.random_forest_error(forest=clf1, X_train_shape=pcs_train[clms].shape,
                            X_test=pcs_train[clms], inbag=None, calibrate=True,
                            memory_constrained=False, memory_limit=None, y_output=0)
pca_res['Pred_SE'] = np.sqrt(np.clip(V, 0, None)) 

#%%Create test dataset and transform into PCA coordinates
DF_X4_test  = pcs_test[clms]
DF_X4Y_test = pd.concat([DF_X4_test, y_test.rename(target)], axis=1) 

DF_X4Y_test['Pred_PCA'] = clf1.predict(DF_X4Y_test[clms])
DF_X4Y_test['Lower']    = (DF_X4Y_test['Pred_PCA'] + lowq1).clip(0, 1)
DF_X4Y_test['Upper']    = (DF_X4Y_test['Pred_PCA'] + highq1).clip(0, 1)
DF_X4Y_test['Residual'] = DF_X4Y_test[target] - DF_X4Y_test['Pred_PCA']

V_test = fci.random_forest_error(forest=clf1,
                                 X_train_shape=pcs_train[clms].shape,
                                 X_test=DF_X4Y_test[clms],
                                 inbag=None, calibrate=True)
DF_X4Y_test['Pred_SE'] = np.sqrt(np.clip(V_test, 0, None))

print('Test SE: mean =', round(DF_X4Y_test['Pred_SE'].mean(), 3),
      ' SD =', round(DF_X4Y_test['Pred_SE'].std(), 3))

fig, ax = plt.subplots(figsize=(8, 8))

ax.scatter(pca_res[target], pca_res['Pred_PCA'], color='blue', s=15, label='Training set')
ax.errorbar(DF_X4Y_test[target], DF_X4Y_test['Pred_PCA'],
            yerr=DF_X4Y_test['Pred_SE'], fmt='o', color='r',
            label='Test set (±1 SE)')

band = pca_res.sort_values(target)
ax.fill_between(band[target], band['Lower'], band['Upper'],
                color='r', alpha=0.25, label='95% prediction interval')

ax.plot([0, 1], [0, 1], 'b--', linewidth=3, alpha=0.2)
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.set_xlabel('Simulated fraction of drivable KCs (frac_drivable)')
ax.set_ylabel('Predicted fraction (PC1-PC4 inputs)')
ax.legend(loc='upper left')
plt.show()

#%%
fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(clf1.oob_prediction_, resid, s=15, color='blue', alpha=0.6, label='Training (OOB)')
ax.scatter(DF_X4Y_test['Pred_PCA'], DF_X4Y_test['Residual'], s=25, color='r', label='Test')
ax.set_xlabel('Predicted frac_drivable'); ax.set_ylabel('Residual (true − predicted)')
ax.axhline(0, color='k', linestyle='--', label='Zero residual')
ax.axhline(lowq1, color='gray', linestyle=':', label=f'95% interval ({lowq1:.3f}, {highq1:.3f})')
ax.axhline(highq1, color='gray', linestyle=':')
ax.set_title('Residuals vs. predicted frac_drivable (PCA model, PC1 to PC4)', fontweight='bold')
ax.legend(); plt.show()

#%% training set
fig, ax1 = plt.subplots(figsize=(6, 6))
ax1.scatter(y_train, clf1.oob_prediction_, s=15, color='blue', alpha=0.6,
            label='Training (OOB)')
ax1.plot([0, 1], [0, 1], 'k--', alpha=0.4, label='y = x')
ax1.set_xlim(0, 1); ax1.set_ylim(0, 1)
ax1.set_xlabel('Simulated frac_drivable')
ax1.set_ylabel('Predicted frac_drivable')
ax1.set_title('Predicted vs. simulated frac_drivable: training set (OOB)')
ax1.set_aspect('equal')
ax1.legend()
plt.show()

#%% test set
y_test_pred = clf1.predict(pcs_test[clms])

fig, ax2 = plt.subplots(figsize=(6, 6))
ax2.scatter(y_test, y_test_pred, s=25, color='r', alpha=0.8, label='Test')
ax2.plot([0, 1], [0, 1], 'k--', alpha=0.4, label='y = x')
ax2.set_xlim(0, 1); ax2.set_ylim(0, 1)
ax2.set_xlabel('Simulated frac_drivable')
ax2.set_ylabel('Predicted frac_drivable')
ax2.set_title('Predicted vs. simulated frac_drivable: test set')
ax2.set_aspect('equal')
ax2.legend(loc='upper left')
plt.show()

#%% Residual histogram
fig, ax = plt.subplots(figsize=(6, 4))
ax.hist(resid, bins=30, color='blue', alpha=0.6)
ax.axvline(0, color='k', linestyle='--')
ax.set_xlabel('Residual (true − predicted)')
ax.set_ylabel('Count')
ax.set_title('OOB residuals, training set')
plt.show()

#%% Create full grid

days                = np.arange(20, 26, 1)                     # 6
pyramidal           = np.arange(16, 136, 8)                    # 15
minneuronseparation = np.arange(10, 16, 1)                     # 6
shape_radius        = np.arange(100, 210, 10)                  # 11
shape_thickness     = np.arange(20, 60, 10)                    # 4
dm_weight           = np.round(np.linspace(0.1, 1.0, 10), 1)   # 10

axes = {
    'days':                   days,
    'KC.pyramidal':           pyramidal,
    'KC.minneuronseparation': minneuronseparation,
    'KC.shape.radius':        shape_radius,
    'KC.shape.thickness':     shape_thickness,
    'dm.weight':              dm_weight,
}

mesh = np.meshgrid(*axes.values(), indexing='ij')
grid = pd.DataFrame({name: m.ravel() for name, m in zip(axes.keys(), mesh)})

grid = grid[parameters]

expected = np.prod([len(a) for a in axes.values()])
print('Grid shape:', grid.shape, '| expected rows:', expected)
assert len(grid) == expected
print(grid.head())
print(grid.describe().loc[['min', 'max']])

#%% Create prediction array for the whole parameter space
pred_grid = grid.copy()              

assert list(pred_grid.columns) == list(parameters)
assert not pred_grid.duplicated().any()
print(pred_grid.shape)

#%% Predict frac_drivable using the whole parameter space
pcs_grid = pd.DataFrame(pca.transform(scaler.transform(pred_grid[parameters])),
                        columns=pc_names, index=pred_grid.index)[clms]

grid_res = pred_grid[parameters].copy()       
grid_res['Pred_PCA'] = clf1.predict(pcs_grid)
grid_res['Lower'] = (grid_res['Pred_PCA'] + lowq1).clip(0, 1)
grid_res['Upper'] = (grid_res['Pred_PCA'] + highq1).clip(0, 1)

se = []
for i in range(0, len(pcs_grid), 20_000):
    V = fci.random_forest_error(forest=clf1,
                                X_train_shape=pcs_train[clms].shape,
                                X_test=pcs_grid.iloc[i:i+20_000],
                                inbag=None, calibrate=True,
                                memory_constrained=True, memory_limit=2000)
    se.append(np.sqrt(np.clip(V, 0, None)))
grid_res['Pred_SE'] = np.concatenate(se)

print(grid_res.shape)
print(grid_res['Pred_PCA'].describe().round(3))
print('SE summary:\n', grid_res['Pred_SE'].describe().round(3))

grid_res = grid_res.sort_values('Pred_PCA', ascending=False)
print(grid_res.head())
fig, ax = plt.subplots(figsize=(6, 4))
ax.hist(grid_res['Pred_PCA'], bins=40, color='steelblue')
ax.set_xlabel('Predicted frac_drivable'); ax.set_ylabel('Number of grid points')
ax.set_title('Predicted frac_drivable across the full parameter grid')
plt.show()