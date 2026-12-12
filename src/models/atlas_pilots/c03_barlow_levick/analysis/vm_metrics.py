"""C6: somatic IPSP metrics from Vm traces of B-only flashes (noise off).
metrics(t, vm, t_flash): baseline = mean Vm in the 5 ms before the flash; trace d = vm - baseline after the flash;
amplitude = min(d) (mV, negative = hyperpolarising); latency = first time d <= 10 % of amplitude (ms after flash);
rise_10_90 = time from 10 % to 90 % of amplitude."""
import numpy as np


def metrics(t, vm, t_flash, win=60.0):
    t = np.asarray(t); vm = np.asarray(vm)
    pre = (t >= t_flash - 5) & (t < t_flash); post = (t >= t_flash) & (t < t_flash + win)
    base = vm[pre].mean(); d = vm[post] - base; tt = t[post] - t_flash
    k = int(np.argmin(d)); amp = d[k]
    if amp > -1e-3: return dict(amplitude_mV=float(amp), latency_ms=None, rise_10_90_ms=None, t_peak_ms=None)
    i10 = int(np.argmax(d[:k + 1] <= 0.1 * amp)); i90 = int(np.argmax(d[:k + 1] <= 0.9 * amp))
    return dict(amplitude_mV=round(float(amp), 4), latency_ms=round(float(tt[i10]), 2), rise_10_90_ms=round(float(tt[i90] - tt[i10]), 2),
                t_peak_ms=round(float(tt[k]), 2))


def summarise(per_trial):
    out = {}
    for key in ('amplitude_mV', 'latency_ms', 'rise_10_90_ms', 't_peak_ms'):
        v = [m[key] for m in per_trial if m[key] is not None]
        out[key] = dict(mean=round(float(np.mean(v)), 4), sd=round(float(np.std(v)), 4), n=len(v)) if v else None
    return out
