"""Python stand-in for the NES LIFC cell (c02 standin generalised to several receptor types).
Copies NES master dee7ee406: ExpEulerCm update, ResetMethod Onset, absolute refractory 2 ms (no spike check),
per (source, target, transmitter) pair g = min(gpeak, w*gpeak*sum_k kernel(t - delay - t_k)), kernel = difference of
exponentials normalised to peak 1, each receptor's own reversal (Neuron.cpp:58). Vectorised over trials."""
import numpy as np

VREST, VTH, VRESET, VSPIKE = -70.0, -50.0, -55.0, -20.0
GL, CM, TREF = 40.0, 100.0, 2.0          # nS (R 25 MOhm, c02 cell), pF, ms
AMPA = dict(E=0.0, rise=0.5, decay=3.0)
GABA = dict(E=-70.0, rise=0.5, decay=10.0)


def _norm(r, d):
    tp = r * d / (d - r) * np.log(d / r)
    return np.exp(-tp / d) - np.exp(-tp / r)


def kern(dt, r, d):
    x = np.maximum(dt, 0)
    return np.where(dt >= 0, np.exp(-x / d) - np.exp(-x / r), 0.0) / _norm(r, d)


def simulate(inputs, T, dt=0.1, w=1.0, record_vm=False):
    """inputs: list of dicts st [n_trials, n_spk] (nan = none), g, delay, E, rise, decay.
    Returns (spikes per trial, Vm [n_trials, steps] or None)."""
    n = inputs[0]['st'].shape[0]
    t_grid = np.arange(0, T, dt)
    V = np.full(n, VREST); last = np.full(n, -1e9); since = np.full(n, 10 ** 6)
    spikes = [[] for _ in range(n)]
    vm = np.zeros((n, len(t_grid))) if record_vm else None
    if record_vm: vm[:, 0] = VREST
    for j, t in enumerate(t_grid[1:], 1):
        g_tot = np.full(n, float(GL)); gE = np.full(n, float(GL * VREST))
        for p in inputs:
            k = np.nansum(kern(t - p['delay'] - p['st'], p['rise'], p['decay']), axis=1)
            g = np.minimum(p['g'], w * p['g'] * k)
            g_tot += g; gE += g * p['E']
        V = np.where(since == 1, VRESET, V)
        Einf = gE / g_tot
        V = Einf + (V - Einf) * np.exp(-dt / (CM / g_tot))
        can = t >= last + TREF
        fire = can & (V >= VTH)
        for i in np.nonzero(fire)[0]:
            spikes[i].append(t)
        last = np.where(fire, t, last); V = np.where(fire, VSPIKE, V)
        since = np.where(fire, 0, since) + 1
        if record_vm: vm[:, j] = V
    return spikes, vm


def to_array(spk):
    m = max(1, max(len(s) for s in spk))
    a = np.full((len(spk), m), np.nan)
    for i, s in enumerate(spk): a[i, :len(s)] = s
    return a


def rec(st, g, delay, kind):
    k = AMPA if kind == 'AMPA' else GABA
    return dict(st=st, g=float(g), delay=float(delay), E=k['E'], rise=k['rise'], decay=k['decay'])
