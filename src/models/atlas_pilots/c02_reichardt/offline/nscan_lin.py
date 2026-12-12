import sys, numpy as np, standin as S
from nscan import noise
S.GL,S.CM=40.,100.
rs=np.random.RandomState(4); n=90
def run(G,tA,tB):
    A=np.full((n,1),tA)+rs.normal(0,1,(n,1)); B=np.full((n,1),tB)+rs.normal(0,1,(n,1))
    nz=[(noise(rs,n,120,100.),2.0,1.0) for _ in range(4)]
    sp=S.simulate([(A,G,9.0),(B,G,1.0)]+nz,120); return np.mean([sum(1 for x in s if 15<=x<105) for s in sp])
for G in [float(x) for x in sys.argv[1:]]:
    r0=run(G,np.nan,np.nan); rA=run(G,40,np.nan); rB=run(G,np.nan,40); P=rA+rB-r0
    X={dt:run(G,40,40+dt)-P for dt in [-20,-10,-4,0,2,4,12,16,20]}
    print('GN',G,'rA %.2f rB %.2f r0 %.2f'%(rA,rB,r0),'X:',' '.join('%+d:%.2f'%(k,v) for k,v in X.items()),flush=True)
