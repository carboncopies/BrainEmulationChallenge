#!/usr/bin/env python3
"""ADDENDUM 12 (= plan ADDENDUM 7) mechanical freeze: refit theta (ML, slope k = 2 nS fixed as in overnight/add7/model.py) on the u1 + u2 raw files, then
T* = argmax over T in {31.0, 31.5, ..., 34.0} of the predicted confirm pass probability (same cascade model and pass formula as add7/model.py, run on the f1 member matrix).
Data for the fit: every uncued member of every 25 % and 50 % event of u1 and u2: x = cued input (sum of programmed AMPA+NMDA from the cued members, nS, from the run's own programmed matrix), y = spike within 10 ms of onset (direct firing; interneurons are off in these runs).
usage: refit7.py runU1/raw.json runU2/raw.json [out.json]"""
import sys, json, numpy as np
from math import comb
def load(fn):
    d = json.load(open(fn)); mem = d['members']; idx = {m: i for i, m in enumerate(mem)}; K = len(mem); W = np.zeros((K, K))
    for rec in ('ampa', 'nmda'):
        for a, b, w in d['programmed'].get(rec, []):
            if a in idx and b in idx: W[idx[a], idx[b]] += w
    return d, mem, idx, W
def pf(x, th, k): return 1 / (1 + np.exp(-(x - th) / k))
FIT_KINDS = ('p25',)   # v2: direct firing is only separable from cascades in 25 % events (v1 included 50 % events, where almost every uncued member fires through the cascade within 10 ms)
rows = []
for fn in sys.argv[1:3]:
    d, mem, idx, W = load(fn); sp = {int(k): np.array(v) for k, v in d['spikes'].items()}
    for ev in d['events']:
        if ev['kind'] not in FIT_KINDS: continue
        t0 = ev['t']; c = np.zeros(len(mem)); c[[idx[x] for x in ev['cue']]] = 1; cin = c @ W
        for m in mem:
            if m in ev['cue']: continue
            s = sp.get(m, np.array([])); rows.append((cin[idx[m]], bool(((s >= t0) & (s < t0 + 10)).any()), ev['kind']))
x = np.array([r[0] for r in rows]); y = np.array([r[1] for r in rows], float); k = 2.0
ths = np.arange(18.0, 36.01, 0.25); ll = []
for th in ths:
    p = np.clip(pf(x, th, k), 1e-9, 1 - 1e-9); ll.append(float((y * np.log(p) + (1 - y) * np.log(1 - p)).sum()))
ll = np.array(ll); th_hat = float(ths[ll.argmax()]); print('n obs', len(x), 'fired', int(y.sum()), 'theta_hat', th_hat, 'max loglik', round(ll.max(), 2), 'theta within 2 loglik units:', float(ths[ll >= ll.max() - 2].min()), float(ths[ll >= ll.max() - 2].max()))
rng = np.random.default_rng(7)
d, mem, idx, W = load('runs/G300W_f1_ON27F/raw_G300W_f1_ON27F.json'); K = len(mem)   # T 41 matrix; scale s = T / 41
def run_ev(frac, s, th, n):
    leak = 0; comp = 0
    for _ in range(n):
        cue = rng.choice(K, int(frac * K), replace=False); act = np.zeros(K, bool); act[cue] = True
        for it in range(6):
            p = pf((act.astype(float) @ W) * s, th, k); new = (~act) & (rng.random(K) < p)
            if not new.any(): break
            act |= new
        leak += (act.sum() - len(cue)) >= 1; comp += act.sum() >= 0.75 * K
    return leak / n, comp / n
res = {}
for T in np.arange(31.0, 34.01, 0.5):
    s = T / 41.0; l25, _ = run_ev(0.25, s, th_hat, 3000); _, c50 = run_ev(0.5, s, th_hat, 800); _, c75 = run_ev(0.75, s, th_hat, 300)
    p50 = sum(comb(6, j) * c50 ** j * (1 - c50) ** (6 - j) for j in range(3, 7)); p75 = sum(comb(6, j) * c75 ** j * (1 - c75) ** (6 - j) for j in range(5, 7))
    res[float(T)] = dict(leak_per_event=l25, P0_of_6=(1 - l25) ** 6, c50=c50, c75=c75, P_pass=(1 - l25) ** 6 * p50 * p75); print('T', T, {a: round(b, 3) for a, b in res[float(T)].items()})
Tstar = max(res, key=lambda t: (res[t]['P_pass'], -abs(t - 32.5))); print('T* =', Tstar, 'P_pass', round(res[Tstar]['P_pass'], 3))
if len(sys.argv) > 3: json.dump(dict(theta_hat=th_hat, k=k, n_obs=len(x), n_fired=int(y.sum()), Tstar=Tstar, grid=res), open(sys.argv[3], 'w'), indent=1)
