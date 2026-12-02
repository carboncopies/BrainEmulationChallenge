"""Regression: rnt.sim == nc_study/rn_nc.sim at matched settings (members + rn's 7 lumped interneurons, default parameters)."""
import sys, time, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/B_timing')
import rnt
import rn_nc as RN
b = rnt.build('s66666'); cl, meta = rnt.events_for('s66666', b['A'])
M = dict(XA=b['XA'][:17, :17], XN=b['XN'][:17, :17])
XA, XN, XG = RN.full_matrices(M, nI=7, gPI=1.0, gIP=1.0)
t0 = time.time(); r0 = RN.sim(XA, XN, cl[:6], XG=XG, npyr=17, T=200.); t1 = time.time()
cv = rnt.cellvec(17, 7)
r1, _ = rnt.sim(XA, XN, XG, cl[:6], cv, T=200.); t2 = time.time()
d = int(np.abs(r0.astype(int) - r1.astype(int)).sum())
print('spikes rn', int(r0.sum()), 'rnt', int(r1.sum()), 'raster differences', d, 'times', round(t1 - t0, 2), round(t2 - t1, 2))
assert d == 0, d
print('OK identical')
