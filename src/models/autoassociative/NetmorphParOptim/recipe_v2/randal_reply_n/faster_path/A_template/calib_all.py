import json, time, numpy as np
from multiprocessing import Pool
from contacts import *
AL = ['s11111','s16180','s22222','s27182','s31415','s33333','s44444','s55555','s66666','s77777']
def job(a):
    d = np.load('lib/%s.npz' % a); ct = d['types']; t0 = time.time(); pre, post, xyz = model_contacts2(d['seg_cell'], d['seg_kind'], d['p0'], d['p1'], ct); dt = time.time() - t0
    return a, dt, pathway_table(pre, post, ct), pathway_table(d['syn_pre'], d['syn_post'], ct)
if __name__ == '__main__':
    with Pool(10) as p: R = p.map(job, AL)
    json.dump(R, open('calib_all.json', 'w'), indent=1)
    print('seed secs | contacts mine/real per pathway')
    for a, dt, m, r in R: print(a, '%.1f' % dt, ' '.join('%s %.3f' % (k, m[k]['contacts'] / max(r[k]['contacts'], 1)) for k in m))
    for k in R[0][2]:
        rr = np.array([m[k]['contacts'] / max(r[k]['contacts'], 1) for _, _, m, r in R]); print(k, 'ratio min %.3f max %.3f' % (rr.min(), rr.max()), 'real p mean %.3f' % np.mean([r[k]['p'] for _, _, m, r in R]), 'real per-pair %.2f' % np.mean([r[k]['per_pair'] for _, _, m, r in R]))
