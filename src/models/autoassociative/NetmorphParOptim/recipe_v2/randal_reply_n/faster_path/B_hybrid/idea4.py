"""Idea 4: a fraction f of cells gets a random yaw about its own soma (rest keep the grown pose)."""
import json, numpy as np, sys
from multiprocessing import Pool
from common import *
sys.path.insert(0, A); import place as PL, metrics as MT, contacts as C2
SEEDS = ['s33333', 's55555', 's77777']; FS = [0., 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]
def job(args):
    a, f, k = args; cells, d = PL.library(a); N = len(cells); rs = np.random.RandomState(1000 * k + int(f * 100) + 7); rot = rs.rand(N) < f; yaw = np.where(rot, rs.rand(N) * 2 * np.pi, 0.)
    sc, sk, p0, p1, ct, soma, sr = PL.assemble(cells, d['soma'], yaw); pre, post, xyz = C2.model_contacts2(sc, sk, p0, p1, ct)
    o = MT.evaluate(sc, sk, p0, p1, ct, soma, sr, pre, post, xyz); return a, f, k, o, int(rot.sum())
if __name__ == '__main__':
    with Pool(12) as p: R = p.map(job, [(a, f, k) for a in SEEDS for f in FS for k in range(5)])
    json.dump(R, open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/B_hybrid/idea4.json', 'w'))
    print('f | p_pp mean | PP contact retention (model (1-f)^2+(1-(1-f)^2)*0.45) | spp_ip | spp_pp')
    cal = json.load(open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/A_template/calib_all.json')); real = {x[0]: x[3]['pyr>pyr']['contacts'] for x in cal}
    for f in FS:
        # retention needs contacts: recompute from p*pairs*spp not stored; use p_pp*poss*spp_pp
        ret = np.mean([r[3]['p_pp'] * 96 * 95 * r[3]['spp_pp'] / real[r[0]] for r in R if r[1] == f])
        print('%.2f | %.3f | %.3f (model %.3f) | %.2f | %.2f' % (f, np.mean([r[3]['p_pp'] for r in R if r[1] == f]), ret, (1 - f) ** 2 + (1 - (1 - f) ** 2) * 0.45, np.mean([r[3]['spp_ip'] for r in R if r[1] == f]), np.mean([r[3]['spp_pp'] for r in R if r[1] == f])))
