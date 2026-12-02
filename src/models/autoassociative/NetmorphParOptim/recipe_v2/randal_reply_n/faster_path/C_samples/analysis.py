#!/usr/bin/env python3
"""Job C analysis (PREREGISTRATION_C.md): (a) sensitivity, (b) learning curves, (c) sequential vs random sampling,
(d) small->big. numpy + scipy only. Writes results.json and two PNGs. usage: analysis.py [--quick]"""
import json, os, sys, time, warnings
import numpy as np
from scipy.optimize import minimize
from multiprocessing import Pool
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(H, 'dataset.json')))
QUICK = '--quick' in sys.argv
STATS = ['p_PP', 'p_IP', 'p_PI', 'p_II', 'spp_PP', 'spp_IP', 'spp_PI', 'spp_II', 'reach_I', 'logball']
for r in rows:
    if r['m'].get('ball'):
        r['m']['logball'] = float(np.log10(r['m']['ball']))
OUT = {}


def val(r, s):
    v = r['m'].get(s)
    return None if v is None else float(v)

# ------------------------------------------------------------------ noise
base = [r for r in rows if r['set'] == 'BASE10']
sd10 = {s: float(np.std([val(r, s) for r in base], ddof=1)) for s in STATS}
mean10 = {s: float(np.mean([val(r, s) for r in base])) for s in STATS}


def arm_of(r):
    p = r['params']
    return (r['set'] if r['set'] != 'BASE10' else 'MT1', p['cells'], p['dens'], p['dm'], p['W_int'], p['attract'], p['D_pp'], p['steer'])


def pooled_sd(rs, s):
    g = {}
    for r in rs:
        v = val(r, s)
        if v is not None:
            g.setdefault(arm_of(r), []).append(v)
    num = sum(((np.array(v) - np.mean(v)) ** 2).sum() for v in g.values() if len(v) > 1)
    dof = sum(len(v) - 1 for v in g.values() if len(v) > 1)
    return float(np.sqrt(num / dof)) if dof else None


tester_rows = [r for r in rows if r['source'] == 'tester']
OUT['noise'] = {s: dict(base10_mean=mean10[s], base10_sd=sd10[s], base10_cv=sd10[s] / abs(mean10[s]),
                        pooled_within_arm_sd=pooled_sd(tester_rows, s)) for s in STATS}

# ------------------------------------------------------------------ (a) sensitivity


def eta2(rs, s, factors):
    y = np.array([val(r, s) for r in rs]); tot = ((y - y.mean()) ** 2).sum()
    res = {}
    for f in factors:
        lv = {}
        for r, v in zip(rs, y):
            lv.setdefault(f(r), []).append(v)
        res_ss = sum(len(v) * (np.mean(v) - y.mean()) ** 2 for v in lv.values())
        res[f.__name__] = float(res_ss / tot)
    # residual = within full cells
    cells = {}
    for r, v in zip(rs, y):
        cells.setdefault(tuple(f(r) for f in factors), []).append(v)
    res['seed_residual'] = float(sum(((np.array(v) - np.mean(v)) ** 2).sum() for v in cells.values()) / tot)
    res['interaction'] = 1 - sum(res.values())
    return res


def size(r): return r['params']['cells'] * 1.0
def dm(r): return r['params']['dm']
def arm(r): return r['name'].rsplit('_s', 1)[0]


mt2 = [r for r in rows if r['set'] == 'MT2' and r['params']['dens'] == 1.0]
mt1 = [r for r in rows if r['set'] == 'MT1']
sens = {'MT2_size_x_dm': {}, 'MT1_arm': {}, 'effects_in_seed_sd': {}}
for s in STATS:
    sens['MT2_size_x_dm'][s] = eta2(mt2, s, [size, dm])
    sens['MT1_arm'][s] = eta2(mt1, s, [arm])


def med(rs, s):
    v = [val(r, s) for r in rs if val(r, s) is not None]
    return float(np.median(v)) if v else None


def eff(a, b, s, sd):
    ma, mb = med(a, s), med(b, s)
    return None if ma is None or mb is None else round((mb - ma) / sd, 2)


