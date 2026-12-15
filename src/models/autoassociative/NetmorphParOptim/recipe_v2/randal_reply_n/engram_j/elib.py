"""Task J: iterative recruitment + outcome-defined engram (see PREREG.md)."""
import numpy as np, sys
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/design_i')
import dlib

GU = dlib.GU
RUNCAP = 20


def load_G(h):
    return dlib.load_counts(dlib.netdir(h)) * GU


def weights(G, mems, wf):
    """mems: list of encoded sets. Potentiated pair = both ends in the same set."""
    N = len(G); P = np.zeros((N, N), bool)
    for E in mems:
        e = np.zeros(N, bool); e[list(E)] = True; P |= np.outer(e, e)
    np.fill_diagonal(P, False)
    return G * np.where(P, 1.0, wf)


def run(W, cues, Gn, mode='cum'):
    """cues: (R,N) bool. Returns final active (R,N) bool and rounds used (R,)."""
    A = cues.copy(); R, N = A.shape
    rounds = np.zeros(R, int)
    if mode == 'cum':
        for t in range(RUNCAP):
            new = (A.astype(float) @ W >= Gn - 1e-9) & ~A
            if not new.any(): break
            rounds[new.any(1)] = t + 1
            A |= new
        return A, rounds
    # W2: only cells activated in the last two rounds contribute
    born = np.where(A, 0, -99)
    for t in range(1, RUNCAP + 1):
        src = (born >= t - 2) & (born >= 0)
        new = (src.astype(float) @ W >= Gn - 1e-9) & ~A
        if not new.any(): break
        rounds[new.any(1)] = t
        born[new] = t; A |= new
    return A, rounds


def draw_cues(E, k, R, N, rs):
    E = np.asarray(sorted(E)); C = np.zeros((R, N), bool)
    for r in range(R): C[r, rs.choice(E, k, replace=False)] = True
    return C


def recruit(G, E0, c, Gn, wf, others=(), mode='cum', variant='cue', R=200, seed=0, cap=64):
    """Iterative recruitment from seed E0. others: earlier encoded sets (their potentiation stays)."""
    rs = np.random.RandomState(seed); N = len(G); E = set(E0); hist = [len(E)]
    for step in range(40):
        if len(E) >= cap: break
        W = weights(G, list(others) + [E], wf)
        e = np.zeros(N, bool); e[list(E)] = True
        if variant == 'full':
            add = [x for x in range(N) if not e[x] and G[e, x].sum() >= Gn - 1e-9]
        else:
            Wenc = W.copy(); Wenc[np.ix_(e, ~e)] = G[np.ix_(e, ~e)]  # E->outsider at ceiling (provisional)
            k = max(1, round(c * len(E)))
            A, _ = run(Wenc, draw_cues(E, k, R, N, rs), Gn, mode)
            rate = A.mean(0); add = [x for x in np.where(~e)[0] if rate[x] >= 0.8]
        if not add: break
        # cap: take the strongest additions first
        if len(E) + len(add) > cap:
            add = sorted(add, key=lambda x: -G[e, x].sum())[:cap - len(E)]
        E |= set(int(x) for x in add); hist.append(len(E))
    return sorted(E), hist


