import numpy as np, itertools
rs=np.random.RandomState(2)
def meets(A,K,d):
    n=len(A)
    for S in itertools.combinations(range(n),K):
        if (A[np.ix_(S,S)].sum(0)>=d).all(): return True
    return False
def group(q,n=8):
    A=(rs.rand(n,n)<q).astype(int); np.fill_diagonal(A,0); return A
print('q  P(group of 8 meets K8 d>=4)  P(some 6-subset meets K6 d>=5)')
for q in (0.25,0.4,0.5,0.6,0.7,0.8,0.9):
    a=np.mean([meets(group(q),8,4) for _ in range(2000)]); b=np.mean([meets(group(q),6,5) for _ in range(2000)]); print(q,round(a,3),round(b,3))
# growth-level: q_growth lognormal median .25 80% [.10,.55]; 36 groups (3 seeds x 12) hi-dm arm; plus G2/mid arms ignored
sig=np.log(.55/.10)/(2*1.2816); res=[]
for t in range(300):
    q=min(0.97,np.exp(np.log(.25)+sig*rs.randn()))
    res.append((any(meets(group(q),8,4) for _ in range(12)),any(meets(group(q),6,5) for _ in range(12)),q))
r=np.array(res,float); print('per-seed P(any of 12 groups meets K8 bar) %.3f  K6 bar %.3f ; P(q>=0.6) %.3f'%(r[:,0].mean(),r[:,1].mean(),(r[:,2]>=.6).mean()))
print('P over 3 hi-dm seeds (any) K8 %.3f K6 %.3f'%(1-(1-r[:,0].mean())**3,1-(1-r[:,1].mean())**3))
