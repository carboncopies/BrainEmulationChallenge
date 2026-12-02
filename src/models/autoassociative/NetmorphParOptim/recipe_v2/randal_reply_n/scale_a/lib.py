import json,numpy as np
D=json.load(open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/pairs_all.json'))
GU=0.98  # nS per synapse (measured: g quantised at 0.98)
def real(k):
    r=D[k]; n=r['n']; G=np.zeros((n,n)); G[r['i'],r['j']]=r['g']; return G,np.array(r['pos'])
def score(G,P):
    S=G[np.ix_(P,P)]; inp=S.sum(0); return inp.min()+0.05*inp.sum()
def best_set(G,K,rs,restarts=40):
    N=len(G); A=(G>0); U=(A|A.T).astype(float); best=None
    deg=U.sum(1)
    for r in range(restarts):
        c=int(rs.choice(N,p=(deg+0.1)/(deg+0.1).sum())); P=[c]
        while len(P)<K:
            link=(G[P,:].sum(0)+G[:,P].sum(1))+rs.rand(N)*1e-3; link[P]=-1; P.append(int(np.argmax(link)))
        cur=score(G,P)
        for it in range(60):
            imp=False
            for wi in rs.permutation(K):
                Pm=[P[i] for i in range(K) if i!=wi]
                Gin=G[np.ix_(Pm,Pm)]; base=Gin.sum(0)             # member inputs from remaining members
                cin=G[Pm,:].sum(0)                                   # candidate input from Pm
                mem=base[None,:]+G[:,Pm]                             # (N,K-1)
                mn=np.minimum(mem.min(1),cin); sm=mem.sum(1)+cin
                sc=mn+0.05*sm; sc[Pm]=-1; sc[P[wi]]=-1
                c=int(np.argmax(sc))
                if sc[c]>cur+1e-9: P[wi]=c; cur=sc[c]; imp=True
            if not imp: break
        if best is None or cur>best[0]: best=(cur,sorted(P))
    P=best[1]; S=G[np.ix_(P,P)]
    return dict(P=P,pairs=int((S>0).sum()),min_in=float(S.sum(0).min()),mean_in=float(S.sum(0).mean()))
