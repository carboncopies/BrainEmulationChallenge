import json
from multiprocessing import Pool
from nclib import *
CF=[('STD U.4 tr400 AMPA',dict(std=(.4,400.,False))),('STD U.3 tr800 AMPA',dict(std=(.3,800.,False))),('STD U.5 tr200 AMPA+NMDA',dict(std=(.5,200.,True))),('STD U.2 tr400 AMPA',dict(std=(.2,400.,False)))]
def job(a):
    nm,kw,f,r,sd=a; cl,meta=cues(sd,60,903); return (nm,f,r,sd,evaluate(sd,'E20',f,kw,cl,meta,r=r))
if __name__=='__main__':
    J=[(nm,kw,f,r,sd) for nm,kw in CF for f in (0.9,0.95,1.0) for r in (0.56,1.0) for sd in (66666,77777)]
    with Pool(16) as p: R=p.map(job,J)
    json.dump(R,open('robust.json','w'))
    for nm,f,r,sd,a in R: print('%-26s f%.2f r%.2f %d  p75 %d/60 p50 %d/60 p25 recruit %d/60 p1 %d/60'%(nm,f,r,sd,a['p75']['comp_end'],a['p50']['comp_end'],a['p25']['anyunc'],a['p1']['anyunc']))
