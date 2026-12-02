#!/usr/bin/env python3
"""Stage 4 (PREREGISTRATION_e2e.md C1a-e + target search). Inputs: design/samples.csv + scores.json.
Holdout = sample index i with i % 5 == 4 (fixed in the preregistration). Writes surrogate.json.
usage: surrogate.py [--quick]"""
import csv, glob, json, os, sys, warnings
import numpy as np
from multiprocessing import Pool
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__))
CS = os.path.join(H, '..', 'faster_path', 'C_samples')
sys.path.insert(0, CS)
_cwd = os.getcwd(); os.chdir(CS)
import analysis as CA   # GP, fit_quad, quad_feats (its module-level code only computes the C sensitivity tables)
os.chdir(_cwd)
QUICK = '--quick' in sys.argv

INPUTS = [('shape.radius', 100, 200, False), ('shape.thickness', 20, 50, False), ('dm.weight', 0.1, 1.0, True),
          ('all_interneuron_axons.axondm.dm_weight', 0.1, 1.0, True), ('days', 20, 25, False), ('minneuronseparation', 10, 15, False)]
SHORT = ['radius', 'thickness', 'dm_pyr', 'W_int', 'days(SCREEN)', 'minsep(SCREEN)']
STATS = {'p_PP': 'conn_prob.pyramidal.to.pyramidal', 'p_IP': 'conn_prob.interneuron.to.pyramidal',
         'p_PI': 'conn_prob.pyramidal.to.interneuron', 'p_II': 'conn_prob.interneuron.to.interneuron',
         'spp_PP': 'syn_per_pair.pyramidal.to.pyramidal', 'spp_IP': 'syn_per_pair.interneuron.to.pyramidal',
         'spp_PI': 'syn_per_pair.pyramidal.to.interneuron', 'spp_II': 'syn_per_pair.interneuron.to.interneuron',
         'reach_I': 'reach_max.axon.interneuron', 'logball': 'ball_index.axon.all',
         'len_ax_P': 'length.axon.pyramidal', 'len_ax_I': 'length.axon.interneuron'}
MAIN6 = ['p_PP', 'p_IP', 'spp_PP', 'spp_IP', 'reach_I', 'logball']


def seed_sd():
    sd = {k: v['base10_sd'] for k, v in json.load(open(os.path.join(CS, 'results.json')))['noise'].items()}
    for k, key in (('len_ax_P', 'length.axon.pyramidal'), ('len_ax_I', 'length.axon.interneuron')):
        v = [json.load(open(f))['models'][0]['metrics'][key]['mean'] for f in glob.glob(os.path.join(CS, 'tester', 'BASE_*', 'results.json'))]
        sd[k] = float(np.std(v, ddof=1))
    return sd


def scale(row):
    x = []
    for name, lo, hi, lg in INPUTS:
        v = float(row[name])
        x.append((np.log(v) - np.log(lo)) / (np.log(hi) - np.log(lo)) if lg else (v - lo) / (hi - lo))
    return x


def load():
    design = {r['id']: r for r in csv.DictReader(open(os.path.join(H, 'stage1', 'design', 'samples.csv')))}
    sc = json.load(open(os.path.join(H, 'scores.json')))
    ids, X, Y = [], [], {k: [] for k in STATS}
    for sid in sorted(sc):
        if sid not in design or not sc[sid].get('metrics'):
            continue
        m = sc[sid]['metrics']; ids.append(sid); X.append(scale(design[sid]))
        for k, key in STATS.items():
            v = m[key]['mean']; Y[k].append(np.log10(v) if k == 'logball' else v)
    return ids, np.array(X), {k: np.array(v) for k, v in Y.items()}


def loo_quad(X, y, lam=1e-2):
    F = CA.quad_feats(X); A = F.T @ F + lam * np.eye(F.shape[1]); A[0, 0] -= lam
    Hm = F @ np.linalg.solve(A, F.T); r = y - Hm @ y
    return float(np.sqrt(np.mean((r / (1 - np.clip(np.diag(Hm), 0, 0.999))) ** 2)))


