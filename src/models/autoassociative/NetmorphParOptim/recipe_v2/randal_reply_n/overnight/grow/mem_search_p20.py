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
rs=np.random.RandomState(seed); dt=10; SUF='_p20'
def one(K):
    S=list(rs.choice(n,K,replace=False)); kk=int(np.ceil(0.2*K))-1; sc0=lambda d:1e6*np.sort(d)[kk]+1e3*d.min()+d.sum()
    cur=sc0(Af[np.ix_(S,S)].sum(0))
    for it in range(400):
        Sa=np.array(S); dd=Af[np.ix_(S,S)].sum(0); order=np.argsort(dd)[:kk+6]; imp=False
        for wi in order:
            keep=np.delete(Sa,wi); dk=dd[np.arange(K)!=wi]-Af[Sa[wi],keep]
            nd=dk[None,:]+Af[:,keep]; own=Af[keep,:].sum(0)
            allv=np.concatenate([nd,own[:,None]],1); sc=1e6*np.partition(allv,kk,axis=1)[:,kk]+1e3*allv.min(1)+allv.sum(1)
            sc[keep]=-1e18; sc[Sa[wi]]=-1e18; c=int(np.argmax(sc))
            if sc[c]>cur: S[wi]=c; cur=sc[c]; imp=True; break
        if not imp: break
    return sorted(S)
res={}; os.makedirs(GR+'memories',exist_ok=True)
for K in (30,40,50,60,80,100):
    if K>=n: continue
    best=None
    for r in range(R):
        S=one(K); dd=Af[np.ix_(S,S)].sum(0); key=(float(np.sort(dd)[int(np.ceil(0.2*K))-1]),int(dd.min()),float(dd.mean()))
        if best is None or key>best[0]: best=(key,S)
    S=best[1]; dd=Af[np.ix_(S,S)].sum(0); Sm=np.zeros(n,bool); Sm[S]=True; inm=Af[S,:].sum(0)  # member inputs per cell
    gb=json.load(open(GR+'cards/%s_gaba_per_pyr.json'%name)) if os.path.exists(GR+'cards/%s_gaba_per_pyr.json'%name) else None
    gm=np.array([gb[str(PYR[i])] for i in S]) if gb else None
    haz=[PYR[j] for j in np.where((~Sm)&(inm>=0.25*K))[0]]
    out=dict(name=name,K=K,members=[PYR[i] for i in S],d={str(PYR[i]):int(x) for i,x in zip(S,dd)},d_min=int(dd.min()),d_mean=float(dd.mean()),d_p5=float(np.percentile(dd,5)),n_out_hub_members=int(hub[S].sum()),hub_hazards=haz,gaba_per_member_median=(float(np.median(gm)) if gb else None),gaba_per_member_min=(float(gm.min()) if gb else None),gaba_note='sum over interneurons of G(Int->Pyr) at weight 1 (nS); reference 50-76; below ~50 on most members expect stop failure, lower T first (Addendum 1)',search_seed=seed,restarts=R,objective='ADDENDUM 6: maximise d at rank ceil(0.2K) from the bottom (p20-d), tie-break d_min then mean d, no cap', n_weak_lt6=int((dd<6).sum()), d_p20=float(np.percentile(dd,20)),p=p,spp=spp,n_pyr=n,viz=vd)
    json.dump(out,open(GR+'memories/%s%s_K%d.json'%(name,SUF,K),'w'),indent=1); res[K]=out
    print(name,'K',K,'d_min',out['d_min'],'mean %.1f'%out['d_mean'],'hubs',out['n_out_hub_members'],'p20-d',float(np.sort(dd)[int(np.ceil(0.2*K))-1]),'n_d<6',out['n_weak_lt6'],'d_p20',round(out['d_p20'],1),'GABA med/min',out['gaba_per_member_median'],out['gaba_per_member_min'],'hazards',len(haz),flush=True)
for K,o in res.items(): o['p20d']=float(np.sort(list(o['d'].values()))[int(np.ceil(0.2*K))-1])
c8=[K for K,o in res.items() if o['p20d']>=8]
Ks=max(c8) if c8 else max(res,key=lambda K:(res[K]['p20d'],K))
json.dump(dict(name=name,p=p,spp=spp,Kstar=Ks,d_min_by_K={K:o['d_min'] for K,o in res.items()},p20d_by_K={K:o['p20d'] for K,o in res.items()},n_lt6_by_K={K:o['n_weak_lt6'] for K,o in res.items()},rule='K* = largest K with d_min>=8 else highest d_min (larger K on ties)',below6=all(o['d_min']<6 for o in res.values())),open(GR+'memories/%s%s_Kstar.json'%(name,SUF),'w'),indent=1)
print('K*',Ks)
