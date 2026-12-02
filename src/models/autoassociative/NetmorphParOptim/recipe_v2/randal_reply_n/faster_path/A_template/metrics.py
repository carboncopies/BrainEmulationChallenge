"""Target metrics of a placed network via the realism-tester code (rt.stats.compute) + ball index (rt.grids formula) + tortuosity-free length stats."""
import sys, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/realism_tester')
from rt.model import Model; from rt import stats as S
from place import REG
def ball_index(sc, sk, p0, p1, ctype, kind, typ):
    L = np.linalg.norm(p1 - p0, axis=1); n = np.maximum(1, np.ceil(L / 10.).astype(int)); seg = np.repeat(np.arange(len(L)), n); k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    f = (k + .5) / n[seg]; mid = p0[seg] + (p1[seg] - p0[seg]) * f[:, None]; pl = (L / n)[seg]; s = (sk[seg] == kind) & (ctype[sc[seg]] == typ)
    c = REG['center']; R = REG['R']; hz = REG['T'] / 2; r = np.hypot(mid[:, 0] - c[0], mid[:, 1] - c[1]); dz = np.abs(mid[:, 2] - c[2]); ss = s & (dz <= hz)
    inner = ss & (r < R / 3); rim = ss & (r >= 2 * R / 3) & (r < R)
    di = pl[inner].sum() / (np.pi * (R / 3) ** 2 * 2 * hz); dr = pl[rim].sum() / (np.pi * (R ** 2 - (2 * R / 3) ** 2) * 2 * hz); return float(di / dr) if dr > 0 else float('inf')
def evaluate(sc, sk, p0, p1, ctype, soma, soma_r, pre, post, xyz):
    sign = np.where(ctype[pre] == 'pyramidal', 1, -1)
    m = Model(list(ctype), soma, soma_r, sc, sk, p0, p1, None, pre, post, xyz, sign, dict(shape='disc', center=list(REG['center']), radius=REG['R'], thickness=REG['T'], volume_um3=float(np.pi * REG['R'] ** 2 * REG['T']), name='placed', source='template placement'), {})
    res, info = S.compute(m)
    out = dict(p_pp=res['conn_prob.pyramidal.to.pyramidal']['mean'], p_pi=res['conn_prob.pyramidal.to.interneuron']['mean'], p_ip=res['conn_prob.interneuron.to.pyramidal']['mean'], p_ii=res['conn_prob.interneuron.to.interneuron']['mean'],
        spp_pp=res['syn_per_pair.pyramidal.to.pyramidal']['mean'], spp_ip=res['syn_per_pair.interneuron.to.pyramidal']['mean'], spp_pi=res['syn_per_pair.pyramidal.to.interneuron']['mean'], spp_ii=res['syn_per_pair.interneuron.to.interneuron']['mean'],
        reach_int_ax=res['reach_max.axon.interneuron']['mean'], reach_pyr_ax=res['reach_max.axon.pyramidal']['mean'], len_int_ax=res['length.axon.interneuron']['mean'], len_pyr_ax=res['length.axon.pyramidal']['mean'],
        len_int_de=res['length.dendrite.interneuron']['mean'], len_pyr_de=res['length.dendrite.pyramidal']['mean'])
    for kind, kn in ((0, 'ax'), (1, 'de')):
        for typ in ('pyramidal', 'interneuron'): out['ball_%s_%s' % (kn, typ[:3])] = ball_index(sc, sk, p0, p1, ctype, kind, typ)
    return out
TARGETS = dict(p_pp=(0.009, 0.10), spp_ip=(4.0, 1e9), reach_int_ax=(390., 870.), ball_ax_pyr=(0.5, 2.), ball_ax_int=(0.5, 2.), ball_de_pyr=(0.5, 2.), ball_de_int=(0.5, 2.))
def violations(o): return {k: (0. if lo <= o[k] <= hi else float(min(abs(o[k] - lo), abs(o[k] - hi))) ) for k, (lo, hi) in TARGETS.items()}
