"""(a) own soma positions, templates unchanged, random yaw  (b) random soma positions, templates from the same model, random yaw."""
import sys, json, time, numpy as np
from multiprocessing import Pool
from place import *; from contacts import *
def job(a):
    cells, d = library(a); out = {}
    for mode in ('ownpos_yaw', 'randpos_yaw'):
        rs = np.random.RandomState(abs(hash((a, mode))) % 2**31); N = len(cells)
        pos = d['soma'] if mode == 'ownpos_yaw' else random_soma_positions(rs, [c['soma_r'] for c in cells])
        yaw = rs.rand(N) * 2 * np.pi; sc, sk, p0, p1, ct, soma, sr = assemble(cells, pos, yaw); t0 = time.time()
        pre, post, xyz = model_contacts2(sc, sk, p0, p1, ct); out[mode] = (time.time() - t0, pathway_table(pre, post, ct))
    return a, out
if __name__ == '__main__':
    with Pool(10) as p: R = p.map(job, AL)
    json.dump(R, open('calib_place.json', 'w'), indent=1)
    real = json.load(open('calib_all.json'))
    for mode in ('ownpos_yaw', 'randpos_yaw'):
        print(mode)
        for k in R[0][1][mode][1]:
            mine = np.array([r[1][mode][1][k]['p'] for r in R]); rp = np.array([x[3][k]['p'] for x in real]); mc = np.array([r[1][mode][1][k]['per_pair'] for r in R]); rc = np.array([x[3][k]['per_pair'] for x in real])
            print('  %s p: placed %.3f +- %.3f vs grown %.3f +- %.3f | per pair placed %.2f vs grown %.2f | contacts ratio %.2f' % (k, mine.mean(), mine.std(), rp.mean(), rp.std(), mc.mean(), rc.mean(), np.mean([r[1][mode][1][k]['contacts'] / max(x[3][k]['contacts'], 1) for r, x in zip(R, real)])))
        print('  seconds', np.mean([r[1][mode][0] for r in R]))
