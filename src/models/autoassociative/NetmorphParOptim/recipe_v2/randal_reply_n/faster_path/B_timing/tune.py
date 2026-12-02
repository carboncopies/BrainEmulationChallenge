"""Automatic timing tuner (PREREGISTRATION_B.md). Inner loop = rnt.sim2 (reduced model, real interneurons, NES pair caps).
usage: tune.py METHOD KEY SEED [BUDGET]     METHOD in cma | sobolnm | decomp ; KEY s66666 | s77777
Writes runs/<METHOD>_<KEY>_<SEED>.json (+ .jsonl eval log). Knobs are all NES-implementable by model-file copy (run_tune_nes.py)."""
import sys, os, json, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rnt, timing as T

# name, lo, hi, default (= grown model / stored recipe), block  (bounds: PREREGISTRATION_B.md section 3)
KNOBS = [('Vth', -52.0, -47.0, -50.0, 'B1'), ('Rm', 80.0, 200.0, 100.0, 'B1'),
         ('w_pi', 0.2, 0.4, 0.2, 'B2'), ('gdelay', 0.5, 2.0, 1.0, 'B2'),
         ('sahp_g', 0.5, 3.0, 1.0, 'B3'), ('fahp_s', 0.5, 2.0, 1.0, 'B3'), ('gaba_f', 1.0, 2.0, 1.0, 'B3'), ('gaba_decay', 3.3, 10.0, 10.0, 'B3'),
         ('sahp_decay', 300.0, 3000.0, 300.0, 'B4')]
NAMES = [k[0] for k in KNOBS]; LO = np.array([k[1] for k in KNOBS]); HI = np.array([k[2] for k in KNOBS]); DEFX = np.array([k[3] for k in KNOBS])
TG = json.load(open(os.path.join(HERE, 'targets.json')))
OBJ_BLOCK = {'complete': 'B1', 'silent': 'B1', 'lat_pyr': 'B1', 'lat_int': 'B2', 'dur': 'B3', 'spk': 'B3', 'burst': 'B3', 'isi': 'B3', 'recovery': 'B4'}
BLOCK_OBJ = {'B1': ['complete', 'silent', 'lat_pyr'], 'B2': ['lat_int'], 'B3': ['dur', 'spk', 'burst', 'isi', 'complete', 'silent'], 'B4': ['recovery', 'dur']}
TSIM = 1000.0

def to_x(u): return LO + np.clip(u, 0, 1) * (HI - LO)
def to_u(x): return (np.asarray(x) - LO) / (HI - LO)

_ev = {}
def events(key, which='tune'):
    if (key, which) not in _ev:
        b = rnt.build(key); cl, meta = rnt.events_for(key, b['A'])
        if which == 'tune':   # fixed subset (first in run_pl order): full + 3 p75 + 3 p25 + 2 p1
            take = {'full': 1, 'p75': 3, 'p25': 3, 'p1': 2}; sel = []
            for i, m in enumerate(meta):
                if take.get(m['kind'], 0) > 0: sel.append(i); take[m['kind']] -= 1
        else: sel = list(range(len(meta)))
        _ev[(key, which)] = ([cl[i] for i in sel], [meta[i] for i in sel])
    return _ev[(key, which)]

STRESS = float(os.environ.get('BT_STRESS', '1.0')); ROBUST = os.environ.get('BT_ROBUST') == '1'   # post hoc (DEVIATIONS_B 3): scale member->member AMPA/NMDA (pair caps kept)
def simulate(key, x, which='tune', record_v=17, stress=None):
    p = dict(zip(NAMES, x)); st = STRESS if stress is None else stress
    b = rnt.build(key, f_gaba=p['gaba_f'], w_pi=p['w_pi'], r=1.0)
    if st != 1.0:
        b = dict(b); b['XA'] = b['XA'].copy(); b['XNs'] = b['XNs'].copy(); b['XA'][:17, :17] *= st; b['XNs'][:17, :17] *= st
    cv = rnt.cellvec(17, 20, pyr=dict(Vth=p['Vth'], ATfloor=p['Vth'], Rm=p['Rm'], fahp=(2.5, 30., 3. * p['fahp_s'], 5. * p['fahp_s']),
                                       sahp=(30., p['sahp_decay'], p['sahp_g'], 2. * p['sahp_g'])))
    cl, meta = events(key, which)
    ras, vm = rnt.sim2(b, cl, cv, gaba=(0.5, p['gaba_decay']), gdelay=p['gdelay'], T=TSIM, dt=0.1, record_v=record_v)
    return T.from_rnt(ras, meta, dt=0.1, vm=vm)

