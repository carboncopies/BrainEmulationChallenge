#!/usr/bin/env python3
"""Job c designs (PREREGISTRATION_cap.md). Cap-compliant member blocks Y (17x17) for A17 of s66666 / s77777.
Per member column j (columns are independent given these constraints), on existing contacts only (Dale: AMPA >= 0, NMDA = r*AMPA capped by file):
  lo_ij = 0.1 G_ij <= Y_ij <= hi_ij = min(G_ij, 6.86)                        (box, per-pair cap)
  sum of the 4 largest Y_ij <= T4                                            (silence: no 4-cell cue can reach the recruitment threshold; lean (b) s*w < T)
  sum_i Y_ij + bg_j <= 49.5, bg_j = non-member input, kept as built (LH arm) where possible, otherwise scaled down toward 0.1 G (floor)
Family "flat": Y_ij = clip(c, lo_ij, hi_ij) (water-filling maximises every worst-subset sum under the top-4 budget), then per column lowered
uniformly (bisection on c_j) until top-4 <= T4 and the cap holds with bg at its floor. Parameters: c (nS), T4 (nS).
Trim option: members listed in drop are removed from the assembly (their rows/cols set to the background value 0.2 G... not used unless needed).
Also: threshold-cascade completion (Teff 13.6, as design_casc) on random 9-of-17 and 13-of-17 cues, and the worst 4-subset sum."""
import sys, json, itertools, numpy as np
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, R + 'math_tests'); sys.path.insert(0, R + 'loopedwsp_scout/stability')
import design_p2 as D, fllib as FL
CAP = 49.5; TEFF = 13.6

def setup(seed, drop=()):
    """drop: member INDICES (0..16) removed from the assembly (trimmed memory). Dropped cells stay in the 17x17 block as non-members:
    dropped -> member weights = 0.1 G (background floor, counted in the member's input), member -> dropped = 0.1 G (floor; DEVIATIONS C1)."""
    key, A, net, pos, G, lo, hi, LH = D.setup(seed)
    drop = list(drop); keep = [j for j in range(17) if j not in drop]
    Xm, info = FL.build_F(net, [A], 3.0); non = [c for c in range(96) if c not in A]
    bg_built = Xm[np.ix_(non, A)].sum(0); bg_floor = 0.1 * net.G[np.ix_(non, A)].sum(0)
    pos_m = pos.copy(); pos_m[drop, :] = False; pos_m[:, drop] = False
    dropin = np.zeros(17)
    for d in drop: dropin += 0.1 * G[d, :] * pos[d, :]          # dropped -> member background at the floor
    return dict(key=key, A=A, net=net, pos=pos_m, pos_all=pos, G=G, lo=lo, hi=hi, Xm=Xm, non=non, bg_built=bg_built + dropin, bg_floor=bg_floor + dropin,
                drop=drop, keep=keep, dropin=dropin)

def finish(S, Y):
    """full 17x17 block: members as designed, dropped rows 0.1 G (floor), dropped cols 0.2 G."""
    Z = Y.copy()
    for d in S['drop']:
        Z[d, :] = 0.1 * S['G'][d, :] * S['pos_all'][d, :]; Z[:, d] = 0.1 * S['G'][:, d] * S['pos_all'][:, d]   # DEVIATIONS C1: member -> dropped at the 0.1 G floor (was 0.2 G)
    np.fill_diagonal(Z, 0); return Z

def top4(col): return np.sort(col)[-4:].sum()

def flat(S, c, T4):
    pos, lo, hi = S['pos'], S['lo'], S['hi']; Y = np.zeros((17, 17)); info = []
    for j in range(17):
        if j in S['drop']: info.append(dict(c_j=0., feasible=True)); continue
        P = pos[:, j]
        def colfor(cj): v = np.zeros(17); v[P] = np.clip(cj, lo[P, j], hi[P, j]); return v
        capj = CAP - S['bg_floor'][j]
        a, b = 0.0, c
        if top4(colfor(c)) <= T4 + 1e-9 and colfor(c).sum() <= capj + 1e-9: cj = c
        else:
            for _ in range(50):
                m = (a + b) / 2; v = colfor(m)
                a, b = (m, b) if (top4(v) <= T4 + 1e-9 and v.sum() <= capj + 1e-9) else (a, m)
            cj = a
        v = colfor(cj); feas = top4(v) <= T4 + 1e-6 and v.sum() <= capj + 1e-6   # infeasible if lo alone breaks a bound
        Y[:, j] = v; info.append(dict(c_j=round(cj, 4), feasible=bool(feas)))
    return Y, info

def background(S, Y):
    """background factor per member: keep the built background if block + built <= CAP, else scale non-member->member down (not below 0.1 G)."""
    net, A, non = S['net'], S['A'], S['non']; Xbg = S['Xm'][np.ix_(non, A)].copy(); Gb = net.G[np.ix_(non, A)]
    for j in range(17):
        if j in S['drop']: continue
        room = CAP - Y[:, j].sum()          # Y = finish()ed block: already contains the dropped rows (dropin)
        if Xbg[:, j].sum() > room:
            # bisection on a common factor f in [0.1, current/G] applied as min(current, f*G), floor 0.1 G
            a, b = 0.1, 0.2
            for _ in range(50):
                m = (a + b) / 2; s = np.minimum(S['Xm'][np.ix_(non, [A[j]])][:, 0], m * Gb[:, j]).sum()
                a, b = (m, b) if s <= room else (a, m)
            Xbg[:, j] = np.maximum(np.minimum(S['Xm'][np.ix_(non, [A[j]])][:, 0], a * Gb[:, j]), 0.1 * Gb[:, j])
    return Xbg

