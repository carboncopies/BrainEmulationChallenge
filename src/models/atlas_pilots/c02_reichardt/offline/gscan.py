import sys, numpy as np, standin as S
from nscan import noise
S.GL,S.CM=20.,100.
rate,gn=float(sys.argv[1]),float(sys.argv[2]); n=200; rs=np.random.RandomState(9)
for G in [9.5,10.0,10.5]:
    row=[]
    for dt in [-8,-2,0,2,4,6,8,10,12,14]:
        A=40+rs.normal(0,1,(n,1)); B=40+dt+rs.normal(0,1,(n,1))
        nz=[(noise(rs,n,120,rate),gn,1.0) for _ in range(4)]
        sp=S.simulate([(A,G,9.0),(B,G,1.0)]+nz,120); row.append(np.mean([sum(1 for x in s if 15<=x<105) for s in sp]))
    for c in ['A','blank']:
        A=(40+rs.normal(0,1,(n,1))) if c=='A' else np.full((n,1),np.nan); B=np.full((n,1),np.nan)
        nz=[(noise(rs,n,120,rate),gn,1.0) for _ in range(4)]
        sp=S.simulate([(A,G,9.0),(B,G,1.0)]+nz,120); row.append(np.mean([sum(1 for x in s if 15<=x<105) for s in sp]))
    print('noise',rate,gn,'G',G,'dt -8 -2 0 2 4 6 8 10 12 14 | A blank:',' '.join('%.2f'%r for r in row),flush=True)
