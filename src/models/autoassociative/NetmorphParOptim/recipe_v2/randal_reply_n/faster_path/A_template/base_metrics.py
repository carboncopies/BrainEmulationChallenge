import sys, json, numpy as np
from multiprocessing import Pool
from place import *; from contacts import *; from metrics import *
def job(a):
    cells, d = library(a); out = {}
    # grown model itself
    sc, sk, p0, p1 = d['seg_cell'], d['seg_kind'], d['p0'].astype(float), d['p1'].astype(float); ct = d['types']
    out['grown'] = evaluate(sc, sk, p0, p1, ct, d['soma'], d['soma_r'], d['syn_pre'], d['syn_post'], d['syn_xyz'])
    rs = np.random.RandomState(7 + AL.index(a)); other = AL[(AL.index(a) + 1) % 10]; oc, _ = library(other)   # templates of ANOTHER model, same type counts
    pos = random_soma_positions(rs, [c['soma_r'] for c in oc]); yaw = rs.rand(len(oc)) * 2 * np.pi; sc, sk, p0, p1, ct2, soma, sr = assemble(oc, pos, yaw)
    pre, post, xyz = model_contacts2(sc, sk, p0, p1, ct2); out['placed'] = evaluate(sc, sk, p0, p1, ct2, soma, sr, pre, post, xyz)
    return a, out
if __name__ == '__main__':
    with Pool(10) as p: R = p.map(job, AL)
    json.dump(R, open('base_metrics.json', 'w'), indent=1)
    for key in ('grown', 'placed'):
        print(key, {k: round(float(np.mean([r[1][key][k] for r in R])), 3) for k in R[0][1][key]})
