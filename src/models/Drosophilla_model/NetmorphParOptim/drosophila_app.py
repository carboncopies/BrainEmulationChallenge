#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Dec 19 10:21:05 2026

@author: tiffanyma
"""

import os
import sys
import json
import random

import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, render_template
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import dice_ml

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=TEMPLATE_DIR)
print('Looking for templates in:', TEMPLATE_DIR, '| exists:', os.path.isdir(TEMPLATE_DIR))
#%%
# Configuration (same names and values as Drosophila_phase1_corrected.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Folder holding the samples xlsx and the parspace json
DATA_DIR = os.environ.get('DROSOPHILA_DIR', BASE_DIR)
# Folder holding parspace.py 
PARSPACE_DIR = os.environ.get('PARSPACE_DIR', BASE_DIR)

SAMPLES = 'MushroomBody_ParSpace_700_samples_nm2026.11.0-labeled-RS20240628.xlsx'
PARSPACE_JSON = 'MushroomBody_ParSpace_700_samples_parspace.json'

PARAMETERS = ['days', 'KC.shape.radius', 'KC.shape.thickness',
              'KC.minneuronseparation', 'dm.weight', 'KC.pyramidal']
TARGET = 'frac_drivable'
DEFAULT_TAU = 0.7      
DEFAULT_N_CFS = 7

S = {}   # cached model state, filled by init_model()

#%%
# Model
class ConservativeModel:
    """What DiCE sees: prediction + lowq (lowq is negative), i.e. the lower bound."""
    def __init__(self, model, lowq):
        self.model, self.lowq = model, lowq

    def predict(self, instances):
        return self.model.predict(instances) + self.lowq

def init_model():
    sys.path.insert(0, PARSPACE_DIR)
    sys.modules.pop('parspace', None)      
    import parspace

    df = pd.read_excel(os.path.join(DATA_DIR, SAMPLES))
    df.columns = [str(c).strip() for c in df.columns]
    df['frac_drivable'] = df['drivable_PNKC'] / df['n_KC']

    X_train, X_test, y_train, y_test = train_test_split(
        df[PARAMETERS], df[TARGET], test_size=0.2, random_state=27)

    print('Fitting RandomForestRegressor...')
    clf = RandomForestRegressor(n_estimators=1000, bootstrap=True,
                                oob_score=True, random_state=27, n_jobs=-1)
    clf.fit(X_train, y_train)
    print('OOB R2 = %.3f, test R2 = %.3f' %
          (clf.oob_score_, clf.score(X_test, y_test)))

    # Interval offsets from out-of-bag residuals 
    resid = y_train - clf.oob_prediction_
    lowq, highq = float(resid.quantile(0.025)), float(resid.quantile(0.975))

    pj = os.path.join(DATA_DIR, PARSPACE_JSON)
    if os.path.exists(pj):
        levels = parspace.load_levels(pj)
    else:
        levels = {c: np.sort(df[c].dropna().unique()) for c in PARAMETERS}

    S.update(
        df=df, X_train=X_train, X_test=X_test, y_train=y_train, y_test=y_test,
        clf=clf, lowq=lowq, highq=highq, levels=levels, parspace=parspace,
        param_range=pd.Series({c: float(levels[c].max() - levels[c].min())
                               for c in PARAMETERS}),
        grid=None,
    )

    # DiCE data object only depends on the training data, so build it once
    S['dice_data'] = dice_ml.Data(
        dataframe=pd.concat([X_train[PARAMETERS], y_train], axis=1),
        continuous_features=PARAMETERS, outcome_name=TARGET)
    print('Model ready. lowq=%.3f highq=%.3f' % (lowq, highq))


def ensure_model():
    if S.get('clf') is None:
        init_model()

# Helper functions
def predict_interval(frame):
    pred = S['clf'].predict(frame[PARAMETERS])
    lower = np.clip(pred + S['lowq'], 0, 1)
    upper = np.clip(pred + S['highq'], 0, 1)
    return pred, lower, upper


def level_ranges():
    lv = S['levels']
    return {c: [float(lv[c].min()), float(lv[c].max())] for c in PARAMETERS}


def clamp_permitted(requested):
    """Permitted ranges from the request, clipped to the sampled space."""
    full = level_ranges()
    out = {}
    for c in PARAMETERS:
        lo, hi = full[c]
        if requested and c in requested:
            lo = max(lo, float(requested[c][0]))
            hi = min(hi, float(requested[c][1]))
        out[c] = [lo, hi]
    return out


def snap_to_levels(frame):
    """DiCE treats every parameter as continuous; a sample can only be
    simulated at a grid level, so move each value to the nearest level."""
    out = frame[PARAMETERS].astype(float).copy()
    for c in PARAMETERS:
        lv = np.asarray(S['levels'][c], float)
        out[c] = lv[np.abs(out[c].values[:, None] - lv[None, :]).argmin(axis=1)]
    return out


def distance_from(base, frame):
    scaled = (frame[PARAMETERS].values - base[PARAMETERS].values) / S['param_range'].values
    return np.sqrt((scaled ** 2).sum(axis=1))


def get_grid():
    """Full prediction grid built from the parameter space (cached)."""
    if S['grid'] is None:
        ps = S['parspace']
        grid = ps.build_grid(S['levels'], PARAMETERS)
        ps.check_in_range(grid, S['df'], PARAMETERS)  
        grid = grid[PARAMETERS].copy()
        pred, lower, _ = predict_interval(grid)
        grid['pred'], grid['lower'] = pred, lower
        S['grid'] = grid
    return S['grid']


def as_records(frame):
    return json.loads(frame.to_json(orient='records'))


#Routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/default_values', methods=['GET'])
def get_default_values():
    ensure_model()
    X_test = S['X_test']

    # Picks the starting sample and tries to choose one that doens't reach the threshold, so the counterfactual serarch has something to fix
    fails = X_test[S['clf'].predict(X_test) + S['lowq'] < DEFAULT_TAU]
    pool = fails if len(fails) else X_test
    row = pool.iloc[[random.randint(0, len(pool) - 1)]]
    pred, lower, upper = predict_interval(row)

    return jsonify({
        'query_instance': row.iloc[0].to_dict(),
        'prediction': {'pred': float(pred[0]), 'lower': float(lower[0]),
                       'upper': float(upper[0])},
        'permitted_ranges': level_ranges(),
        'levels': {c: [float(v) for v in S['levels'][c]] for c in PARAMETERS},
        'desired_range': [DEFAULT_TAU, 1.0],
        'threshold': DEFAULT_TAU,
        'features_to_vary': PARAMETERS,
    })

@app.route('/api/generate', methods=['POST'])
def generate():
    ensure_model()
    data = request.json
    tau = float(data.get('threshold', DEFAULT_TAU))
    total_cfs = int(data.get('total_CFs', DEFAULT_N_CFS))
    features_to_vary = data.get('features_to_vary', PARAMETERS)

    # A fraction tops out at 1, so the lower bound tops out at 1 + lowq
    if not 0 < tau < 1 + S['lowq']:
        return jsonify({'success': False,
                        'error': 'threshold cannot be certified: lower bound is at most %.3f'
                                 % (1 + S['lowq'])}), 400

    query_df = pd.DataFrame([data['query_instance']])[PARAMETERS].astype(float)
    permitted = clamp_permitted(data.get('permitted_range'))

    cons = ConservativeModel(S['clf'], S['lowq'])
    dice_model = dice_ml.Model(model=cons, backend='sklearn', model_type='regressor')
    exp = dice_ml.Dice(S['dice_data'], dice_model, method='random')

    try:
        dice_exp = exp.generate_counterfactuals(
            query_df, total_CFs=total_cfs,
            desired_range=[tau, 1.0],        
            permitted_range=permitted,
            features_to_vary=features_to_vary)
        cfs = dice_exp.cf_examples_list[0].final_cfs_df

        q_pred, q_lower, q_upper = predict_interval(query_df)
        result = {
            'success': True,
            'query_predictions': {'pred': float(q_pred[0]), 'lower': float(q_lower[0]),
                                  'upper': float(q_upper[0])},
            'counterfactuals': [],
        }
        if cfs is None or len(cfs) == 0:
            return jsonify(result)

        snapped = snap_to_levels(cfs)
        pred, lower, upper = predict_interval(snapped)
        snapped['pred'], snapped['lower'], snapped['upper'] = pred, lower, upper
        snapped['distance'] = distance_from(query_df.iloc[[0]], snapped)
        snapped['still_qualifies'] = snapped['lower'] >= tau
        snapped = snapped.drop_duplicates(subset=PARAMETERS)
        result['counterfactuals'] = as_records(snapped)
        return jsonify(result)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/nearest_on_grid', methods=['POST'])
def nearest_on_grid():
    """Exact alternative to DiCE: smallest changes from the query that land on
    a simulatable grid point with lower bound >= threshold."""
    ensure_model()
    data = request.json
    tau = float(data.get('threshold', DEFAULT_TAU))
    n = int(data.get('total_CFs', DEFAULT_N_CFS))
    base = pd.DataFrame([data['query_instance']])[PARAMETERS].astype(float)

    grid = get_grid()
    feasible = grid[grid['lower'] >= tau]
    ranked = feasible.assign(distance=distance_from(base, feasible)).sort_values('distance')
    scaled = ranked[PARAMETERS].values / S['param_range'].values

    kept_idx, kept_vec = [], []
    for i, v in enumerate(scaled):             # greedy: skip points within 0.1 of one kept
        if all(np.linalg.norm(v - k) > 0.1 for k in kept_vec):
            kept_idx.append(i)
            kept_vec.append(v)
        if len(kept_idx) == n:
            break

    return jsonify({
        'success': True,
        'n_feasible': int(len(feasible)),
        'n_grid': int(len(grid)),
        'counterfactuals': as_records(ranked.iloc[kept_idx]),
    })


if __name__ == '__main__':
    init_model()   # train on startup so the first request is fast
    # use_reloader=False: the debug reloader would otherwise train the forest twice
    app.run(host='127.0.0.1', port=5001, debug=True, use_reloader=False)