E = {}
sel = lambda **kw: [r for r in rows if all((r['params'][k] == v) if k in r['params'] else (r.get(k) == v) for k, v in kw.items())]
mt2_ = lambda c, d: [r for r in mt2 if r['params']['cells'] == c and r['params']['dm'] == d]
for s in STATS:
    sd = sd10[s]
    e = {}
    e['dm 0.9->0.1 (x1, MT1)'] = eff([r for r in mt1 if arm(r) == 'A09'], [r for r in mt1 if arm(r) == 'A01'], s, sd)
    e['dm 0.9->0.1 (x3, MT2)'] = eff(mt2_(348, 0.9), mt2_(348, 0.1), s, sd)
    e['cells 116->348 (dm 0.9)'] = eff(mt2_(116, 0.9), mt2_(348, 0.9), s, sd)
    e['cells 116->348 (dm 0.1)'] = eff(mt2_(116, 0.1), mt2_(348, 0.1), s, sd)
    ctrl = [r for r in rows if r['set'] == 'MT2' and r['params']['dens'] == 0.5]
    e['density x0.5 at 116 cells (dm 0.1)'] = eff(mt2_(116, 0.1), ctrl, s, sd)
    e['volume x2 at 116 cells vs 232 cells same volume (dm 0.1)'] = eff(mt2_(232, 0.1), ctrl, s, sd)
    e['attraction: somata only (x1)'] = eff([r for r in mt1 if arm(r) == 'A09'], [r for r in mt1 if arm(r) == 'Bs'], s, sd)
    e['attraction: somata+dendrites (x1)'] = eff([r for r in mt1 if arm(r) == 'A09'], [r for r in mt1 if arm(r) == 'Bsd'], s, sd)
    # paired D_pp (same arbors): FR B1 vs BASE same seed
    fr = {r['seed']: r for r in rows if r['set'] == 'FR' and r['params']['D_pp'] == 0.035}
    bs = {r['seed']: r for r in base}
    d = [val(fr[k], s) - val(bs[k], s) for k in fr if k in bs and val(fr[k], s) is not None]
    e['Pyr D_synmax 0.0175->0.035 (paired, 5 seeds)'] = round(float(np.mean(d)) / sd, 2) if d else None
    c1 = [r for r in rows if r['set'] == 'FR' and r['params']['steer'] == 'pyr_groups']
    e['pyramidal group steering (2 seeds)'] = eff([bs[r['seed']] for r in c1], c1, s, sd)
    E[s] = e
# TOP (bars.py values; only p_PP, spp_PP, spp_IP, spp_PI) -- paired by seed against TOP baseline
top = [r for r in rows if r['set'] == 'TOP']
for s in ['p_PP', 'spp_PP', 'spp_IP', 'spp_PI']:
    sd = sd10[s]
    def paired(arm_):
        d = []
        for seed in (33333, 44444):
            b = [r for r in top if r['name'] == 'baseline_s%d' % seed][0]
            a = [r for r in top if r['name'] == '%s_s%d' % (arm_, seed)]
            if a and val(a[0], s) is not None:
                d.append(val(a[0], s) - val(b, s))
        return round(float(np.mean(d)) / sd, 2) if d else None
    for a_, lab in [('A1', 'interneuron W 0.9->0.3'), ('A2', 'interneuron W 0.9->0.6'), ('A3', 'interneuron W 0.9->1.0'),
                    ('A5', 'interneuron group steering W 1.0'), ('B1', 'Pyr D_synmax 0.0175->0.035 (bars.py)'), ('B2', 'Pyr D_synmax 0.0175->0.05 (bars.py)')]:
        E[s][lab + ' [2 seeds]'] = paired(a_)
sens['effects_in_seed_sd'] = E
# bars.py vs tester agreement on the two baselines
agree = {}
for seed in (33333, 44444):
    b = [r for r in top if r['name'] == 'baseline_s%d' % seed][0]; t = [r for r in base if r['seed'] == seed][0]
    agree[seed] = {s: (val(b, s), round(val(t, s), 3)) for s in ['p_PP', 'spp_PP', 'spp_IP', 'spp_PI']}
sens['bars_vs_tester_baselines'] = agree
OUT['sensitivity'] = sens

# ------------------------------------------------------------------ models


def quad_feats(X):
    cols = [np.ones(len(X))] + [X[:, i] for i in range(X.shape[1])]
    for i in range(X.shape[1]):
        for j in range(i, X.shape[1]):
            cols.append(X[:, i] * X[:, j])
    return np.stack(cols, 1)


def fit_quad(X, y, lam=1e-3):
    F = quad_feats(X); A = F.T @ F + lam * np.eye(F.shape[1]); A[0, 0] -= lam
    w = np.linalg.solve(A, F.T @ y)
    return lambda Xs: quad_feats(Xs) @ w


