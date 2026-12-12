"""Step 7: run the preregistered protocol on the stand-in for every build; writes predictions JSON.
Usage: python3 design.py <G_arm> <G_lin> <noise_rate_hz> <noise_g_nS> <n_noise_src> <outdir> [reps]"""
import sys, os, json, numpy as np
import standin as S
sys.path.insert(0, '..')
from protocol import make_trials, BUILDS, response_window, cond_name, all_noise

S.GL, S.CM = 40.0, 100.0   # R 25 MOhm, tau_m 2.5 ms (declared design choice, step 7)
G, GN, RATE, GNZ, NSRC, OUT = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
REPS = int(sys.argv[7]) if len(sys.argv) > 7 else 30
TR = 120.0


res = {}
for seed in (1, 2, 3):
    trials = make_trials(seed, REPS)      # list of dicts: kind, dt, tA, tB (relative to trial start, jittered; nan if absent)
    n = len(trials)
    tA = np.array([[t['tA']] for t in trials]); tB = np.array([[t['tB']] for t in trials])
    NZ = all_noise(seed, n, RATE, NSRC)
    for b, cells in BUILDS.items():
        sp = [[] for _ in range(n)]
        for ci, cell in enumerate(cells):
            g = GN if cell['g'] == 'GN' else G
            nz = [(a, GNZ, 1.0) for a in NZ[(b, ci)]]
            arms = ([(tA, g, cell['dA'])] if cell['dA'] is not None else []) + ([(tB, g, cell['dB'])] if cell['dB'] is not None else [])
            for i, s in enumerate(S.simulate(arms + nz, TR)): sp[i] += s
        res.setdefault(str(seed), {})[b] = [i * TR + x for i, s in enumerate(sp) for x in s]
    tj = [dict(id=i, t_on_ms=i * TR, arm=b, condition=cond_name(t), expected=None, readout=[b], meta=dict(tA=t['tA'], tB=t['tB']))
          for i, t in enumerate(trials) for b in BUILDS]
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(trials=tj), open('%s/trials_s%d.json' % (OUT, seed), 'w'))
    json.dump(res[str(seed)], open('%s/spikes_s%d.json' % (OUT, seed), 'w'))
    print('seed', seed, 'done', flush=True)
json.dump(dict(G=G, GN=GN, rate=RATE, gnz=GNZ, nsrc=NSRC, gl=S.GL, cm=S.CM, vreset=S.VRESET), open(OUT + '/design_params.json', 'w'))