def loo_gp(g):
    K = g.K(g.X, g.X, g.theta) + (np.exp(g.theta[-1]) + 1e-8) * np.eye(len(g.y))
    Ki = np.linalg.inv(K); r = (Ki @ g.y) / np.diag(Ki)
    return float(np.sqrt(np.mean(r ** 2)) * g.sd)


def fit_best(X, y):
    g = CA.GP(X, y, restarts=3); lg = loo_gp(g); lq = loo_quad(X, y)
    if lg <= lq:
        return 'gp', g.predict, dict(loo_gp=lg, loo_quad=lq)
    return 'quadratic', CA.fit_quad(X, y, 1e-2), dict(loo_gp=lg, loo_quad=lq)


def main_effects(pred, d, sd, rng):
    base = rng.uniform(size=(400, d)); out = {}
    for i in range(d):
        a = base.copy(); b = base.copy(); a[:, i] = 0.0; b[:, i] = 1.0
        out[SHORT[i]] = float(np.mean(pred(b) - pred(a)) / sd)
    return out


TARGETS = {'p_PP': (0.009, 0.10), 'spp_IP': (4.0, 1e9), 'reach_I': (390, 870), 'logball': (np.log10(0.5), np.log10(2.0)),
           'len_ax_P': (0.5 * 19960, 2.0 * 19960), 'len_ax_I': (21000, 59000)}


def sim_job(args):
    strat, target, rep, seedsd = args
    rng = np.random.default_rng(rep * 7919 + {'random': 1, 'lhs': 2, 'seqgp': 3}[strat])
    D = TRUTH_D; BUD = 60
    def f_true(Z): return {s: TRUTH[s].predict(Z) for s in target}
    def ok(vals):
        g = np.ones(len(next(iter(vals.values()))), bool)
        for s, (lo, hi) in target.items(): g &= (vals[s] >= lo) & (vals[s] <= hi)
        return g
    if strat in ('random', 'lhs'):
        Z = rng.uniform(size=(BUD, D)) if strat == 'random' else np.stack([(rng.permutation(BUD) + rng.uniform(size=BUD)) / BUD for _ in range(D)], 1)
        g = ok(f_true(Z)); return int(np.argmax(g)) + 1 if g.any() else BUD + 1
    from scipy.stats import norm
    Z = rng.uniform(size=(4, D)); Y = {s: TRUTH[s].predict(Z) + rng.normal(0, seedsd[s], len(Z)) for s in target}
    if ok(f_true(Z)).any(): return int(np.argmax(ok(f_true(Z)))) + 1
    gps = {}
    while len(Z) < BUD:
        n = len(Z)
        for s in target:
            gps[s] = CA.GP(Z, Y[s], restarts=1) if (s not in gps or n % 4 == 0) else CA.GP(Z, Y[s], theta=gps[s].theta)
        C = rng.uniform(size=(1500, D)); pf = np.ones(len(C))
        for s, (lo, hi) in target.items():
            m, sdv = gps[s].predict(C, return_sd=True); pf *= norm.cdf((hi - m) / sdv) - norm.cdf((lo - m) / sdv)
        z = C[np.argmax(pf)][None, :]; Z = np.vstack([Z, z])
        for s in target: Y[s] = np.r_[Y[s], TRUTH[s].predict(z) + rng.normal(0, seedsd[s], 1)]
        if ok(f_true(z))[0]: return len(Z)
    return BUD + 1


def init(t, d):
    global TRUTH, TRUTH_D
    TRUTH, TRUTH_D = t, d