def objectives(rows):
    """objective values from per-event metrics (definitions: PREREGISTRATION_B.md section 2)."""
    k = lambda kinds: [m for ev, m in rows if ev['kind'] in kinds]
    p75 = k(('p75',)); small = k(('p25', 'p1')); comp = [m for m in k(('p75', 'full')) if m['last_member'] == m['last_member']]
    med = lambda v: float(np.nanmedian(v)) if len(v) and not np.all(np.isnan(v)) else float('nan')
    o = {}
    o['complete'] = float(np.mean([m['complete'] for m in p75])) if p75 else float('nan')
    o['silent'] = float(sum(m['recruit_frac'] > 0 for m in small))            # number of small-cue events that recruit a non-cue member
    o['lat_pyr'] = med([m['lat_pyr_med'] for m in p75])
    o['dur'] = med([m['last_member'] for m in comp])
    o['spk'] = med([m['spk_per_member'] for m in p75])
    o['burst'] = med([m['first_burst_len'] for m in p75])
    o['isi'] = med([m['isi_med'] for m in p75])
    o['lat_int'] = med([m['lat_int_rel'] for m in p75])
    # not recovered inside the simulated window -> censored at the window end (lower bound), so the optimiser sees 'too slow', not 'missing'
    o['recovery'] = med([m['recovery'] if m['recovery'] == m['recovery'] else (TSIM - 5.0 - m['last_member'] if m['last_member'] == m['last_member'] else float('nan')) for m in p75])
    o['dur_max'] = float(np.nanmax([m['last_member'] for m in comp])) if comp else float('nan')
    o['supp'] = med([m['supp'] for m in p75]); o['n_int'] = med([m['n_int_fired'] for m in p75])
    return o

def violations(o):
    """normalised violation per objective (0 = inside target). NaN where a value is required -> 1 (or 10 for constraints)."""
    v = {}
    for name, t in TG['objectives'].items():
        x = o.get(name, float('nan')); lo, hi = t['range']; w = t.get('weight', 1.0)
        if x != x:
            v[name] = (0.0 if t.get('nan_ok') else 1.0) * w; continue
        sc = t.get('scale', (hi - lo) if (lo is not None and hi is not None) else 1.0)
        d = max(0.0, (lo - x) if lo is not None else 0.0, (x - hi) if hi is not None else 0.0)
        v[name] = w * d / sc
    return v

class Evaluator:
    def __init__(self, key, log_path):
        self.key = key; self.n = 0; self.cache = {}; self.best = (np.inf, None, None); self.first_success = None; self.log = open(log_path, 'w'); self.t0 = time.time()
    def __call__(self, x, block=None):
        x = np.clip(np.asarray(x, float), LO, HI); kx = tuple(np.round(x, 6))
        if kx in self.cache: o, v = self.cache[kx]
        else:
            if ROBUST:   # DEVIATIONS_B 4: worst case over stress 1.0 and 1.15 (2 rnt sims per candidate, counted as 2 evaluations)
                self.n += 2; cand = []
                for st in (1.0, 1.15):
                    o_ = objectives(simulate(self.key, x, stress=st)); v_ = violations(o_); cand.append((sum(v_.values()), o_, v_))
                _, o, v = max(cand, key=lambda c: c[0]); o = dict(o, loss_s100=cand[0][0], loss_s115=cand[1][0])
            else:
                self.n += 1; o = objectives(simulate(self.key, x)); v = violations(o)
            self.cache[kx] = (o, v)
            tot = float(sum(v.values()))
            if tot < self.best[0]: self.best = (tot, x.copy(), o)
            if tot == 0 and self.first_success is None: self.first_success = self.n
            self.log.write(json.dumps(dict(n=self.n, t=round(time.time() - self.t0, 1), x=dict(zip(NAMES, map(float, x))), loss=tot, o=o, v=v), default=float) + '\n'); self.log.flush()
        if block is None: return float(sum(v.values()))
        return float(sum(v[n] for n in BLOCK_OBJ[block] if n in v))

