"""c02 trial protocol shared by the stand-in (offline/design.py) and the NES runner (run_nes.py).
Times are ms relative to the trial start. Trial length TRIAL_MS. Δt = t_B - t_A."""
import numpy as np

TRIAL_MS = 120.0
T_A = 40.0                    # nominal arm-A time; t_B = T_A + dt
JITTER_SD = 1.0               # ms, per input spike, per trial
WIN = (15.0, 105.0)           # one fixed count window for every trial type (needed for the count-sum linear prediction)
DTS = list(range(-20, 21))    # ms grid
BASE_DELAY = 1.0              # ms onset delay of the undelayed arm
D = 8.0                       # stamped asymmetry of the design build

# per build: list of detector cells; each cell gets arm A with onset delay dA and arm B with dB (None = not connected),
# peak conductance key g ('G' design, 'GN' suprathreshold null). Readout of a build = summed spikes of its cells.
BUILDS = {
    'R':   [dict(dA=BASE_DELAY + D,    dB=BASE_DELAY,     g='G')],
    'L':   [dict(dA=BASE_DELAY,        dB=BASE_DELAY + D, g='G')],
    'S':   [dict(dA=BASE_DELAY,        dB=BASE_DELAY,     g='G')],
    'N':   [dict(dA=BASE_DELAY + D,    dB=BASE_DELAY,     g='GN')],                 # preregistered linear-sum null (one cell)
    'N2':  [dict(dA=BASE_DELAY + D,    dB=None, g='GN'), dict(dA=None, dB=BASE_DELAY, g='GN')],  # DEVIATION D2: sum of two channels
    'R12': [dict(dA=BASE_DELAY + 12.0, dB=BASE_DELAY,     g='G')],
}


def make_trials(seed, reps=30, n_single=30, n_blank=60):
    rs = np.random.RandomState(seed)
    tr = [dict(kind='pair', dt=dt) for dt in DTS for _ in range(reps)]
    tr += [dict(kind='A', dt=None)] * n_single + [dict(kind='B', dt=None)] * n_single + [dict(kind='blank', dt=None)] * n_blank
    tr = [dict(x) for x in tr]
    rs.shuffle(tr)
    for t in tr:
        tA = T_A if t['kind'] in ('pair', 'A') else np.nan
        tB = (T_A + (t['dt'] if t['kind'] == 'pair' else 0.0)) if t['kind'] in ('pair', 'B') else np.nan
        t['tA'] = float(tA + rs.normal(0, JITTER_SD)) if np.isfinite(tA) else np.nan
        t['tB'] = float(tB + rs.normal(0, JITTER_SD)) if np.isfinite(tB) else np.nan
    return tr


def response_window(t):
    return WIN


def cond_name(t):
    return 'dt=%+d' % t['dt'] if t['kind'] == 'pair' else t['kind']


NOISE = dict(rate_hz=100.0, g_nS=2.0, n_src=4, dead_ms=3.0, delay_ms=1.0)


def noise_trains(rs, n, T, rate, dead=3.0):
    """Poisson spikes with dead time, per trial (times relative to trial start), padded with nan. rate Hz."""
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
    """Noise arrays for every (build, cell, source), drawn in the same order as offline/design.py."""
    rate = rate or NOISE['rate_hz']; n_src = n_src or NOISE['n_src']
    rs = np.random.RandomState(100 + seed); out = {}
    for b, cells in BUILDS.items():
        for ci, _ in enumerate(cells):
            out[(b, ci)] = [noise_trains(rs, n, TRIAL_MS, rate) for _ in range(n_src)]
    return out
