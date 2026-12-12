import sys, numpy as np, standin as S
S.GL,S.CM=20.,100.
def noise(rs,n,T,rate,dead=3.0):
    out=[]
    for _ in range(n):
        t,l=rs.exponential(1000/rate),[]
        while t<T: l.append(t); t+=dead+rs.exponential(1000/rate)
        out.append(l)
    m=max(1,max(map(len,out))); a=np.full((n,m),np.nan)
    for i,x in enumerate(out): a[i,:len(x)]=x
    return a
if __name__=="__main__":
  G=float(sys.argv[1]); rs=np.random.RandomState(5); n=300
  for rate,gn,ns in [(50,1.5,4),(100,1.0,4),(100,1.5,4),(200,1.0,4),(400,0.5,4),(400,0.75,4)]:
      res=[]
      for cond in ['blank','A','B','pref8','null-8','zero']:
          tA={'blank':np.nan,'A':40,'B':np.nan,'pref8':40,'null-8':40,'zero':40}[cond]
          tB={'blank':np.nan,'A':np.nan,'B':40,'pref8':48,'null-8':32,'zero':40}[cond]
          A=np.full((n,1),tA)+rs.normal(0,1,(n,1)); B=np.full((n,1),tB)+rs.normal(0,1,(n,1))
          nz=[(noise(rs,n,120,rate),gn,1.0) for _ in range(ns)] if rate else []
          sp=S.simulate([(A,G,9.0),(B,G,1.0)]+nz,120)
          res.append(np.mean([sum(1 for x in s if 15<=x<105) for s in sp]))
      print('G',G,'rate',rate,'gn',gn,'blank A B pref(+8) null(-8) zero:',' '.join('%.3f'%r for r in res),flush=True)
