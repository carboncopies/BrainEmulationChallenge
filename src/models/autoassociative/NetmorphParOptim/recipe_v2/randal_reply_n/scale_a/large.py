import sys,json,time,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
from gen import *
F5=pooled(['regrow_s12345','regrow_s23456','regrow_s34567']); F10=pooled(['final_s12345','final_s23456','final_s34567','c1f_r1','c1f_r2','c1f_r3'])
CAP=6.86; ICAP=49.5; T=15.5
def select(A,K,rs,restarts=3,iters=150,dt=6):
    N=len(A); Af=A.astype(np.int16); best=None
    for r in range(restarts):
        S=list(rs.choice(N,K,replace=False))
        def obj(S): d=Af[np.ix_(S,S)].sum(0); return np.minimum(d,dt).sum()
        cur=obj(S)
        for it in range(iters):
            Sa=np.array(S); d=Af[np.ix_(S,S)].sum(0); order=np.argsort(d)[:6]; imp=False
            for wi in order:
                keep=np.delete(Sa,wi); dk=d[np.arange(K)!=wi]-Af[Sa[wi],keep]
                cand=Af[:,keep]                                  # (N,K-1): c -> member edges
                sc=np.minimum(dk[None,:]+cand,dt).sum(1)+np.minimum(Af[keep,:].sum(0),dt)
                sc[keep]=-1; sc[Sa[wi]]=-1; c=int(np.argmax(sc))
                if sc[c]>cur: S[wi]=c; cur=sc[c]; imp=True; d=Af[np.ix_(S,S)].sum(0); Sa=np.array(S); break
            if not imp: break
        if best is None or cur>best[0]: best=(cur,sorted(S))
    return best[1]
def stats(A,S):
    d=A[np.ix_(S,S)].sum(0); return dict(min=int(d.min()),p5=float(np.percentile(d,5)),mean=float(d.mean()))
def weights(A,sets):
    N=len(A); W=np.zeros((N,N))
    for S in sets:
        S=np.array(S); sub=A[np.ix_(S,S)]; d=sub.sum(0); w=np.minimum(CAP,ICAP/np.maximum(d,1)); W[np.ix_(S,S)]=np.maximum(W[np.ix_(S,S)],sub*w[None,:])
    return W
def cascade(W,cue,bg):
    N=len(W); f=np.zeros(N,bool); f[cue]=True
    tot=W.sum(0); sc=np.minimum(1.0,ICAP/np.maximum(tot,1e-9))   # per-cell cap
    Wc=W*sc[None,:]+bg
    for _ in range(40):
        new=(f.astype(float)@Wc>=T)&~f
        if not new.any(): break
        f|=new
    return f
def complete(A,S,rs,trials=20):
    W=weights(A,[S]); S=np.array(S); K=len(S); ok=[];fr=[]
    for t in range(trials):
        cue=rs.choice(S,int(round(.75*K)),replace=False); f=cascade(W,cue,0.0); fr.append(f[S].mean()); ok.append(f[S].all())
    return float(np.mean(ok)),float(np.mean(fr))
if __name__=='__main__':
    which=sys.argv[1]; out=[]
    for N,reps in ((500,5),(1000,5),(2000,3)):
        for p,F in ((0.03,F5),(0.05,F5),(0.10,F10)):
            for K in (20,40,60,100):
                row=dict(N=N,p=p,K=K,rand=[],sel=[],cmp_rand=[],cmp_sel=[])
                for rep in range(reps):
                    rs=np.random.RandomState(hash((N,int(p*100),K,rep))%2**31); G=gen(N,rs,F,p=p,R=185*np.sqrt(N/96),T=36.); A=G>0
                    Sr=sorted(rs.choice(N,K,replace=False)); Ss=select(A,K,rs)
                    row['rand'].append(stats(A,Sr)); row['sel'].append(stats(A,Ss)); row['cmp_rand'].append(complete(A,Sr,rs,10)); row['cmp_sel'].append(complete(A,Ss,rs,10))
                m=lambda k,f: float(np.mean([x[f] for x in row[k]]))
                print('N%4d p%.2f K%3d | random d min %.1f p5 %.1f mean %.1f | selected d min %.1f p5 %.1f mean %.1f | P(complete) rand %.2f sel %.2f frac sel %.2f'%(N,p,K,m('rand','min'),m('rand','p5'),m('rand','mean'),m('sel','min'),m('sel','p5'),m('sel','mean'),np.mean([x[0] for x in row['cmp_rand']]),np.mean([x[0] for x in row['cmp_sel']]),np.mean([x[1] for x in row['cmp_sel']])),flush=True)
                out.append(row); json.dump(out,open('large_%s.json'%which,'w'))
