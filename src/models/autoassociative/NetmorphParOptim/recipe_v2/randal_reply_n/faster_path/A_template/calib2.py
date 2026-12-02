import sys, time, numpy as np
from contacts import *
d = np.load('lib/s16180.npz'); ct = d['types']; t0 = time.time()
pre, post, xyz = model_contacts2(d['seg_cell'], d['seg_kind'], d['p0'], d['p1'], ct); print('seconds', round(time.time() - t0, 1), len(pre))
p1_, q1_, x1 = model_contacts(d['seg_cell'], d['seg_kind'], d['p0'], d['p1'], ct)
a = set(zip(pre.tolist(), post.tolist(), np.round(xyz[:, 0], 4).tolist())); b = set(zip(p1_.tolist(), q1_.tolist(), np.round(x1[:, 0], 4).tolist())); print('same set:', a == b, len(a), len(b))
