"""pick K=40 and K=30 disjoint memories per grown network. usage: k40_pick.py NAME [NAME...] -> sets_k40.json"""
import sys,json,os,numpy as np
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0,RN+'scale_a'); from large import select,stats,complete
out=json.load(open(RN+'scale_a/k40/sets_k40.json')) if os.path.exists(RN+'scale_a/k40/sets_k40.json') else {}
for name in sys.argv[1:]:
    d=json.load(open(RN+'scale_a/farm/k40/jobs/%s/viz/sample_0000.json'%name)); ty=np.array([n['soma_type'] for n in d['neurons']]); PYR=[int(i) for i in np.where(ty==1)[0]]; ix={c:i for i,c in enumerate(PYR)}; n=len(PYR)
    G=np.zeros((n,n))
    for c in d['connections']:
        if c['type']==1 and c['pre'] in ix and c['post'] in ix: G[ix[c['pre']],ix[c['post']]]+=c['g_peak_sum']
    A=G>0; rs=np.random.RandomState(abs(hash(name))%2**31); res=dict(pyr=PYR,N=len(ty),npyr=n,p=float(A.sum()/(n*(n-1))),spp=float(G.sum()/0.98/max(1,A.sum())),sets={},stats={},cascade={})
    used=[]
    for K in (40,30):
        Am=A.copy(); Am[used,:]=False; Am[:,used]=False
        S=select(A,K,rs,restarts=12,iters=300); st=stats(A,S); cp=complete(A,S,rs,20)
        res['sets'][str(K)]=[PYR[i] for i in S]; res['stats'][str(K)]=st; res['cascade'][str(K)]=cp; pass
        print(name,'K',K,'p %.3f spp %.2f'%(res['p'],res['spp']),'d min %d p5 %.1f mean %.1f'%(st['min'],st['p5'],st['mean']),'cascade P(all) %.2f frac %.2f'%cp,flush=True)
    out[name]=res; json.dump(out,open(RN+'scale_a/k40/sets_k40.json','w'),indent=1)
