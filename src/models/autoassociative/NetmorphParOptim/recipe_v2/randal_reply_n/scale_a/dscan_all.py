"""read-only: for each saved growth, candidates pass once, then Pyr->Pyr (p, spp, in-degree, best-8) vs D_PP.  usage: dscan_all.py OUT.json KEY=DIR ..."""
import sys,json,time,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/B_hybrid'); sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/realism_tester')
import common as C
from rt import io_netmorph
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
from lib import best_set
GR=[0.001,0.002,0.003,0.005,0.0075,0.01,0.015,0.02,0.03,0.05,0.075,0.1,0.15,0.2,0.3]
out={}
for kv in sys.argv[2:]:
    key,d=kv.split('=',1); t=time.time()
    m=io_netmorph.load(d); ct=np.array(m.cell_type); P=np.where(ct=='pyramidal')[0]; idx={int(c):i for i,c in enumerate(P)}; n=len(P)
    pre,post,xyz,dist=C.candidates(m.seg_cell,m.seg_kind,m.p0,m.p1,ct,Dmax=0.3)
    k=np.isin(pre,P)&np.isin(post,P); a=np.array([idx[int(x)] for x in pre[k]],int); b=np.array([idx[int(x)] for x in post[k]],int); dd=dist[k]
    rows=[]
    for D in GR:
        s=dd<=D; M=np.zeros((n,n)); np.add.at(M,(a[s],b[s]),1)
        pairs=int((M>0).sum()); p=pairs/(n*(n-1)); 
        if pairs==0: rows.append(dict(D=D,p=0,spp=0)); continue
        ind=(M>0).sum(0); outd=(M>0).sum(1)
        rows.append(dict(D=D,p=p,spp=float(M.sum()/pairs),indeg_max=int(ind.max()),indeg_var_over_mean=float(ind.var()/ind.mean()),outdeg_max=int(outd.max()),frac_multi=float((M[M>0]>1).mean()),M=None))
    out[key]=dict(dir=d,n=n,rows=[{k:v for k,v in r.items() if k!='M'} for r in rows])
    # best sets at the D whose p is nearest 0.05 and 0.10
    for tag,tp in (('p05',0.05),('p10',0.10)):
        j=int(np.argmin([abs(r['p']-tp) for r in rows])); D=rows[j]['D']; s=dd<=D; M=np.zeros((n,n)); np.add.at(M,(a[s],b[s]),1); G=0.98*M
        rs=np.random.RandomState(3); b8=best_set(G,8,rs,40); b6=best_set(G,6,rs,40)
        out[key][tag]=dict(D=D,p=rows[j]['p'],spp=rows[j]['spp'],b8=b8,b6=b6)
    r=out[key]['p05']; print(key,'D',r['D'],'p %.3f spp %.2f'%(r['p'],r['spp']),'b8 %d/%.2f'%(r['b8']['pairs'],r['b8']['min_in']),'|p10 spp %.2f b8 %d/%.2f'%(out[key]['p10']['spp'],out[key]['p10']['b8']['pairs'],out[key]['p10']['b8']['min_in']),'%.0fs'%(time.time()-t),flush=True)
    json.dump(out,open(sys.argv[1],'w'))
