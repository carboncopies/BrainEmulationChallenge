import numpy as np
from lib import *
BINS=np.array([0,50,100,150,200,250,300,400,1e9])
def fit(k):
    r=D[k]; n=r['n']; pos=np.array(r['pos']); dist=np.linalg.norm(pos[:,None]-pos[None],axis=2)
    A=np.zeros((n,n)); A[r['i'],r['j']]=1; iu=~np.eye(n,dtype=bool); p=A[iu].mean()
    ph=[]
    for a,b in zip(BINS[:-1],BINS[1:]):
        m=iu&(dist>=a)&(dist<b); ph.append(A[m].mean() if m.sum()>30 else np.nan)
    ph=np.array(ph)
    for i in range(len(ph)):
        if np.isnan(ph[i]): ph[i]=ph[i-1]
    ind=A.sum(0); outd=A.sum(1)
    kin=max(ind.mean()**2/max(ind.var()-ind.mean(),0.3),0.3); kout=max(outd.mean()**2/max(outd.var()-outd.mean(),0.3),0.3)
    return dict(p=p,kernel=ph/ph.mean(),kin=kin,kout=kout,g=np.array(r['g']))
def pooled(keys):
    fs=[fit(k) for k in keys]
    return dict(p=np.mean([f['p'] for f in fs]),kernel=np.mean([f['kernel'] for f in fs],0),kin=np.mean([f['kin'] for f in fs]),kout=np.mean([f['kout'] for f in fs]),g=np.concatenate([f['g'] for f in fs]))
def positions(N,rs,R,T):
    r=R*np.sqrt(rs.rand(N)); th=2*np.pi*rs.rand(N); return np.c_[r*np.cos(th),r*np.sin(th),T*rs.rand(N)]
def gen(N,rs,F,p=None,R=185.,T=36.,gmult=1.0,kern=True,tail=None):
    p=F['p'] if p is None else p
    pos=positions(N,rs,R,T); d=np.linalg.norm(pos[:,None]-pos[None],axis=2)
    f=F['kernel'][np.minimum(np.searchsorted(BINS,d,side='right')-1,len(F['kernel'])-1)] if kern else np.ones((N,N))
    if tail is not None: f=np.where(d>=400,tail,f)
    wo=rs.gamma(F['kout'],1/F['kout'],N); wi=rs.gamma(F['kin'],1/F['kin'],N)
    M=wo[:,None]*wi[None,:]*f; np.fill_diagonal(M,0)
    lo,hi=0,1e3
    for _ in range(40):
        c=(lo+hi)/2; pm=np.minimum(1,c*M).sum()/(N*(N-1))
        if pm>p: hi=c
        else: lo=c
    A=rs.rand(N,N)<np.minimum(1,c*M); np.fill_diagonal(A,False)
    G=np.zeros((N,N)); G[A]=rs.choice(F['g'],A.sum())*gmult
    return G