def evaluate(G, mems, i, c, Gn, wf, mode='cum', R=1000, seed=99, thr=0.8):
    """Outcome engram + checks for memory i given all encoded sets mems."""
    rs = np.random.RandomState(seed); N = len(G); W = weights(G, mems, wf)
    E = np.array(sorted(mems[i])); e = np.zeros(N, bool); e[E] = True
    k = max(1, round(c * len(E)))
    C = draw_cues(E, k, R, N, rs); A, rounds = run(W, C, Gn, mode)
    unc = ~C
    rate = (A & unc).sum(0) / np.maximum(unc.sum(0), 1)
    eng = np.where(rate >= thr)[0]
    g = np.zeros(N, bool); g[eng] = True
    # consistency
    pr = rs.randint(R, size=(300, 2)); pr = pr[pr[:, 0] != pr[:, 1]]
    a, b = A[pr[:, 0]], A[pr[:, 1]]
    jac = float(np.mean((a & b).sum(1) / np.maximum((a | b).sum(1), 1)))
    frac_eng = float((A[:, g].sum(1) / max(g.sum(), 1)).mean()) if g.any() else 0.0
    pcomp = float((A[:, g].all(1)).mean()) if g.any() else 0.0
    # containment: active non-cue cells outside E
    nc = A & unc; outside = float((nc & ~e).sum() / max(nc.sum(), 1))
    # unrelated cues
    pool = np.where(~e)[0]; Cu = np.zeros((300, N), bool)
    for r in range(300): Cu[r, rs.choice(pool, min(k, len(pool)), replace=False)] = True
    Au, _ = run(W, Cu, Gn, mode)
    gu = g & ~Cu  # engram cells not in the unrelated cue
    unrel = float(np.mean(((Au & gu).sum(1)) / np.maximum(gu.sum(1), 1))) if g.any() else 0.0
    unrel_comp = int((Au[:, g].all(1)).sum()) if g.any() else 0
    load = W.sum(0)[eng]
    return dict(E=E.tolist(), nE=len(E), engram=eng.tolist(), size=int(len(eng)), eng_in_E=int(g[E].sum()),
                jaccard=jac, frac_engram=frac_eng, p_complete=pcomp, outside=outside,
                unrel_frac=unrel, unrel_complete=unrel_comp,
                rounds_med=float(np.median(rounds)), rounds_max=int(rounds.max()),
                active_mean=float(A.sum(1).mean()),
                load_max=float(load.max()) if len(load) else 0.0,
                load_med=float(np.median(load)) if len(load) else 0.0,
                frac_load_ok=float((load <= 49.5).mean()) if len(load) else 0.0,
                cue_k=int(k), _A=A, _g=g)


def cross(G, mems, i, j, c, Gn, wf, mode='cum', R=300, seed=5):
    """A cue of memory i: mean fraction of (engram_j minus engram_i) retrieved. Needs engrams."""
    rs = np.random.RandomState(seed); N = len(G); W = weights(G, mems, wf)
    E = sorted(mems[i]); k = max(1, round(c * len(E)))
    A, _ = run(W, draw_cues(E, k, R, N, rs), Gn, mode)
    return A


def checks(ev, K_min=13):
    return dict(size=ev['size'] >= K_min, consistency=ev['jaccard'] >= 0.80,
                distinct_unrel=(ev['unrel_frac'] <= 0.10 and ev['unrel_complete'] == 0),
                containment=ev['outside'] <= 0.10)


def pair_distinct(G, mems, evs, i, j, c, Gn, wf, mode='cum'):
    gi, gj = set(evs[i]['engram']), set(evs[j]['engram'])
    Ei, Ej = set(mems[i]), set(mems[j])
    J_eng = len(gi & gj) / max(len(gi | gj), 1); J_E = len(Ei & Ej) / max(len(Ei | Ej), 1)
    tgt = np.array(sorted(gj - gi), int)
    if len(tgt):
        A = cross(G, mems, i, j, c, Gn, wf, mode)
        xr = float(A[:, tgt].mean())
    else:
        xr = 0.0
    return dict(J_eng=J_eng, J_E=J_E, cross=xr, ok=(J_eng <= J_E + 0.05 and xr <= 0.20))


def cluster_seed(G, s, K0):
    S = [s]; N = len(G)
    while len(S) < K0:
        link = G[S, :].sum(0) + G[:, S].sum(1); link[S] = -1; S.append(int(np.argmax(link)))
    return S


def top_cells(G, n=20):
    d = (G > 0).sum(0) + (G > 0).sum(1)
    return list(np.argsort(-d, kind='stable')[:n])


def strict_dec8(G, S, c, Gn, R=1000, seed=7):
    """Dec 8 rule: direct cue input only, every chosen member."""
    return dlib.validate(G, S, round(c * len(S)), Gn, R=R, seed=seed)
