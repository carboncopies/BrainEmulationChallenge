"""Scan 1: interneuron drive (spike count, latency) and excitatory drive G_E (A-alone count) on the c02 cell."""
import numpy as np, sys
sys.path.insert(0, '.'); import standin as S
n = 200; rs = np.random.RandomState(0)
st = (40 + rs.normal(0, 1, n))[:, None]
print('G   nspk_mean  rate  latency_med(ms from input)')
for G in [24, 26, 27, 28, 30, 33, 36, 40]:
    spk, _ = S.simulate([S.rec(st, G, 1.0, 'AMPA')], 80)
    c = np.array([len(s) for s in spk]); lat = np.array([s[0] - st[i, 0] for i, s in enumerate(spk) if s])
    print(G, c.mean().round(2), (c > 0).mean().round(3), np.median(lat).round(2) if len(lat) else None, np.percentile(lat, [5, 95]).round(2) if len(lat) else '')
