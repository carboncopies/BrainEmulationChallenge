"""c03 trial protocol, shared by the stand-in (offline/) and the NES runner (run_nes.py).
Times in ms relative to trial start. dt = t_B - t_A in the paired grid; preferred direction A->B (dt > 0)."""
import json, os
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
TRIAL_MS = 120.0
T0 = 40.0                    # nominal first-flash time
JITTER_SD = 1.0
WIN = (15.0, 105.0)
DTS = list(range(-20, 21))
STEP = 8.0                   # array step between positions
ARR = {                      # array conditions: nominal times of A, B, C (nan = absent)
    'arr_pref':     (T0, T0 + STEP, T0 + 2 * STEP),
    'arr_null':     (T0 + 2 * STEP, T0 + STEP, T0),
    'arr_null_int': (T0 + 2 * STEP, np.nan, T0),
    'arr_pref_int': (T0, np.nan, T0 + 2 * STEP),
}

# Design values live in design.json (written by offline/design.py, frozen in PREREG_design.md).
def design():
    return json.load(open(os.path.join(H, 'design.json')))

# Output cells: excitatory source arm, inhibitory interneuron (None = none), GABA stamped delay key, G_I key.
OUTPUTS = {
    'V':   [dict(E='A', I='IN_B', dI='dI8',  gI='GI')],
    'V12': [dict(E='A', I='IN_B', dI='dI12', gI='GI')],
    'Vh':  [dict(E='A', I='IN_B', dI='dI8',  gI='GMOD')],
    'E0':  [dict(E='A', I=None,   dI=None,   gI=None)],
    'ARR': [dict(E='A', I='IN_B', dI='dI8',  gI='GI'),     # U1
            dict(E='B', I='IN_C', dI='dI8',  gI='GI')],    # U2
    # DEVIATION D1 (DEVIATIONS.md, before any sim): veto-centred builds, dI from the rule in PREREG_design.md
    'Vc':   [dict(E='A', I='IN_B', dI='dIc',   gI='GI')],
    'V12c': [dict(E='A', I='IN_B', dI='dI12c', gI='GI')],
    'ARRc': [dict(E='A', I='IN_B', dI='dIc',   gI='GI'),
             dict(E='B', I='IN_C', dI='dIc',   gI='GI')],
}
INTERNEURONS = {'IN_B': 'B', 'IN_C': 'C'}
ARMS = ['A', 'B', 'C']


def make_trials(seed, reps=30, n_single=30, n_blank=60, n_arr=30):
    rs = np.random.RandomState(seed)
    tr = [dict(kind='pair', dt=dt) for dt in DTS for _ in range(reps)]
    tr += [dict(kind=k, dt=None) for k in ('A', 'B', 'C') for _ in range(n_single)]
    tr += [dict(kind='blank', dt=None) for _ in range(n_blank)]
    tr += [dict(kind=k, dt=None) for k in ARR for _ in range(n_arr)]
    rs.shuffle(tr)
    for t in tr:
        k = t['kind']
        if k == 'pair': nom = (T0, T0 + t['dt'], np.nan)
        elif k in ('A', 'B', 'C'): nom = tuple(T0 if a == k else np.nan for a in ARMS)
        elif k == 'blank': nom = (np.nan, np.nan, np.nan)
        else: nom = ARR[k]
        for a, x in zip(ARMS, nom):
            t['t' + a] = float(x + rs.normal(0, JITTER_SD)) if np.isfinite(x) else np.nan
    return tr


def cond_name(t):
    return 'dt=%+d' % t['dt'] if t['kind'] == 'pair' else t['kind']


NOISE = dict(rate_hz=100.0, g_nS=2.0, n_src=4, dead_ms=3.0, delay_ms=1.0)


def noise_trains(rs, n, T, rate, dead=3.0):
    out = []
    for _ in range(n):
        t, l = rs.exponential(1000.0 / rate), []
        while t < T:
            l.append(t); t += dead + rs.exponential(1000.0 / rate)
        out.append(l)
    m = max(1, max(len(x) for x in out))
    a = np.full((n, m), np.nan)
    for i, x in enumerate(out): a[i, :len(x)] = x
    return a


def all_noise(seed, n, rate=None, n_src=None):
    """Noise per (build, cell, source); drawn in fixed order. Interneurons get none."""
    rate = rate or NOISE['rate_hz']; n_src = n_src or NOISE['n_src']
    rs = np.random.RandomState(100 + seed); out = {}
    for b, cells in OUTPUTS.items():
        for ci, _ in enumerate(cells):
            out[(b, ci)] = [noise_trains(rs, n, TRIAL_MS, rate) for _ in range(n_src)]
    return out