def cma(f, budget, seed, x0u=None, sigma=0.3):
    """minimal (mu/mu_w, lambda)-CMA-ES in the unit box (Hansen's tutorial defaults); returns when f==0 or budget used."""
    rs = np.random.RandomState(seed); d = len(LO); lam = 4 + int(3 * np.log(d)); mu = lam // 2
    w = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); mueff = 1 / (w ** 2).sum()
    cc = (4 + mueff / d) / (d + 4 + 2 * mueff / d); cs = (mueff + 2) / (d + mueff + 5); c1 = 2 / ((d + 1.3) ** 2 + mueff)
    cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((d + 2) ** 2 + mueff)); damps = 1 + 2 * max(0, np.sqrt((mueff - 1) / (d + 1)) - 1) + cs; chiN = np.sqrt(d) * (1 - 1 / (4 * d) + 1 / (21 * d * d))
    m = to_u(DEFX) if x0u is None else x0u.copy(); pc = np.zeros(d); ps = np.zeros(d); C = np.eye(d); used = 0; g = 0
    while used < budget:
        Dg, B = np.linalg.eigh(C); Dg = np.sqrt(np.maximum(Dg, 1e-20)); z = rs.randn(lam, d); y = z * Dg @ B.T; u = m + sigma * y
        fu = []
        for i in range(lam):
            fu.append(f(to_x(np.clip(u[i], 0, 1)))); used += 1
            if fu[-1] == 0 or used >= budget: return
        idx = np.argsort(fu)[:mu]; yw = w @ y[idx]; m = np.clip(m + sigma * yw, 0, 1)
        Cinvsq = B @ np.diag(1 / Dg) @ B.T; ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mueff) * Cinvsq @ yw
        g += 1; hs = np.linalg.norm(ps) / np.sqrt(1 - (1 - cs) ** (2 * g)) / chiN < 1.4 + 2 / (d + 1)
        pc = (1 - cc) * pc + hs * np.sqrt(cc * (2 - cc) * mueff) * yw
        C = (1 - c1 - cmu) * C + c1 * (np.outer(pc, pc) + (1 - hs) * cc * (2 - cc) * C) + cmu * (y[idx].T * w) @ y[idx]
        sigma *= np.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1)); sigma = min(sigma, 1.0)

