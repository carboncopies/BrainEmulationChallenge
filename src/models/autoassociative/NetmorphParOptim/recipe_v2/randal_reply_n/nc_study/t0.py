import time, numpy as np
from nclib import *
import rn as rn0
cl, meta = cues(66666, 6, 1); Y, G, pos = design(66666, 'BASE'); XN = np.minimum(Y, rn.NMDA_CAP*np.where(pos,G,0.))
t=time.time(); A=rn.sim(Y,XN,cl,T=300.,dt=0.1); print('new', time.time()-t); B=rn0.sim(Y,XN,cl,T=300.,dt=0.1); print('identical to rn.sim:', (A==B).all())
for nm,kw in [('std',dict(std=(0.5,300.))),('stdN',dict(std=(0.5,300.,True))),('gabab',dict(gabab=(0.2,40.,20.,150.,6.))),('tha',dict(tha=(2.,100.)))]:
    t=time.time(); a=agg(measure(rn.sim(Y,XN,cl,T=300.,dt=0.1,**kw),meta,0.1)); print(nm, round(time.time()-t,1), {k:(v['comp'],v['comp_end'],v['anyunc'],v['end']) for k,v in a.items()})
