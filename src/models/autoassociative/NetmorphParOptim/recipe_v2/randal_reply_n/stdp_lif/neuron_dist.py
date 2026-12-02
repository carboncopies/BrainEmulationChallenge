"""Per-cell neuron parameter distribution for pyramidal cells 0-95 (NEURON_PARAM_DISTRIBUTION.md, arm V).
Means = the model's build values (so the network-level firing requirement stays calibrated); spreads as tabled there.
Deterministic per model key. Interneurons (96-115) are not changed."""
import zlib, numpy as np
NP = 96

def _ln(rs, mean, cv, n):     # lognormal with given mean and coefficient of variation
    s2 = np.log(1 + cv * cv); return rs.lognormal(np.log(mean) - s2 / 2, np.sqrt(s2), n)

SPEC = {   # field: (kind, mean, spread, lo, hi)
    'Vrest':      ('norm', -70.0, 1.5, -73.0, -67.0),
    'Vth':        ('norm', -50.0, 2.0, -54.0, -46.0),
    'Rm':         ('logn', 100.0, 0.20, 60.0, 160.0),
    'Cm':         ('logn', 100.0, 0.15, 70.0, 140.0),
    'Refr':       ('unif', 1.5, 3.0, 1.5, 3.0),
    'reset_gap':  ('unif', 2.0, 8.0, 2.0, 8.0),      # Vreset = Vth - gap, ResetMethod AFTER
    'fAHP_g':     ('logn', 3.0, 0.25, 1.5, 5.0),
    'fAHP_decay': ('norm', 30.0, 6.0, 20.0, 45.0),
    'sAHP_g':     ('logn', 1.0, 0.40, 0.3, 2.5),
    'sAHP_decay': ('logn', 300.0, 0.30, 150.0, 600.0),
}

def draw(key):
    rs = np.random.RandomState(zlib.crc32(('stdp_lif-neuron-' + key).encode()) & 0x7fffffff); v = {}
    for f, (kind, a, b, lo, hi) in SPEC.items():
        x = rs.normal(a, b, NP) if kind == 'norm' else _ln(rs, a, b, NP) if kind == 'logn' else rs.uniform(a, b, NP)
        v[f] = np.clip(x, lo, hi)
    out = {f: v[f] for f in ('Vrest', 'Vth', 'Rm', 'Cm', 'Refr', 'fAHP_g', 'fAHP_decay', 'sAHP_g', 'sAHP_decay')}
    out['fAHP_gmax'] = out['fAHP_g'] * 5.0 / 3.0      # build ratio max/per-spike kept
    out['sAHP_gmax'] = out['sAHP_g'] * 2.0
    out['Vreset'] = v['Vth'] - v['reset_gap']
    out['ResetMethod'] = np.full(NP, 2)                # AFTER: reset to Vreset (TOVM ignores Vreset)
    out['AT_floor'] = v['Vth'].copy()                  # build: floor = Vth
    return out

def summary(key):
    d = draw(key); return {f: dict(mean=round(float(a.mean()), 3), sd=round(float(a.std()), 3), min=round(float(a.min()), 3), max=round(float(a.max()), 3)) for f, a in d.items()}

if __name__ == '__main__':
    import json
    for k in ('s66666', 's77777'): print(k, json.dumps(summary(k)))
    # firing requirement proxy: brief-volley charge needed ~ Cm*(Vth-Vrest); relative spread
    d = draw('s66666'); q = d['Cm'] * (d['Vth'] - d['Vrest']); print('Cm*(Vth-Vrest) rel to build: mean %.3f sd %.3f min %.3f max %.3f' % ((q / 2000).mean(), (q / 2000).std(), (q / 2000).min(), (q / 2000).max()))
