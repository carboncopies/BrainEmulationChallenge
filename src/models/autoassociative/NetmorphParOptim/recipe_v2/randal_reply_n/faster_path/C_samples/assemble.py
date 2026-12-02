#!/usr/bin/env python3
"""Assemble one row per growth (line-379-fixed build, E4 base) from the stored results -> dataset.json.
Sets: BASE10 (tester, run now), MT1 (morph_tests), MT2 (morph_tests2), FR (fresh_run, tester run now), TOP (README table, bars.py).
See PREREGISTRATION_C.md for the inclusion rule."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '..', '..'))  # randal_reply_n

KEYS = {'p_PP': 'conn_prob.pyramidal.to.pyramidal', 'p_IP': 'conn_prob.interneuron.to.pyramidal',
        'p_PI': 'conn_prob.pyramidal.to.interneuron', 'p_II': 'conn_prob.interneuron.to.interneuron',
        'spp_PP': 'syn_per_pair.pyramidal.to.pyramidal', 'spp_IP': 'syn_per_pair.interneuron.to.pyramidal',
        'spp_PI': 'syn_per_pair.pyramidal.to.interneuron', 'spp_II': 'syn_per_pair.interneuron.to.interneuron',
        'reach_I': 'reach_max.axon.interneuron', 'ball': 'ball_index.axon.all'}
E4 = dict(cells=116, R=120, T=30, dens=1.0, dm=0.9, W_int=0.9, attract='dendrite', D_pp=0.0175, steer='none')


def metrics(d):
    out = {}
    for k, key in KEYS.items():
        v = d.get(key)
        if isinstance(v, dict):
            out[k] = v.get('mean')
    return out


def row(set_, name, seed, src, m, **par):
    p = dict(E4); p.update(par)
    return dict(set=set_, name=name, seed=seed, source=src, params=p, m=m)


rows = []
# BASE10 + FR: tester run now
for d in sorted(os.listdir(os.path.join(H, 'tester'))):
    res = json.load(open(os.path.join(H, 'tester', d, 'results.json')))['models'][0]['metrics']
    seed = int(d[-5:])
    if d.startswith('BASE'):
        rows.append(row('BASE10', d, seed, 'tester', metrics(res)))
    elif d.startswith('FR_B1'):
        rows.append(row('FR', d, seed, 'tester', metrics(res), D_pp=0.035))
    elif d.startswith('FR_C1'):
        rows.append(row('FR', d, seed, 'tester', metrics(res), steer='pyr_groups'))
# MT1
mt1 = json.load(open(os.path.join(R, 'morph_tests', 'results.json')))['data']
for k, v in mt1.items():
    arm, seed = k.rsplit('_s', 1)
    par = {'A09': dict(dm=0.9, W_int=0.9), 'A05': dict(dm=0.5, W_int=0.5), 'A02': dict(dm=0.2, W_int=0.2),
           'A01': dict(dm=0.1, W_int=0.1), 'Bs': dict(attract='soma'), 'Bsd': dict(attract='soma+dendrite')}[arm]
    rows.append(row('MT1', k, int(seed), 'tester', metrics(v), **par))
# MT2
SIZES = {'x1': (116, 120, 30, 1.0), 'x1.5': (174, 147, 30, 1.0), 'x2': (232, 170, 30, 1.0), 'x3': (348, 200, 32, 1.0), 'ctrl': (116, 170, 30, 0.5)}
mt2 = json.load(open(os.path.join(R, 'morph_tests2', 'results.json')))['data']
for k, v in mt2.items():
    m = re.match(r'(x1\.5|x1|x2|x3|ctrl)_dm(\d\d)_s(\d+)', k)
    size, dmc, seed = m.group(1), m.group(2), int(m.group(3))
    dm = int(dmc) / 10.0
    c, Rr, T, dens = SIZES[size]
    rows.append(row('MT2', k, seed, 'tester', metrics(v), cells=c, R=Rr, T=T, dens=dens, dm=dm, W_int=dm))
# TOP: README table (bars.py). p = Pyr->Pyr p; reach ~ interneuron axon extent (bars.py, not identical to tester reach)
TOP = [  # name, seed, W_int, steer, D_pp, p_PP, spp_PP, spp_IP, spp_PI, reach
    ('baseline', 33333, 0.9, 'none', 0.0175, .280, 1.98, 4.35, 3.40, 140), ('A0', 33333, 0.9, 'none', 0.0175, .280, 2.01, 4.31, 3.37, 140),
    ('A1', 33333, 0.3, 'none', 0.0175, .279, 2.03, 2.55, 3.36, 204), ('A2', 33333, 0.6, 'none', 0.0175, .279, 2.00, 3.42, 3.40, 157),
    ('A3', 33333, 1.0, 'none', 0.0175, .279, 2.04, 4.69, 3.42, 138), ('A4', 33333, 0.6, 'int_groups', 0.0175, .279, 2.05, 3.00, 3.30, 172),
    ('A5', 33333, 1.0, 'int_groups', 0.0175, .278, 2.00, 4.47, 3.41, 149),
    ('baseline', 44444, 0.9, 'none', 0.0175, .278, 2.07, 4.51, 4.39, 132),
    ('A1', 44444, 0.3, 'none', 0.0175, .283, 2.03, 2.69, 4.39, 195), ('A2', 44444, 0.6, 'none', 0.0175, .279, 2.05, 3.60, 4.49, 151),
    ('A3', 44444, 1.0, 'none', 0.0175, .281, 2.05, 5.16, 4.39, 129), ('A4', 44444, 0.6, 'int_groups', 0.0175, .291, 2.01, 3.03, 3.97, 179),
    ('A5', 44444, 1.0, 'int_groups', 0.0175, .278, 2.03, 4.14, 4.48, 155),
    ('B1', 33333, 0.9, 'none', 0.035, .391, 2.93, None, None, None), ('B1', 44444, 0.9, 'none', 0.035, .384, 2.94, None, None, None),
    ('B2', 33333, 0.9, 'none', 0.05, .446, 3.63, None, None, None), ('B2', 44444, 0.9, 'none', 0.05, .439, 3.71, None, None, None),
]
for n, s, W, st, D, p, spp, sip, spi, rch in TOP:
    m = {'p_PP': p, 'spp_PP': spp}
    if sip is not None:
        m.update(spp_IP=sip, spp_PI=spi, reach_I_bars=rch)
    rows.append(row('TOP', '%s_s%d' % (n, s), s, 'bars.py README', m, W_int=W, steer=st, D_pp=D))
json.dump(rows, open(os.path.join(H, 'dataset.json'), 'w'), indent=1)
from collections import Counter
print(len(rows), Counter(r['set'] for r in rows))
