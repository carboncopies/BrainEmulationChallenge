"""Vectorised NetMorph contact rule on segment sets. Candidate synapse = axon piece PQ x dendrite piece RS of different cells whose carrier-line closest points both lie inside the pieces
(fractions in [0,1]) and are <= D_synmax(pre type, post type) apart: the patched C++ rule (conditions A, B1, B2, frac_T_PQ = tx/PQ; LINE379_NOTE toy test confirms equivalence).
Contacts are returned as (pre_cell, post_cell, x, y, z) per candidate. Candidate generation: cKDTree of piece midpoints, binned by half-length."""
import numpy as np
from scipy.spatial import cKDTree
DSYN = {('pyramidal', 'pyramidal'): 0.0175, ('pyramidal', 'interneuron'): 0.03, ('interneuron', 'pyramidal'): 0.03, ('interneuron', 'interneuron'): 0.03}
BINS = np.array([0., 2., 4., 8., 16., 32., 64., 1e9])
def closest(P, Q, R, S):
    u = Q - P; v = S - R; w = P - R; a = (u * u).sum(1); b = (u * v).sum(1); c = (v * v).sum(1); d = (u * w).sum(1); e = (v * w).sum(1); den = a * c - b * b
    ok = (a > 1e-12) & (c > 1e-12) & (den > 1e-9 * np.maximum(a * c, 1e-30)); den = np.where(ok, den, 1.0)
    s = (b * e - c * d) / den; t = (a * e - b * d) / den
    ok &= (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
    T = P + s[:, None] * u; U = R + t[:, None] * v; return ok, np.linalg.norm(T - U, axis=1), T
def count_pairs(ax_p0, ax_p1, ax_cell, de_p0, de_p1, de_cell, ctype, dsyn=DSYN, same_cell_ok=False):
    """ctype: array of cell type strings. returns pre, post, xyz of every candidate."""
    La = np.linalg.norm(ax_p1 - ax_p0, axis=1) / 2; Ld = np.linalg.norm(de_p1 - de_p0, axis=1) / 2
    ma = (ax_p0 + ax_p1) / 2; md = (de_p0 + de_p1) / 2; Dmax = max(dsyn.values())
    ba = np.clip(np.digitize(La, BINS) - 1, 0, len(BINS) - 2); bd = np.clip(np.digitize(Ld, BINS) - 1, 0, len(BINS) - 2)
    out_pre, out_post, out_xyz = [], [], []
    trees_d = {}; 
    for j in range(len(BINS) - 1):
        idj = np.where(bd == j)[0]
        if len(idj): trees_d[j] = (idj, cKDTree(md[idj]))
    for i in range(len(BINS) - 1):
        ida = np.where(ba == i)[0]
        if not len(ida): continue
        ta = cKDTree(ma[ida])
        for j, (idj, td) in trees_d.items():
            r = min(BINS[i + 1], La[ida].max() + 1e-9) + min(BINS[j + 1], Ld[idj].max() + 1e-9) + Dmax
            sm = ta.sparse_distance_matrix(td, r, output_type='ndarray')
            if not len(sm): continue
            ia = ida[sm['i']]; jd = idj[sm['j']]
            keep = (ax_cell[ia] != de_cell[jd]) if not same_cell_ok else np.ones(len(ia), bool); ia = ia[keep]; jd = jd[keep]
            ok, dist, T = closest(ax_p0[ia], ax_p1[ia], de_p0[jd], de_p1[jd])
            pa = ctype[ax_cell[ia]]; pd = ctype[de_cell[jd]]
            D = np.where((pa == 'pyramidal') & (pd == 'pyramidal'), dsyn[('pyramidal', 'pyramidal')], dsyn[('pyramidal', 'interneuron')])
            ok &= dist <= D
            out_pre.append(ax_cell[ia][ok]); out_post.append(de_cell[jd][ok]); out_xyz.append(T[ok])
    if not out_pre: return np.zeros(0, int), np.zeros(0, int), np.zeros((0, 3))
    return np.concatenate(out_pre), np.concatenate(out_post), np.vstack(out_xyz)
def model_contacts(seg_cell, seg_kind, p0, p1, ctype):
    ax = seg_kind == 0; de = seg_kind == 1
    return count_pairs(p0[ax].astype(float), p1[ax].astype(float), seg_cell[ax], p0[de].astype(float), p1[de].astype(float), seg_cell[de], ctype)
def pathway_table(pre, post, ctype):
    t = ctype; out = {}
    for a in ('pyramidal', 'interneuron'):
        for b in ('pyramidal', 'interneuron'):
            ia = np.where(t == a)[0]; ib = np.where(t == b)[0]; m = np.isin(pre, ia) & np.isin(post, ib)
            n = int(m.sum()); pairs = len(set(zip(pre[m].tolist(), post[m].tolist()))); poss = len(ia) * len(ib) - (len(ia) if a == b else 0)
            out['%s>%s' % (a[:3], b[:3])] = dict(contacts=n, pairs=pairs, p=pairs / poss, per_pair=n / pairs if pairs else 0.)
    return out

# ---- faster candidate generation: split pieces into sub-pieces <= PL um; any crossing has its two contact points in sub-pieces whose midpoints are <= PL/2+PL/2+D apart (exact, no misses)
PL = 2.0
def subpieces(p0, p1):
    L = np.linalg.norm(p1 - p0, axis=1); n = np.maximum(1, np.ceil(L / PL).astype(int)); par = np.repeat(np.arange(len(L)), n); k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    f = (k + 0.5) / n[par]; return p0[par] + (p1[par] - p0[par]) * f[:, None], par
def count_pairs2(ax_p0, ax_p1, ax_cell, de_p0, de_p1, de_cell, ctype, dsyn=DSYN, chunk=4000000):
    Dmax = max(dsyn.values()); ma, pa_ = subpieces(ax_p0, ax_p1); md, pd_ = subpieces(de_p0, de_p1); Nd = len(de_p0)
    td = cKDTree(md); ta = cKDTree(ma); sm = ta.sparse_distance_matrix(td, PL + Dmax + 1e-9, output_type='ndarray')
    if not len(sm): return np.zeros(0, int), np.zeros(0, int), np.zeros((0, 3))
    key = np.unique(pa_[sm['i']].astype(np.int64) * Nd + pd_[sm['j']]); ia = key // Nd; jd = key % Nd
    keep = ax_cell[ia] != de_cell[jd]; ia = ia[keep]; jd = jd[keep]
    ok, dist, T = closest(ax_p0[ia], ax_p1[ia], de_p0[jd], de_p1[jd])
    D = np.where((ctype[ax_cell[ia]] == 'pyramidal') & (ctype[de_cell[jd]] == 'pyramidal'), dsyn[('pyramidal', 'pyramidal')], dsyn[('pyramidal', 'interneuron')])
    ok &= dist <= D; return ax_cell[ia][ok], de_cell[jd][ok], T[ok]
def model_contacts2(seg_cell, seg_kind, p0, p1, ctype):
    ax = seg_kind == 0; de = seg_kind == 1
    return count_pairs2(p0[ax].astype(float), p1[ax].astype(float), seg_cell[ax], p0[de].astype(float), p1[de].astype(float), seg_cell[de], ctype)