def fit_knn(X, y, k=3):
    def pred(Xs):
        d = ((Xs[:, None, :] - X[None, :, :]) ** 2).sum(-1)
        idx = np.argsort(d, 1)[:, :min(k, len(X))]
        return y[idx].mean(1)
    return pred


class GP:
    """ARD RBF + white noise; inputs scaled to [0,1] by the caller; y standardised here."""
    def __init__(self, X, y, restarts=2, theta=None):
        self.X, self.mu, self.sd = X, y.mean(), y.std() + 1e-9
        self.y = (y - self.mu) / self.sd
        d = X.shape[1]
        if theta is None:
            best = None
            rng = np.random.default_rng(len(y))
            starts = [np.r_[np.zeros(d) - 0.5, 0.0, -2.0]] + [np.r_[rng.uniform(-2, 1, d), rng.uniform(-1, 1), rng.uniform(-4, 0)] for _ in range(restarts)]
            for t0 in starts:
                r = minimize(self.nll, t0, method='L-BFGS-B', bounds=[(-3, 2)] * d + [(-3, 3), (-7, 1)])
                if best is None or r.fun < best.fun:
                    best = r
            theta = best.x
        self.theta = theta; self._prep()

    def K(self, A, B, t):
        ls = np.exp(t[:-2]); sf2 = np.exp(t[-2])
        d = (((A[:, None, :] - B[None, :, :]) / ls) ** 2).sum(-1)
        return sf2 * np.exp(-0.5 * d)

    def nll(self, t):
        K = self.K(self.X, self.X, t) + (np.exp(t[-1]) + 1e-8) * np.eye(len(self.y))
        try:
            L = np.linalg.cholesky(K)
        except np.linalg.LinAlgError:
            return 1e10
        a = np.linalg.solve(L.T, np.linalg.solve(L, self.y))
        return 0.5 * self.y @ a + np.log(np.diag(L)).sum()

    def _prep(self):
        t = self.theta
        K = self.K(self.X, self.X, t) + (np.exp(t[-1]) + 1e-8) * np.eye(len(self.y))
        self.L = np.linalg.cholesky(K); self.a = np.linalg.solve(self.L.T, np.linalg.solve(self.L, self.y))

    def predict(self, Xs, return_sd=False):
        Ks = self.K(Xs, self.X, self.theta); m = Ks @ self.a
        if not return_sd:
            return m * self.sd + self.mu
        v = np.linalg.solve(self.L, Ks.T)
        var = np.maximum(np.exp(self.theta[-2]) - (v ** 2).sum(0), 1e-12)
        return m * self.sd + self.mu, np.sqrt(var) * self.sd


def fit_gp(X, y):
    g = GP(X, y)
    return g.predict

# ------------------------------------------------------------------ (b) learning curves
LC_STATS = ['p_PP', 'p_IP', 'spp_PP', 'spp_IP', 'reach_I', 'logball']
lc_rows = [r for r in rows if (r['set'] == 'MT2' and r['params']['dens'] == 1.0) or (r['set'] == 'MT1' and r['params']['attract'] == 'dendrite')]
LO = np.array([np.log(116), np.log(0.1)]); HI = np.array([np.log(348), np.log(0.9)])
Xall = np.array([[np.log(r['params']['cells']), np.log(r['params']['dm'])] for r in lc_rows])
Xall = (Xall - LO) / (HI - LO)
arms_lc = np.array([hash((r['params']['cells'], r['params']['dm'])) for r in lc_rows])
FITS = {'quadratic': fit_quad, 'gp': fit_gp, 'knn3': fit_knn}
KS = [4, 6, 8, 10, 12, 15, 20, 25, 30, 40] if not QUICK else [6, 12, 25]
NREP = 60 if not QUICK else 8


def lc_job(args):
    s, k, rep = args
    y = np.array([val(r, s) for r in lc_rows]); rng = np.random.default_rng(1000 * k + rep)
    idx = rng.permutation(len(y)); tr, te = idx[:k], idx[k:]
    out = {}
    for name, f in FITS.items():
        if name == 'quadratic' and k < 6:
            continue
        try:
            p = f(Xall[tr], y[tr])(Xall[te])
            out[name] = float(np.sqrt(np.mean((p - y[te]) ** 2)))
        except Exception:
            out[name] = None
    return s, k, out


