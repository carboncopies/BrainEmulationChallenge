"""Shove-and-wiggle optimiser, global-knob phase: 4 log-scales (Pyr axon, Pyr dendrite, Int axon, Int dendrite) of the template arbors, per placed network, cross-entropy-style rounds (batches evaluated in parallel, <=12 procs)."""
import sys, json, time, numpy as np
from multiprocessing import Pool
from place import *; from contacts import *; from metrics import *
SEEDS = [(101, 's16180'), (102, 's44444'), (103, 's77777')]
LO = np.log([0.7, 0.8, 0.7, 0.8]); HI = np.log([1.5, 1.25, 3.0, 1.25])   # Pyr axon, Pyr dendrite, Int axon, Int dendrite
SC = dict(p_pp=0.05, spp_ip=1.0, reach_int_ax=100., ball_ax_pyr=1., ball_ax_int=1., ball_de_pyr=1., ball_de_int=1.)
def net(seed, src):
    rs = np.random.RandomState(seed); cells, d = library(src); pos = random_soma_positions(rs, [c['soma_r'] for c in cells]); yaw = rs.rand(len(cells)) * 2 * np.pi; return cells, pos, yaw
_N = {}
def evalx(a):
    seed, src, x = a
    if seed not in _N: _N[seed] = net(seed, src)
    cells, pos, yaw = _N[seed]; ty = np.array([c['type'] for c in cells]); s = np.exp(x); sa = np.where(ty == 'pyramidal', s[0], s[2]); sd = np.where(ty == 'pyramidal', s[1], s[3])
    t0 = time.time(); sc, sk, p0, p1, ct, soma, sr = assemble(cells, pos, yaw, sa, sd); pre, post, xyz = model_contacts2(sc, sk, p0, p1, ct)
    o = evaluate(sc, sk, p0, p1, ct, soma, sr, pre, post, xyz); o['secs'] = time.time() - t0; v = violations(o)
    score = sum(v[k] / SC[k] for k in v) + 0.1 * np.abs(x).sum(); return o, v, float(score)
if __name__ == '__main__':
    rs = np.random.RandomState(0); best = {s: dict(x=np.zeros(4), score=1e9) for s, _ in SEEDS}; hist = {s: [] for s, _ in SEEDS}; width = (HI - LO) / 2; t0 = time.time(); nb = 16
    for rnd in range(7):
        jobs = []
        for s, src in SEEDS:
            xs = [np.zeros(4)] if rnd == 0 else []
            while len(xs) < nb:
                c = rs.uniform(LO, HI) if rnd == 0 else np.clip(best[s]['x'] + rs.randn(4) * width * 0.5 ** rnd * 0.6, LO, HI); xs.append(c)
            jobs += [(s, src, x) for x in xs]
        with Pool(12) as p: out = p.map(evalx, jobs, chunksize=1)
        for (s, src, x), (o, v, sc_) in zip(jobs, out):
            hist[s].append(dict(x=x.tolist(), o=o, v=v, score=sc_))
            if sc_ < best[s]['score']: best[s] = dict(x=x, score=sc_, o=o, v=v)
        print('round', rnd, '%.0fs' % (time.time() - t0), {s: round(best[s]['score'], 3) for s in best}, flush=True)
    json.dump({str(s): dict(best=dict(x=np.exp(b['x']).tolist(), score=b['score'], o=b['o'], v=b['v']), hist=hist[s]) for s, b in best.items()}, open('opt_global.json', 'w'))
    for s, b in best.items(): print(s, 'scales PA,PD,IA,ID', np.round(np.exp(b['x']), 2), 'viol', {k: round(v, 3) for k, v in b['v'].items() if v > 0}, {k: round(b['o'][k], 3) for k in ('p_pp', 'spp_ip', 'reach_int_ax', 'ball_ax_pyr', 'ball_ax_int', 'ball_de_pyr', 'ball_de_int', 'len_int_ax', 'secs')})
