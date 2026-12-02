import time, numpy as np, cProfile, pstats
from contacts import *
d = np.load('lib/s16180.npz'); ct = d['types']
cProfile.run("model_contacts(d['seg_cell'], d['seg_kind'], d['p0'], d['p1'], ct)", 'prof.out')
pstats.Stats('prof.out').sort_stats('cumtime').print_stats(8)
