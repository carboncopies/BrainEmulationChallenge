"""Python stand-in for the NES LIFC cell used in c02 (step 7).
Copies NES master dee7ee406 rules: ExpEulerCm update, ResetMethod 'Onset' (Vm -> Vreset on the update after a spike),
absolute refractory (no spike check), per-pair conductance g = min(gpeak, w*gpeak*sum_k kernel(t - delay - t_k)),
kernel normalised to peak 1 (difference of exponentials), onset delay per (source, target) pair.
Vectorised over trials: each trial is simulated independently (trial spacing 120 ms >> kernel and membrane decay).
"""
import numpy as np

VREST, VTH, VRESET, VSPIKE = -70.0, -50.0, -55.0, -50.0 + 30.0
GL, CM, TREF = 10.0, 100.0, 2.0          # nS (R 100 MOhm), pF, ms
RISE, DECAY, EAMPA = 0.5, 3.0, 0.0


def norm(r=RISE, d=DECAY):
    tp = r * d / (d - r) * np.log(d / r)
    return np.exp(-tp / d) - np.exp(-tp / r)


NORM = norm()


def kern(dt):
    """Normalised AMPA kernel, 0 for dt < 0. dt array (ms)."""
    out = np.where(dt >= 0, np.exp(-np.maximum(dt, 0) / DECAY) - np.exp(-np.maximum(dt, 0) / RISE), 0.0)
    return out / NORM


def simulate(inputs, T, dt=0.1, w=1.0):
    """inputs: list of (spike_times[n_trials, n_spk] (nan = none), gpeak_nS, delay_ms).
    Each entry is one (source, target) pair. Returns spike times list per trial (ms)."""
    n = inputs[0][0].shape[0]
    t_grid = np.arange(0, T, dt)
    V = np.full(n, VREST); last = np.full(n, -1e9); since = np.full(n, 10 ** 6)
    spikes = [[] for _ in range(n)]
    for t in t_grid[1:]:
        g_tot = np.full(n, float(GL)); gE = np.full(n, float(GL * VREST))
        for st, gp, dl in inputs:
            k = np.nansum(kern(t - dl - st), axis=1)
            g = np.minimum(gp, w * gp * k)
            g_tot += g; gE += g * EAMPA
        # Onset reset: on the first update after a spike, Vm -> Vreset
        V = np.where(since == 1, VRESET, V)
        Einf = gE / g_tot
        V = Einf + (V - Einf) * np.exp(-dt / (CM / g_tot))
        can = t >= last + TREF
        fire = can & (V >= VTH)
        for i in np.nonzero(fire)[0]:
            spikes[i].append(t)
        last = np.where(fire, t, last); V = np.where(fire, VSPIKE, V)
        since = np.where(fire, 0, since) + 1
    return spikes


def single_epsp_peak(g, dt=0.1):
    st = np.array([[5.0]]); T = 40
    t_grid = np.arange(0, T, dt); V = VREST; pk = VREST
    for t in t_grid[1:]:
        gg = min(g, g * kern(np.array([t - 1.0 - st[0, 0]]))[0])
        gt = GL + gg; Einf = (GL * VREST) / gt
        V = Einf + (V - Einf) * np.exp(-dt / (CM / gt)); pk = max(pk, V)
    return pk - VREST
