import numpy as np, glob, os, re
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
GU=0.98
def netdir(h):
    t=open(RN+'combo_h/farm/cbh/jobs/%s/job.log'%h,errors='replace').read(); return re.search(r'NETMORPH_OUT .*dir=(\S+)',t).group(1).rstrip('/')
def load_counts(d):
    """n[i,j] grown AMPAR synapse counts pyr->pyr (pyramid index order), plus per-pair positions ignored."""
    lab,typ=[],[]
    for l in open(glob.glob(d+'/*_net.txt.neurons')[0]):
        if l[0]=='#' or not l.strip(): continue
        p=l.strip().split(','); lab.append(p[1]); typ.append(p[2])
    typ=np.array(typ); P=[i for i,t in enumerate(typ) if t=='pyramidal']; idx={lab[i]:k for k,i in enumerate(P)}; n=len(P)
    N=np.zeros((n,n))
    for l in open(glob.glob(d+'/*.synapses')[0]):
        if l[0]=='#': continue
        p=l.split(',')
        if p[1]!='AMPAR': continue
        a,b=p[10],p[11]
        if a in idx and b in idx and a!=b: N[idx[a],idx[b]]+=1
    return N
def cue_bank(K,kc,R,rs):
    C=np.zeros((R,K),bool)
    for r in range(R): C[r,rs.choice(K,kc,replace=False)]=True
    return C
def validate(G,S,kc,Gneed,R=2000,seed=7,w=1.0):
    rs=np.random.RandomState(seed); K=len(S); GS=G[np.ix_(S,S)]*w; C=cue_bank(K,kc,R,rs)
    sums=C.astype(float)@GS; unc=~C; cov=(sums>=Gneed-1e-9)&unc
    frac=cov.sum(1)/(K-kc); complete=(cov.sum(1)==(K-kc))
    rate=cov.sum(0)/np.maximum(unc.sum(0),1)
    return dict(mean_cov=float(frac.mean()),p_complete=float(complete.mean()),worst_member=float(rate.min()),med_member=float(np.median(rate)))
def search(G,K,kc,Gneed,restarts=12,seed=1,R=64,sweeps=12,obj='A'):
    rs=np.random.RandomState(seed); N=len(G); best=None
    deg=(G>0).sum(0)+(G>0).sum(1)+0.1
    for rr in range(restarts):
        S=[int(rs.choice(N,p=deg/deg.sum()))]
        while len(S)<K:
            link=G[S,:].sum(0)+G[:,S].sum(1)+rs.rand(N)*1e-3; link[S]=-1; S.append(int(np.argmax(link)))
        if rr%2==1:  # perturb half the restarts
            for i in rs.choice(K,max(1,K//4),replace=False):
                c=int(rs.randint(N));
                if c not in S: S[i]=c
        S=list(S); C=cue_bank(K,kc,R,rs); Cf=C.astype(float); nun=K-kc
        def sc(S):
            GS=G[np.ix_(S,S)]; sums=Cf@GS; cov=(sums>=Gneed-1e-9)&~C
            rate=cov.sum(0)/np.maximum((~C).sum(0),1)
            if obj=='B': return np.log(rate+0.02).mean()+2*(cov.sum(1)==nun).mean()
            return cov.sum(1).mean()/nun+0.5*rate.min()
        cur=sc(S)
        for sw in range(sweeps):
            imp=False
            for w in rs.permutation(K):
                oth=[i for i in range(K) if i!=w]; So=[S[i] for i in oth]
                base=Cf[:,oth]@G[np.ix_(So,So)]                       # R,K-1
                cand=np.array([x for x in range(N) if x not in S or x==S[w]]); cand=cand[cand!=S[w]]
                GxO=G[np.ix_(cand,So)]                                 # Nc,K-1 (x as pre onto others)
                cw=Cf[:,w]
                so=base[:,None,:]+cw[:,None,None]*GxO[None,:,:]       # R,Nc,K-1
                unc_o=~C[:,oth]
                cov_o=(so>=Gneed-1e-9)&unc_o[:,None,:]
                sx=Cf[:,oth]@G[np.ix_(So,cand)]                        # R,Nc  (others as pre onto x)
                cov_x=(sx>=Gneed-1e-9)&(~C[:,w])[:,None]
                frac=(cov_o.sum(2)+cov_x)/nun                           # R,Nc
                rate_o=cov_o.sum(0)/np.maximum(unc_o.sum(0),1)[None,:]  # Nc,K-1
                rate_x=cov_x.sum(0)/max((~C[:,w]).sum(),1)
                minrate=np.minimum(rate_o.min(1),rate_x)
                if obj=='B':
                    lm=(np.log(rate_o+0.02).sum(1)+np.log(rate_x+0.02))/K; pc=((cov_o.sum(2)+cov_x)==nun).mean(0); scr=lm+2*pc
                else: scr=frac.mean(0)+0.5*minrate
                j=int(np.argmax(scr))
                if scr[j]>cur+1e-9: S[w]=int(cand[j]); cur=scr[j]; imp=True
            if not imp: break
        if best is None or cur>best[0]: best=(cur,sorted(S))
    return best[1]
def dmin_search(A,K,restarts=30,seed=1,sweeps=15):
    """maximise min member in-degree (binary A[i,j]=1 for i->j), tie mean in-degree."""
    rs=np.random.RandomState(seed); N=len(A); best=None; U=((A+A.T)>0).sum(1)+0.1
    for rr in range(restarts):
        S=[int(rs.choice(N,p=U/U.sum()))]
        while len(S)<K:
            link=A[S,:].sum(0)+A[:,S].sum(1)+rs.rand(N)*1e-3; link[S]=-1; S.append(int(np.argmax(link)))
        def val(S): d=A[np.ix_(S,S)].sum(0); return d.min()+0.01*d.mean()
        cur=val(S)
        for sw in range(sweeps):
            imp=False
            for w in rs.permutation(K):
                oth=[i for i in range(K) if i!=w]; So=[S[i] for i in oth]
                d_o=A[np.ix_(So,So)].sum(0)
                cand=np.array([x for x in range(N) if x not in S]) if K<N else np.array([])
                if len(cand)==0: break
                do=d_o[None,:]+A[np.ix_(cand,So)]; dx=A[np.ix_(So,cand)].sum(0)
                allv=np.concatenate([do,dx[:,None]],1); v=allv.min(1)+0.01*allv.mean(1)
                j=int(np.argmax(v))
                if v[j]>cur+1e-9: S[w]=int(cand[j]); cur=v[j]; imp=True
            if not imp: break
        if best is None or cur>best[0]: best=(cur,sorted(S))
    S=best[1]; return S,int(A[np.ix_(S,S)].sum(0).min())