def loao(s):
    """leave-one-ARM-out at full data: predict an unseen (cells, dm) setting from all others."""
    y = np.array([val(r, s) for r in lc_rows]); res = {}
    for name, f in FITS.items():
        err = []
        for a in np.unique(arms_lc):
            tr, te = arms_lc != a, arms_lc == a
            p = f(Xall[tr], y[tr])(Xall[te])
            err.append((np.mean(p) - np.mean(y[te])) ** 2)  # arm mean error
        res[name] = float(np.sqrt(np.mean(err)))
    return res

# ------------------------------------------------------------------ (c) sampling simulation
SIM_STATS = ['p_PP', 'reach_I', 'spp_IP']


def make_truth():
    tr = {}
    for s in SIM_STATS:
        y = np.array([val(r, s) for r in lc_rows]); tr[s] = GP(Xall, y, restarts=4)
    return tr


def sim_job(args):
    strat, target, d_extra, rep, thetas_unused = args
    truth = TRUTH
    rng = np.random.default_rng(rep * 7919 + d_extra * 31 + {'random': 1, 'lhs': 2, 'seqgp': 3}[strat])
    D = 2 + d_extra
    def f_true(Z):
        return {s: truth[s].predict(Z[:, :2]) for s in SIM_STATS}
    def ok(vals, i=None):
        good = np.ones(len(next(iter(vals.values()))), bool)
        for s, (lo, hi) in target.items():
            good &= (vals[s] >= lo) & (vals[s] <= hi)
        return good
    noise = {s: OUT['noise'][s]['pooled_within_arm_sd'] for s in SIM_STATS}
    BUD = 60
    if strat == 'random':
        Z = rng.uniform(size=(BUD, D)); g = ok(f_true(Z))
        return int(np.argmax(g)) + 1 if g.any() else BUD + 1
    if strat == 'lhs':
        Z = np.stack([(rng.permutation(BUD) + rng.uniform(size=BUD)) / BUD for _ in range(D)], 1)
        g = ok(f_true(Z))
        return int(np.argmax(g)) + 1 if g.any() else BUD + 1
    # sequential GP: P(feasible) acquisition over random candidates
    Z = rng.uniform(size=(4, D)); Y = {s: truth[s].predict(Z[:, :2]) + rng.normal(0, noise[s], len(Z)) for s in SIM_STATS}
    if ok(f_true(Z)).any():
        return int(np.argmax(ok(f_true(Z)))) + 1
    gps = {}
    from scipy.stats import norm
    while len(Z) < BUD:
        n = len(Z)
        for s in SIM_STATS:
            if s not in gps or n % 4 == 0:
                gps[s] = GP(Z, Y[s], restarts=1)
            else:
                gps[s] = GP(Z, Y[s], theta=gps[s].theta)
        C = rng.uniform(size=(1500, D)); pf = np.ones(len(C))
        for s, (lo, hi) in target.items():
            m, sd = gps[s].predict(C, return_sd=True)
            sd = np.sqrt(sd ** 2 + 1e-12)
            pf *= norm.cdf((hi - m) / sd) - norm.cdf((lo - m) / sd)
        z = C[np.argmax(pf)][None, :]
        Z = np.vstack([Z, z])
        for s in SIM_STATS:
            Y[s] = np.r_[Y[s], truth[s].predict(z[:, :2]) + rng.normal(0, noise[s], 1)]
        if ok(f_true(z))[0]:
            return len(Z)
    return BUD + 1


def init_sim(t):
    global TRUTH
    TRUTH = t


