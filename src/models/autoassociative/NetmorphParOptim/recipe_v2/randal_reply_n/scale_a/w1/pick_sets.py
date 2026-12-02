"""offline: pick best 8- and 6-sets per NES model (min in-degree first, then pairs), two disjoint sets per K. dump gives pyramidal NES ids."""
import sys,json,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
from lib import best_set
J='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/e2e/farm/e2e/jobs/'
MODELS=['regrow_s12345','regrow_s23456','regrow_s34567','c1f_r1','c1f_r2','c1f_r3','final_s12345','final_s23456','final_s34567','e4ctrl_s45679']
out={}
for k in MODELS:
    d=json.load(open(J+k+'/viz/sample_0000.json')); ty=np.array([n['soma_type'] for n in d['neurons']]); PYR=[int(i) for i in np.where(ty==1)[0]]; ix={c:i for i,c in enumerate(PYR)}
    n=len(PYR); G=np.zeros((n,n))
    for c in d['connections']:
        if c['type']==1 and c['pre'] in ix and c['post'] in ix: G[ix[c['pre']],ix[c['post']]]+=c['g_peak_sum']
    A=(G>0)*1.0; rs=np.random.RandomState(11); out[k]=dict(pyr=PYR,p=float(A.sum()/(n*(n-1))),sets={})
    for K in (8,6):
        used=[]; 
        for r in range(2):
            Gm=A.copy(); Gm[used,:]=0; Gm[:,used]=0     # disjoint from earlier sets
            a=best_set(Gm,K,rs,80); P=a['P']; S=A[np.ix_(P,P)]
            out[k]['sets'].setdefault(str(K),[]).append(dict(members=[PYR[i] for i in P],idx=[int(i) for i in P],pairs=int(S.sum()),min_indeg=int(S.sum(0).min()),indeg=[int(x) for x in S.sum(0)],G_ceiling_min=float(G[np.ix_(P,P)].sum(0).min())))
            used+=P
    print(k,'p %.3f'%out[k]['p'],{K:[(s['pairs'],s['min_indeg']) for s in v] for K,v in out[k]['sets'].items()},flush=True)
json.dump(out,open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1/sets.json','w'),indent=1)
