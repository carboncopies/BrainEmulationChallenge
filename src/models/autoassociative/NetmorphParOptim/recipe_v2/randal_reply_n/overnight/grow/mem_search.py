#!/usr/bin/env python3
"""mem_search.py NAME [--seed S] [--restarts 200]: memory search per OVERNIGHT_PLAN section 2 on the Pyr->Pyr contact graph of the grown NES model (viz dump).
Objective for the local search: sum_j min(d_j, 10) (d beyond 10 gives no gain: the bar is d_min >= 8); every restart's final set is ranked by (d_min, mean d, -members with out-degree in the top 10% of pyramids)."""
import sys,json,os,numpy as np
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; GR=RN+'overnight/grow/'
name=sys.argv[1]; seed=int(sys.argv[sys.argv.index('--seed')+1]) if '--seed' in sys.argv else 20261127; R=int(sys.argv[sys.argv.index('--restarts')+1]) if '--restarts' in sys.argv else 200
vd=GR+'farm/%s/viz/sample_0000.json'%name
for t in ('ovg0','ovg1','ovg2','ovg3'):
    p=GR+'farm/%s/jobs/%s/viz/sample_0000.json'%(t,name)
    if os.path.exists(p): vd=p
d=json.load(open(vd)); ty=np.array([n['soma_type'] for n in d['neurons']]); PYR=[int(i) for i in np.where(ty==1)[0]]; ix={c:i for i,c in enumerate(PYR)}; n=len(PYR)
G=np.zeros((n,n))
for c in d['connections']:
    if c['type']==1 and c['pre'] in ix and c['post'] in ix: G[ix[c['pre']],ix[c['post']]]+=c['g_peak_sum']
A=(G>0); Af=A.astype(np.int16); outd=A.sum(1); hub=outd>=np.percentile(outd,90)
p=float(A.sum()/(n*(n-1))); spp=float(G.sum()/0.98/max(1,A.sum()))
rs=np.random.RandomState(seed); dt=10; SUF=sys.argv[sys.argv.index('--suffix')+1] if '--suffix' in sys.argv else ''
def one(K):
    S=list(rs.choice(n,K,replace=False)); f=lambda x: np.log1p(np.minimum(x,dt)); obj=lambda S: f(Af[np.ix_(S,S)].sum(0)).sum(); cur=obj(S)
    for it in range(300):
        Sa=np.array(S); dd=Af[np.ix_(S,S)].sum(0); order=np.argsort(dd)[:8]; imp=False
        for wi in order:
            keep=np.delete(Sa,wi); dk=dd[np.arange(K)!=wi]-Af[Sa[wi],keep]
            sc=f(dk[None,:]+Af[:,keep]).sum(1)+f(Af[keep,:].sum(0)); sc[keep]=-1; sc[Sa[wi]]=-1; c=int(np.argmax(sc))
            if sc[c]>cur: S[wi]=c; cur=sc[c]; imp=True; break
        if not imp: break
    return sorted(S)
res={}; os.makedirs(GR+'memories',exist_ok=True)
for K in (30,40,50,60,80,100):
    if K>=n: continue
    best=None
    for r in range(R):
        S=one(K); dd=Af[np.ix_(S,S)].sum(0); key=(int(dd.min()),float(dd.mean()),-int(hub[S].sum()))
        if best is None or key>best[0]: best=(key,S)
    S=best[1]; dd=Af[np.ix_(S,S)].sum(0); Sm=np.zeros(n,bool); Sm[S]=True; inm=Af[S,:].sum(0)  # member inputs per cell
    gb=json.load(open(GR+'cards/%s_gaba_per_pyr.json'%name)) if os.path.exists(GR+'cards/%s_gaba_per_pyr.json'%name) else None
    gm=np.array([gb[str(PYR[i])] for i in S]) if gb else None
    haz=[PYR[j] for j in np.where((~Sm)&(inm>=0.25*K))[0]]
    out=dict(name=name,K=K,members=[PYR[i] for i in S],d={str(PYR[i]):int(x) for i,x in zip(S,dd)},d_min=int(dd.min()),d_mean=float(dd.mean()),d_p5=float(np.percentile(dd,5)),n_out_hub_members=int(hub[S].sum()),hub_hazards=haz,gaba_per_member_median=(float(np.median(gm)) if gb else None),gaba_per_member_min=(float(gm.min()) if gb else None),gaba_note='sum over interneurons of G(Int->Pyr) at weight 1 (nS); reference 50-76; below ~50 on most members expect stop failure, lower T first (Addendum 1)',search_seed=seed,restarts=R,objective='sum log(1+min(d,10)) (concave; v2, protects the weakest member)',p=p,spp=spp,n_pyr=n,viz=vd)
    json.dump(out,open(GR+'memories/%s%s_K%d.json'%(name,SUF,K),'w'),indent=1); res[K]=out
    print(name,'K',K,'d_min',out['d_min'],'mean %.1f'%out['d_mean'],'hubs',out['n_out_hub_members'],'GABA med/min',out['gaba_per_member_median'],out['gaba_per_member_min'],'hazards',len(haz),flush=True)
c8=[K for K,o in res.items() if o['d_min']>=8]
Ks=max(c8) if c8 else max(res,key=lambda K:(res[K]['d_min'],K))
json.dump(dict(name=name,p=p,spp=spp,Kstar=Ks,d_min_by_K={K:o['d_min'] for K,o in res.items()},rule='K* = largest K with d_min>=8 else highest d_min (larger K on ties)',below6=all(o['d_min']<6 for o in res.values())),open(GR+'memories/%s%s_Kstar.json'%(name,SUF),'w'),indent=1)
print('K*',Ks)
