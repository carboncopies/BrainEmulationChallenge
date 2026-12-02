"""Idea 2 dilution: keep poses, scale soma xy positions about the region centre by a (arbors rigid, translated with the cell); region radius scaled by a. D = E4 recipe (0.0175 PP, 0.03 others) and the idea-1 setting (0.003 PP, 0.035 IP)."""
import json, numpy as np, sys
from multiprocessing import Pool
from common import *
sys.path.insert(0, A); import metrics as MT, place as PL
AL = ['s11111','s16180','s22222','s27182','s31415','s33333','s44444','s55555','s66666','s77777']; AF = [1.0, 1.25, 1.5, 2.0, 3.0]
def job(args):
    a, f = args; d = lib(a); ct = d['types']; c0 = np.array([0., 0., -300.]); sh = np.zeros((len(ct), 3)); sh[:, :2] = (f - 1) * (d['soma'][:, :2] - c0[:2])
    cs = d['seg_cell']; p0 = d['p0'].astype(float) + sh[cs]; p1 = d['p1'].astype(float) + sh[cs]; soma = d['soma'] + sh
    pre, post, xyz, dist = candidates(cs, d['seg_kind'], p0, p1, ct, 0.05); out = {}
    PL.REG['R'] = 120. * f; MT.REG['R'] = 120. * f
    for nm, D in (('E4', dict(pp=.0175, pi=.03, ip=.03, ii=.03)), ('I1', dict(pp=.003, pi=.03, ip=.035, ii=.03))):
        m = np.zeros(len(pre), bool)
        for pw, (x, y) in dict(pp=('pyramidal', 'pyramidal'), pi=('pyramidal', 'interneuron'), ip=('interneuron', 'pyramidal'), ii=('interneuron', 'interneuron')).items(): m |= (ct[pre] == x) & (ct[post] == y) & (dist <= D[pw])
        o = MT.evaluate(cs, d['seg_kind'], p0, p1, ct, soma, d['soma_r'], pre[m], post[m], xyz[m]); out[nm] = dict(o=o, v=MT.violations(o))
    return a, f, out
if __name__ == '__main__':
    with Pool(12) as p: R = p.map(job, [(a, f) for f in AF for a in AL])
    json.dump(R, open('idea2.json', 'w'))
    for nm in ('E4', 'I1'):
        print(nm, ' a | p_pp (min-max) spp_pp | p_ip spp_ip(min) | reach | ball axP axI deP deI | density kcells/mm3')
        for f in AF:
            o = [r[2][nm]['o'] for r in R if r[1] == f]; g = lambda k: np.mean([x[k] for x in o])
            print('%.2f | %.3f (%.3f-%.3f) %.2f | %.3f %.2f (%.2f) | %.0f | %.1f %.1f %.2f %.2f | %.0f' % (f, g('p_pp'), min(x['p_pp'] for x in o), max(x['p_pp'] for x in o), g('spp_pp'), g('p_ip'), g('spp_ip'), min(x['spp_ip'] for x in o), g('reach_int_ax'), g('ball_ax_pyr'), g('ball_ax_int'), g('ball_de_pyr'), g('ball_de_int'), 116 / (np.pi * (120 * f) ** 2 * 30) * 1e9 / 1e3))