def cascade(Y, m, n_cues=400, seed=0, Teff=TEFF, scale=1.0):
    rs = np.random.RandomState(seed); F = Y * scale; ok = 0; k = Y.shape[0]
    for _ in range(n_cues):
        f = np.zeros(k, bool); f[rs.choice(k, m, replace=False)] = True
        while True:
            new = (f.astype(float) @ F >= Teff - 1e-9) & ~f
            if not new.any(): break
            f |= new
        ok += f.all()
    return ok / n_cues

def worst4(Y): return float(max(top4(Y[:, j]) for j in range(Y.shape[1])))

def flags(S, Y, Xbg):
    kp = S['keep']; Ym = Y[np.ix_(kp, kp)]; nk = len(kp)
    tot = (Y.sum(0) + Xbg.sum(0))[kp]      # Y = finish()ed block (dropped rows included once)
    m50, m75 = int(np.ceil(0.5 * nk)), int(np.ceil(0.75 * nk))
    return dict(n_members=nk, rho=float(np.max(np.abs(np.linalg.eigvals(Ym)))), max_pair=float(Y.max()), block_in_max=float(Ym.sum(0).max()), total_in_max=float(tot.max()),
                members_over_cap=int((tot > CAP + 1e-6).sum()), worst4=worst4(Ym), min_in=float(Ym.sum(0).min()),
                bg_scaled_members=int(sum(1 for j in kp if Xbg[:, j].sum() < S['Xm'][np.ix_(S['non'], [S['A'][j]])].sum() - 1e-6)),
                casc50=cascade(Ym, m50), casc75=cascade(Ym, m75), casc50_x095=cascade(Ym, m50, scale=0.95), casc25_any=1.0 - cascade_silent(Ym))

def cascade_silent(Y, n_cues=400, seed=1, Teff=TEFF):
    rs = np.random.RandomState(seed); ok = 0; k = Y.shape[0]
    for _ in range(n_cues):
        f = np.zeros(k, bool); f[rs.choice(k, 4, replace=False)] = True
        ok += not ((f.astype(float) @ Y >= Teff - 1e-9) & ~f).any()
    return ok / n_cues

def e20p(S, T4, seed):
    """projected E20: lower each column's largest weights (water level from the top) until top-4 <= T4, then cap (background first, then uniform column cut)."""
    Y = np.load(R + 'math_tests/p2_E20_s%d.npy' % seed).copy(); lo = S['lo']
    for j in range(17):
        if j in S['drop']: Y[:, j] = 0; continue
        col = Y[:, j]; P = S['pos'][:, j]; col[~P] = 0
        if top4(col) > T4:
            a, b = 0., col.max()
            for _ in range(60):
                m = (a + b) / 2; v = np.where(P, np.maximum(np.minimum(col, m), lo[:, j]), 0.); a, b = (m, b) if top4(v) <= T4 else (a, m)
            col = np.where(P, np.maximum(np.minimum(col, a), lo[:, j]), 0.)
        capj = CAP - S['bg_floor'][j]
        if col.sum() > capj:
            a, b = 0., 1.
            for _ in range(60):
                m = (a + b) / 2; v = np.where(P, np.maximum(col * m, lo[:, j]), 0.); a, b = (m, b) if v.sum() <= capj else (a, m)
            col = np.where(P, np.maximum(col * a, lo[:, j]), 0.)
        Y[:, j] = col
    for d in S['drop']: Y[d, :] = 0
    return Y

def make(seed, fam, T4, c=None, drop=()):
    S = setup(seed, drop)
    Y = flat(S, c, T4)[0] if fam == 'F' else e20p(S, T4, seed)
    Z = finish(S, Y); Xbg = background(S, Z); return S, Z, Xbg

if __name__ == '__main__':
    out = {}
    DROP = {66666: (), 77777: (0,)}     # s77777 member 0 = hub cell 3: background at the 0.1 G floor is 47.4 nS (cap leaves 2.1 nS)
    for seed in (66666, 77777):
        S = setup(seed, DROP[seed])
        print(seed, 'contacts', S['pos'].sum(0).tolist(), 'bg built', np.round(S['bg_built'], 1).tolist(), 'bg floor', np.round(S['bg_floor'], 1).tolist(), flush=True)
        for T4, c in list(itertools.product((9.0, 10.0, 11.0, 12.0), (1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0))) + [(t, None) for t in (9.0, 10.0, 11.0, 12.0)]:
            if c is None: Y = e20p(S, T4, seed); info = []; name = 'P_T%g_s%d' % (T4, seed)
            else: Y, info = flat(S, c, T4); name = 'F_T%g_c%g_s%d' % (T4, c, seed)
            Z = finish(S, Y); Xbg = background(S, Z); fl = flags(S, Z, Xbg); fl['infeasible_cols'] = [j for j, d in enumerate(info) if not d['feasible']]
            fl['drop'] = [S['A'][d] for d in S['drop']]; out[name] = fl
            print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in fl.items()}, flush=True)
    json.dump(out, open(R + 'std_nes/c_cap/design_flat.json', 'w'), indent=1)
