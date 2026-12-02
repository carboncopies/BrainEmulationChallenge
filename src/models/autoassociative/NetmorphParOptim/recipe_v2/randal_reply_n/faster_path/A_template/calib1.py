import sys, time, json, numpy as np
from contacts import *
alias = sys.argv[1]; d = np.load('lib/%s.npz' % alias); ct = d['types']; t0 = time.time()
pre, post, xyz = model_contacts(d['seg_cell'], d['seg_kind'], d['p0'], d['p1'], ct); dt = time.time() - t0
mine = pathway_table(pre, post, ct)
# real synapses: one contact per AMPAR/GABAR line
real = pathway_table(d['syn_pre'], d['syn_post'], ct)
print(alias, 'seconds', round(dt, 1), 'candidates', len(pre), 'real contacts', len(d['syn_pre']))
for k in mine: print(' %s mine %s | real %s | ratio contacts %.3f' % (k, {a: round(b, 3) for a, b in mine[k].items()}, {a: round(b, 3) for a, b in real[k].items()}, mine[k]['contacts'] / max(real[k]['contacts'], 1)))
