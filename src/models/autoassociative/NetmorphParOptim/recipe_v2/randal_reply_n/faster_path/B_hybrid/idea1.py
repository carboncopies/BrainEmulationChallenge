"""Idea 1: pose-preserving D_synmax search. counter once (Dmax 0.3) per grown E4 model, thresholds per pathway."""
import json, time, numpy as np
from multiprocessing import Pool
from common import *
AL = ['s11111','s16180','s22222','s27182','s31415','s33333','s44444','s55555','s66666','s77777']
DS = [0.0005, 0.001, 0.002, 0.003, 0.004, 0.005, 0.006, 0.008, 0.0100, 0.0125, 0.0175, 0.025, 0.035, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3]
def job(a):
    d = lib(a); ct = d['types']; t = time.time(); pre, post, xyz, dist = candidates(d['seg_cell'], d['seg_kind'], d['p0'], d['p1'], ct, 0.3); secs = time.time() - t
    out = {}
    for D in DS: out[str(D)] = table(pre, post, dist, ct, dict(pp=D, pi=D, ip=D, ii=D))      # one common D (all pathways) sweep
    return a, secs, len(pre), out
if __name__ == '__main__':
    with Pool(10) as p: R = p.map(job, AL)
    json.dump(R, open('idea1.json', 'w'))
    print('candidates (dist<=0.3):', [r[2] for r in R], 'secs', [round(r[1], 1) for r in R])
    print('D | p_pp mean (min-max) | spp_pp | p_ip | spp_ip | p_pi spp_pi | p_ii spp_ii')
    for D in DS:
        g = lambda pw, k: np.array([r[3][str(D)][pw][k] for r in R])
        print('%.4f | %.3f (%.3f-%.3f) %.2f | %.3f %.2f | %.3f %.2f | %.3f %.2f' % (D, g('pp', 'p').mean(), g('pp', 'p').min(), g('pp', 'p').max(), g('pp', 'spp').mean(), g('ip', 'p').mean(), g('ip', 'spp').mean(), g('pi', 'p').mean(), g('pi', 'spp').mean(), g('ii', 'p').mean(), g('ii', 'spp').mean()))
