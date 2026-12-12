import sys, numpy as np, standin as S
from nscan import noise
gl,vr,rate,gn=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); S.GL,S.CM,S.VRESET=gl,100.,vr
# find G window edge noise-free: smallest G where sep 0 fires
for G in np.arange(6,30,0.25):
    A=np.array([[40.]]);B=np.array([[48.]])
    if S.simulate([(A,G,9.0),(B,G,1.0)],120)[0]: break
G0=G; n=200; rs=np.random.RandomState(9)
for G in [G0+0.25,G0+0.5,G0+1.0]:
    row=[]
    for dt in [-4,-2,0,1,2,4,8,12,14,16]:
        A=40+rs.normal(0,1,(n,1)); B=40+dt+rs.normal(0,1,(n,1))
        nz=[(noise(rs,n,120,rate),gn,1.0) for _ in range(4)]
        sp=S.simulate([(A,G,9.0),(B,G,1.0)]+nz,120); row.append(np.mean([sum(1 for x in s if 15<=x<105) for s in sp]))
    A=40+rs.normal(0,1,(n,1)); nz=[(noise(rs,n,120,rate),gn,1.0) for _ in range(4)]
    sp=S.simulate([(A,G,9.0),(np.full((n,1),np.nan),G,1.0)]+nz,120); rA=np.mean([len(s) for s in sp])
    pk=max(row); nul=max(row[:3])
    print('gL %g Vr %g noise %g/%g G %.2f | dt -4 -2 0 1 2 4 8 12 14 16: %s | rA %.3f null/peak %.3f'%(gl,vr,rate,gn,G,' '.join('%.2f'%r for r in row),rA,nul/pk),flush=True)
