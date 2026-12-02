"""Idea 3 cluster tiling: 7 grown models (different seeds) on a hexagonal tile, centre spacing S; counted pairwise (within each copy and every copy pair at its true offset), so memory stays small. D = E4 recipe."""
import json, numpy as np, itertools, sys
from multiprocessing import Pool
from common import *
AL = ['s11111','s16180','s22222','s27182','s31415','s33333','s44444']
DD = dict(pp=.0175, pi=.03, ip=.03, ii=.03)
def offsets(S): return [np.array([0., 0., 0.])] + [np.array([S * np.cos(k * np.pi / 3), S * np.sin(k * np.pi / 3), 0.]) for k in range(6)]
def pairjob(args):
    i, j, S = args; off = offsets(S); A_, B_ = lib(AL[i]), lib(AL[j])
    if i == j:
        cs = A_['seg_cell']; p0 = A_['p0'].astype(float); p1 = A_['p1'].astype(float); ct = A_['types']; nA = len(ct)
        pre, post, xyz, dist = candidates(cs, A_['seg_kind'], p0, p1, ct, 0.05); m = np.zeros(len(pre), bool)
        for pw, (x, y) in dict(pp=('pyramidal', 'pyramidal'), pi=('pyramidal', 'interneuron'), ip=('interneuron', 'pyramidal'), ii=('interneuron', 'interneuron')).items(): m |= (ct[pre] == x) & (ct[post] == y) & (dist <= DD[pw])
        return i, j, S, len(set(zip(pre[m].tolist(), post[m].tolist()))), int(m.sum()), None
    nA = len(A_['types']); cs = np.concatenate([A_['seg_cell'], B_['seg_cell'] + nA]); sk = np.concatenate([A_['seg_kind'], B_['seg_kind']])
    p0 = np.vstack([A_['p0'].astype(float) + off[i], B_['p0'].astype(float) + off[j]]); p1 = np.vstack([A_['p1'].astype(float) + off[i], B_['p1'].astype(float) + off[j]]); ct = np.concatenate([A_['types'], B_['types']])
    pre, post, xyz, dist = candidates(cs, sk, p0, p1, ct, 0.05); m = np.zeros(len(pre), bool)
    for pw, (x, y) in dict(pp=('pyramidal', 'pyramidal'), pi=('pyramidal', 'interneuron'), ip=('interneuron', 'pyramidal'), ii=('interneuron', 'interneuron')).items(): m |= (ct[pre] == x) & (ct[post] == y) & (dist <= DD[pw])
    cross = m & ((pre < nA) != (post < nA)); pp = (ct[pre] == 'pyramidal') & (ct[post] == 'pyramidal')
    return i, j, S, len(set(zip(pre[cross].tolist(), post[cross].tolist()))), int(cross.sum()), (int((cross & pp).sum()), len(set(zip(pre[cross & pp].tolist(), post[cross & pp].tolist()))))
if __name__ == '__main__':
    jobs = [(i, j, S) for S in (240., 360., 480.) for i in range(7) for j in range(i, 7)]
    with Pool(12) as p: R = p.map(pairjob, jobs)
    json.dump(R, open('idea3.json', 'w'))
    for S in (240., 360., 480.):
        w = [r for r in R if r[2] == S and r[0] == r[1]]; c = [r for r in R if r[2] == S and r[0] != r[1]]
        wp = sum(r[3] for r in w); wn = sum(r[4] for r in w); cp = sum(r[3] for r in c); cn = sum(r[4] for r in c); cpp = sum(r[5][0] for r in c); cppp = sum(r[5][1] for r in c)
        n = 7 * 116; npp = 7 * 96; poss_pp = npp * (npp - 1)
        # pyramidal pairs within: sum within pp pairs needs separate count; use per-model E4 values from calib_all (pp pairs)
        cal = json.load(open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/A_template/calib_all.json')); ppw = sum(x[2]['pyr>pyr']['pairs'] for x in cal if x[0] in AL)
        print('S=%d: contacts within %d cross %d (cross share %.3f); connected pairs within %d cross %d; Pyr->Pyr p: within-only %.4f, with cross %.4f (single copy mean %.3f, ONE connected 96-cell net)' % (S, wn, cn, cn / (wn + cn), wp, cp, ppw / poss_pp, (ppw + cppp) / poss_pp, ppw / 7 / (96 * 95)))
