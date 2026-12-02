import json, numpy as np, sys
from multiprocessing import Pool
from common import *
sys.path.insert(0, A); import metrics as MT
AL = ['s11111','s16180','s22222','s27182','s31415','s33333','s44444','s55555','s66666','s77777']
def job(a):
    d = lib(a); ct = d['types']; pre, post, xyz, dist = candidates(d['seg_cell'], d['seg_kind'], d['p0'], d['p1'], ct, 0.3); out = {}
    for Dpp in (0.001, 0.002, 0.003):
        for Dip in (0.03, 0.035, 0.05):
            m = ((ct[pre] == 'pyramidal') & (ct[post] == 'pyramidal') & (dist <= Dpp)) | ((ct[pre] == 'interneuron') & (ct[post] == 'pyramidal') & (dist <= Dip)) | ((ct[pre] == 'pyramidal') & (ct[post] == 'interneuron') & (dist <= 0.03)) | ((ct[pre] == 'interneuron') & (ct[post] == 'interneuron') & (dist <= 0.03))
            o = MT.evaluate(d['seg_cell'], d['seg_kind'], d['p0'].astype(float), d['p1'].astype(float), ct, d['soma'], d['soma_r'], pre[m], post[m], xyz[m]); v = MT.violations(o); out['%g_%g' % (Dpp, Dip)] = dict(o=o, v=v)
    return a, out
if __name__ == '__main__':
    with Pool(10) as p: R = p.map(job, AL)
    json.dump(R, open('idea1b.json', 'w'))
    for key in R[0][1]:
        n = {k: sum(r[1][key]['v'][k] == 0 for r in R) for k in R[0][1][key]['v']}
        print(key, 'seeds meeting (of 10):', n, '| mean p_pp %.3f spp_pp %.2f spp_ip %.2f (min %.2f) reach %.0f ball_ax_pyr %.0f ball_ax_int %.0f' % tuple(np.mean([r[1][key]['o'][k] for r in R]) if k != 'spp_ip' else 0 for k in ('p_pp',)) if False else '', end='')
        o = [r[1][key]['o'] for r in R]; print(' p_pp %.3f spp_pp %.2f | spp_ip mean %.2f min %.2f | reach %.0f | ball ax P %.0f I %.0f de %.2f %.2f' % (np.mean([x['p_pp'] for x in o]), np.mean([x['spp_pp'] for x in o]), np.mean([x['spp_ip'] for x in o]), min(x['spp_ip'] for x in o), np.mean([x['reach_int_ax'] for x in o]), np.mean([x['ball_ax_pyr'] for x in o]), np.mean([x['ball_ax_int'] for x in o]), np.mean([x['ball_de_pyr'] for x in o]), np.mean([x['ball_de_int'] for x in o])))
