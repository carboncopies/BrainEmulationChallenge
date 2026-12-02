import sys, os, json, numpy as np
A = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/A_template'
sys.path.insert(0, A); os.chdir(A)
import contacts as CT
from scipy.spatial import cKDTree
def lib(alias): return np.load(A + '/lib/%s.npz' % alias)
def candidates(seg_cell, seg_kind, p0, p1, ctype, Dmax=0.3):
    """all geometric candidates (closest points inside both pieces) with distance <= Dmax: returns pre, post, xyz, dist"""
    ax = seg_kind == 0; de = seg_kind == 1; ap0 = p0[ax].astype(float); ap1 = p1[ax].astype(float); ac = seg_cell[ax]; dp0 = p0[de].astype(float); dp1 = p1[de].astype(float); dc = seg_cell[de]
    ma, pa_ = CT.subpieces(ap0, ap1); md, pd_ = CT.subpieces(dp0, dp1); Nd = len(dp0)
    sm = cKDTree(ma).sparse_distance_matrix(cKDTree(md), CT.PL + Dmax + 1e-9, output_type='ndarray')
    key = np.unique(pa_[sm['i']].astype(np.int64) * Nd + pd_[sm['j']]); ia = key // Nd; jd = key % Nd; k = ac[ia] != dc[jd]; ia = ia[k]; jd = jd[k]
    ok, dist, T = CT.closest(ap0[ia], ap1[ia], dp0[jd], dp1[jd]); ok &= dist <= Dmax
    return ac[ia][ok], dc[jd][ok], T[ok], dist[ok]
def table(pre, post, dist, ct, D):
    """pathway statistics for D = dict {'pp','pi','ip','ii'} thresholds"""
    ty = lambda s: np.where(ct == s)[0]; P = ty('pyramidal'); I = ty('interneuron'); out = {}; isP = np.isin
    for nm, (a, b) in dict(pp=(P, P), pi=(P, I), ip=(I, P), ii=(I, I)).items():
        m = isP(pre, a) & isP(post, b) & (dist <= D[nm]); n = int(m.sum()); pairs = len(set(zip(pre[m].tolist(), post[m].tolist()))); poss = len(a) * len(b) - (len(a) if nm[0] == nm[1] else 0)
        out[nm] = dict(n=n, pairs=pairs, p=pairs / poss, spp=(n / pairs if pairs else 0.))
    return out
