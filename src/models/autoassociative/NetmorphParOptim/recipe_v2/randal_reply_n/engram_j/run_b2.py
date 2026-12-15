import numpy as np, json, time
from multiprocessing import Pool
import run_all, dlib, elib
stats=[]
for k,h in enumerate(run_all.NETS):
    n=np.rint(np.load('G_%s.npy'%h)/elib.GU); vals=n[n>0]; cnt=np.load(dlib.RN+'design_i/counts_%s.npz'%h)
    for D in ['0.03','0.05','0.1']:
        rs=np.random.RandomState(4242+k); M=n.copy(); new=(cnt['d'+D]>0)&(n==0); np.fill_diagonal(new,False)
        M[new]=rs.choice(vals,new.sum()); run_all.GR[(h,'b2_D'+D)]=M*elib.GU; nz=M[M>0]
        stats.append(dict(h=h,D=D,p=float((M>0).sum()/(128*127)),spp_mean=float(nz.mean()),spp_med=float(np.median(nz)),frac3=float((nz>=3).mean()),p_grown=float((n>0).sum()/(128*127))))
json.dump(stats,open('b2_graphs.json','w'),indent=1); print(stats,flush=True)
if __name__=='__main__':
    t=time.time(); A=['b2_D0.03','b2_D0.05','b2_D0.1']
    jobs=[(h,a,c,19,0.1,'cum','cue',False) for h in run_all.NETS for a in A for c in [0.25,0.5,0.75]]
    import os
    NW=int(os.environ.get('NWORK','16'))
    if os.path.exists('results_b2_single.json'): print('single: reusing results_b2_single.json (finished in the first launch)',flush=True)
    else:
        with Pool(NW) as P: res=[r for rr in P.map(run_all.single,jobs) for r in rr]
        json.dump(res,open('results_b2_single.json','w')); print('single',time.time()-t,flush=True)
    with Pool(NW) as P: cap=P.map(run_all.capacity,[(h,a,c,19,0.1,'cum',13) for h in run_all.NETS for a in A for c in [0.5,0.75]])
    json.dump(cap,open('results_b2_capacity.json','w')); print('capacity',time.time()-t,flush=True)