def sobol_nm(f, budget, seed, dims=None, x_fixed=None, n0=None, block=None):
    """Sobol screen (scrambled, seed) then bounded Nelder-Mead from the best point, in the sub-space `dims` (others fixed at x_fixed)."""
    from scipy.stats import qmc; from scipy.optimize import minimize
    dims = list(range(len(LO))) if dims is None else dims; xf = DEFX.copy() if x_fixed is None else x_fixed.copy(); k = len(dims)
    n0 = n0 or min(budget // 2, 8 * k)
    def full(uu): x = xf.copy(); x[dims] = LO[dims] + np.clip(uu, 0, 1) * (HI[dims] - LO[dims]); return x
    pts = qmc.Sobol(k, scramble=True, seed=seed).random(max(2, 2 ** int(np.ceil(np.log2(max(n0, 2))))))[:n0]
    pts = np.vstack([to_u(xf)[dims][None], pts]); best = (np.inf, None); used = 0
    for p in pts:
        val = f(full(p), block); used += 1
        if val < best[0]: best = (val, p)
        if val == 0 or used >= budget: return full(best[1]), best[0], used
    left = budget - used
    if left > 0:
        r = minimize(lambda uu: f(full(uu), block), best[1], method='Nelder-Mead', bounds=[(0, 1)] * k,
                     options=dict(maxfev=left, xatol=1e-3, fatol=1e-4, initial_simplex=np.vstack([best[1]] + [np.clip(best[1] + 0.15 * np.eye(k)[i], 0, 1) for i in range(k)])))
        used += r.nfev
        if r.fun < best[0]: best = (r.fun, r.x)
    return full(best[1]), best[0], used

def decomp(f, budget, seed):
    """per-block tuning in the order B1 recruitment -> B2 interneurons -> B3 event length/bursts -> B4 recovery; cycles until all objectives pass."""
    x = DEFX.copy(); used = 0; cyc = 0
    while used < budget and cyc < 6:
        for blk in ('B1', 'B2', 'B3', 'B4'):
            if f(x, blk) == 0: continue
            dims = [i for i, k in enumerate(KNOBS) if k[4] == blk]
            xn, val, u = sobol_nm(f, min(40, budget - used), seed + 101 * cyc, dims=dims, x_fixed=x, n0=4 * len(dims), block=blk); used += u
            if val <= f(x, blk): x = xn
            if used >= budget: return
        if f(x) == 0: return
        cyc += 1

# EXPLORATORY (post hoc, DEVIATIONS_B 2): blocks re-derived from the measured sensitivity (sens_*.json): gain + slow knobs together
KNOB_BLOCK2 = {'Vth': 'G', 'Rm': 'G', 'sahp_g': 'G', 'fahp_s': 'G', 'gaba_f': 'G', 'gaba_decay': 'G', 'w_pi': 'I', 'gdelay': 'I', 'sahp_decay': 'R'}
BLOCK_OBJ.update({'G': ['complete', 'silent', 'lat_pyr', 'dur', 'spk', 'burst', 'isi'], 'I': ['lat_int'], 'R': ['recovery', 'dur']})
def decomp2(f, budget, seed):
    x = DEFX.copy(); used = 0; cyc = 0
    while used < budget and cyc < 6:
        for blk in ('G', 'I', 'R'):
            if f(x, blk) == 0: continue
            dims = [i for i, n in enumerate(NAMES) if KNOB_BLOCK2[n] == blk]
            xn, val, u = sobol_nm(f, min(120 if blk == 'G' else 40, budget - used), seed + 101 * cyc, dims=dims, x_fixed=x, n0=4 * len(dims), block=blk); used += u
            if val <= f(x, blk): x = xn
            if used >= budget: return
        if f(x) == 0: return
        cyc += 1

def main():
    method, key, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]); budget = int(sys.argv[4]) if len(sys.argv) > 4 else 400
    os.makedirs(os.path.join(HERE, 'runs'), exist_ok=True); tag = '%s_%s_%d' % (method, key, seed)
    ev = Evaluator(key, os.path.join(HERE, 'runs', tag + '.jsonl'))
    if method in ('cma', 'cmaS', 'cmaR'): cma(ev, budget, seed)
    elif method == 'sobolnm': sobol_nm(ev, budget, seed)
    elif method == 'decomp': decomp(ev, budget, seed)
    elif method == 'decomp2': decomp2(ev, budget, seed)
    else: raise SystemExit('method?')
    res = dict(method=method, key=key, seed=seed, budget=budget, evals=ev.n, first_success=ev.first_success, best_loss=ev.best[0],
               best_x=dict(zip(NAMES, map(float, ev.best[1]))), best_o=ev.best[2], wall_s=round(time.time() - ev.t0, 1))
    json.dump(res, open(os.path.join(HERE, 'runs', tag + '.json'), 'w'), indent=1, default=float); print(json.dumps(res, default=float))

if __name__ == '__main__': main()