if __name__ == '__main__':
    sd = seed_sd(); ids, X, Y = load(); n = len(ids)
    idx = np.array([int(s[1:]) for s in ids]); hold = idx % 5 == 4; tr = ~hold
    out = dict(n=n, n_train=int(tr.sum()), n_holdout=int(hold.sum()), seed_sd=sd, stats={})
    rng = np.random.default_rng(1)
    for k in STATS:
        y = Y[k]; name, pred, loo = fit_best(X[tr], y[tr])
        ph = pred(X[hold]); rmse = float(np.sqrt(np.mean((ph - y[hold]) ** 2)))
        out['stats'][k] = dict(model=name, **loo, holdout_rmse=rmse, ratio_to_seed_sd=rmse / sd[k], train_range=[float(y.min()), float(y.max())],
                               main_effects_sd=main_effects(pred, X.shape[1], sd[k], rng), holdout_pred=list(map(float, ph)), holdout_obs=list(map(float, y[hold])))
        print(k, name, 'holdout/sd %.2f' % (rmse / sd[k]), flush=True)
    # truth for simulation and the target search: GP on ALL growths
    truth = {k: CA.GP(X, Y[k], restarts=3) for k in STATS}
    G = rng.uniform(size=(40000, X.shape[1])); tv = {k: truth[k].predict(G) for k in STATS}
    feas = {k: ((tv[k] >= lo) & (tv[k] <= hi)) for k, (lo, hi) in TARGETS.items()}
    out['target_feasible_fraction'] = {k: float(v.mean()) for k, v in feas.items()}
    allf = np.all(list(feas.values()), 0); out['all_targets_fraction'] = float(allf.mean())
    growth_only = np.all([feas[k] for k in ('reach_I', 'logball', 'len_ax_P', 'len_ax_I')], 0)
    out['growth_targets_fraction(reach,ball,lengths)'] = float(growth_only.mean())
    out['reach_and_ball_fraction'] = float((feas['reach_I'] & feas['logball']).mean())
    out['max_reach_pred'] = float(tv['reach_I'].max()); out['min_ball_pred'] = float(10 ** tv['logball'].min())
    out['min_reach_with_ball_le2'] = None if not feas['logball'].any() else float(tv['reach_I'][feas['logball']].max())
    # C1e simulation on 5 reachable targets (T1 + 4 random +-1 SD boxes, 1-8% volume) over p_PP, reach_I, spp_IP
    SIM = ['p_PP', 'reach_I', 'spp_IP']; targets = {}
    q = {s: np.percentile(tv[s], [20, 80]) for s in SIM}
    targets['T1 lowest-p, longest-reach, highest-spp_IP quintile'] = {'p_PP': (-1, q['p_PP'][0]), 'reach_I': (q['reach_I'][1], 1e9), 'spp_IP': (q['spp_IP'][1], 1e9)}
    tries = 0
    while len(targets) < 5 and tries < 2000:
        tries += 1; c = G[rng.integers(len(G))]; t = {}
        for s in SIM:
            v = truth[s].predict(c[None, :])[0]; t[s] = (v - sd[s], v + sd[s])
        fr = np.mean(np.all([(tv[s] >= lo) & (tv[s] <= hi) for s, (lo, hi) in t.items()], 0))
        if 0.01 <= fr <= 0.08: targets['R%d' % len(targets)] = t
    vol = {nm: float(np.mean(np.all([(tv[s] >= lo) & (tv[s] <= hi) for s, (lo, hi) in t.items()], 0))) for nm, t in targets.items()}
    reps = 6 if QUICK else 30
    jobs = [(st, t, r, {s: sd[s] for s in SIM}) for st in ('random', 'lhs', 'seqgp') for t in targets.values() for r in range(reps)]
    names = {json.dumps(t): nm for nm, t in targets.items()}
    with Pool(6, initializer=init, initargs=(truth, X.shape[1])) as p:
        res = p.map(sim_job, jobs, chunksize=2)
    sim = {}
    for (st, t, r, _), v in zip(jobs, res):
        sim.setdefault(names[json.dumps(t)], {}).setdefault(st, []).append(v)
    out['sampling'] = {nm: dict(volume=vol[nm], target={k: list(v) for k, v in targets[nm].items()},
                                **{st: dict(median=float(np.median(v)), p90=float(np.percentile(v, 90)), fail_at_60=int(sum(x > 60 for x in v))) for st, v in ss.items()})
                       for nm, ss in sim.items()}
    json.dump(out, open(os.path.join(H, 'surrogate.json' if not QUICK else 'surrogate_quick.json'), 'w'), indent=1)
    print('done; all-target fraction %.4f' % out['all_targets_fraction'])
