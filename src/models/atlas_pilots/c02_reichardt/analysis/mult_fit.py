"""Report-only (PREREG C2 caveat): correlation of R(dt) with the overlap of the two
arm conductance kernels at the cell, from stamped delays; jitter sigma 1 ms per input."""
import json, sys, numpy as np
S = json.load(open(sys.argv[1]))  # score.json (pooled)
tr, td = 0.5, 3.0
t = np.arange(0, 60, 0.01)
k = np.exp(-t/td) - np.exp(-t/tr); k /= k.max()
def g(shift):  # kernel starting at shift
    return np.interp(t - shift, t, k, left=0, right=0)
T = S['table']
out = {}
for arm, dA in (('R', 9), ('R12', 13)):
    dts = list(range(-20, 21))
    M = []
    for dt in dts:
        # jitter: average over relative-timing noise N(0, sqrt2)
        offs = np.linspace(-4, 4, 41) * 1.0
        w = np.exp(-offs**2 / (2 * 2.0)); w /= w.sum()
        m = sum(wi * np.trapz(g(5 + dA) * g(5 + dt + 1 + o), t) for o, wi in zip(offs, w))
        M.append(m)
    r = np.array([T[arm]['dt=%+d' % d]['mean_count'] for d in dts])
    M = np.array(M)
    out[arm] = {'pearson_r': float(np.corrcoef(M, r)[0, 1]),
                'argmax_overlap_dt': int(dts[int(M.argmax())]),
                'argmax_response_dt': int(dts[int(r.argmax())]),
                'fwhm_overlap_ms': float((M >= M.max()/2).sum()),
                'fwhm_response_ms': float((r >= r.max()/2).sum())}
json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out, indent=1))