if __name__ == '__main__':
    t0 = time.time()
    OUT['n_rows'] = len(rows)
    # (b)
    jobs = [(s, k, rep) for s in LC_STATS for k in KS for rep in range(NREP) if k <= len(lc_rows) - 5]
    with Pool(6) as pool:
        res = pool.map(lc_job, jobs, chunksize=8)
    lc = {}
    for s, k, o in res:
        for name, v in o.items():
            if v is not None:
                lc.setdefault(s, {}).setdefault(name, {}).setdefault(k, []).append(v)
    curve = {}
    for s in lc:
        floor = OUT['noise'][s]['pooled_within_arm_sd']
        curve[s] = {'noise_sd': floor}
        for name in lc[s]:
            ks = sorted(lc[s][name])
            med_ = [float(np.median(lc[s][name][k])) for k in ks]
            curve[s][name] = {'k': ks, 'rmse_median': med_, 'rmse_p90': [float(np.percentile(lc[s][name][k], 90)) for k in ks],
                              'ratio_to_noise': [m / floor for m in med_],
                              'k_noise_limited_1.25': next((k for k, m in zip(ks, med_) if m <= 1.25 * floor), None)}
        curve[s]['loao_arm_mean_rmse'] = loao(s)
    OUT['learning_curve'] = {'n_rows': len(lc_rows), 'n_arms': int(len(np.unique(arms_lc))), 'curves': curve}
    print('(b) done %.0fs' % (time.time() - t0), flush=True)
    # (c)
    truth = make_truth()
    G = np.stack(np.meshgrid(np.linspace(0, 1, 120), np.linspace(0, 1, 120)), -1).reshape(-1, 2)
    tv = {s: truth[s].predict(G) for s in SIM_STATS}
    nz = {s: OUT['noise'][s]['pooled_within_arm_sd'] for s in SIM_STATS}
    targets = {'T1 low p + long reach + spp_IP>=1.55': {'p_PP': (0, 0.16), 'reach_I': (370, 1e9), 'spp_IP': (1.55, 1e9)}}
    rng = np.random.default_rng(5)
    tries = 0
    while len(targets) < 5 and tries < 500:   # random reachable targets: +-1 noise SD box around a random point, volume 1-8%
        tries += 1
        c = G[rng.integers(len(G))]; tgt = {}
        for s in SIM_STATS:
            v = truth[s].predict(c[None, :])[0]; tgt[s] = (v - nz[s], v + nz[s])
        fr = np.mean(np.all([(tv[s] >= lo) & (tv[s] <= hi) for s, (lo, hi) in tgt.items()], 0))
        if 0.01 <= fr <= 0.08:
            targets['R%d' % len(targets)] = tgt
    vol = {n: float(np.mean(np.all([(tv[s] >= lo) & (tv[s] <= hi) for s, (lo, hi) in t.items()], 0))) for n, t in targets.items()}
    sims = [(st, t, de, rep, None) for st in ('random', 'lhs', 'seqgp') for t in targets.values() for de in (0, 2, 5) for rep in range(30 if not QUICK else 4)]
    names = {json.dumps(t): n for n, t in targets.items()}
    with Pool(6, initializer=init_sim, initargs=(truth,)) as pool:
        out = pool.map(sim_job, sims, chunksize=2)
    simres = {}
    for (st, t, de, rep, _), n in zip(sims, out):
        simres.setdefault(names[json.dumps(t)], {}).setdefault('d_extra=%d' % de, {}).setdefault(st, []).append(n)
    summ = {}
    for tn, dd in simres.items():
        summ[tn] = {'feasible_volume_fraction': vol[tn], 'target': targets[tn]}
        for de, ss in dd.items():
            summ[tn][de] = {st: dict(median=float(np.median(v)), p90=float(np.percentile(v, 90)), fail_at_60=int(sum(x > 60 for x in v))) for st, v in ss.items()}
    OUT['sampling'] = summ
    print('(c) done %.0fs' % (time.time() - t0), flush=True)
    # (d) small -> big
    small = {}
    for s in STATS:
        small[s] = {}
        for d_ in (0.9, 0.2, 0.1):
            xs = [116, 174, 232, 348]
            meds = [med(mt2_(c, d_), s) for c in xs]
            use_log = s.startswith('p_')
            fx = np.log(xs[:3]); fy = np.log(meds[:3]) if use_log else np.array(meds[:3])
            b, a = np.polyfit(fx, fy, 1)
            pred = np.exp(a + b * np.log(348)) if use_log else a + b * np.log(348)
            # per-seed exponent (all 4 sizes)
            ex = []
            for seed in (66666, 77777, 88888):
                v = [val([r for r in mt2_(c, d_) if r['seed'] == seed][0], s) for c in xs]
                if use_log:
                    ex.append(float(np.polyfit(np.log(xs), np.log(v), 1)[0]))
            sdp = pooled_sd([r for r in mt2 if r['params']['cells'] == 348], s)
            small[s]['dm%.1f' % d_] = dict(medians=meds, x1_to_x3_change_pct=round(100 * (meds[3] - meds[0]) / meds[0], 1),
                                           pred_x3_from_x1_x2=float(pred), obs_x3=meds[3], err_in_seed_sd=round((pred - meds[3]) / sdp, 2) if sdp else None,
                                           exponent_fit_x1_x2=float(b) if use_log else None, exponent_per_seed=ex or None)
    OUT['small_to_big'] = small
    json.dump(OUT, open(os.path.join(H, 'results.json' if not QUICK else 'results_quick.json'), 'w'), indent=1)
    print('all done %.0fs' % (time.time() - t0))
