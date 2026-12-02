import sys,json,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/B_hybrid'); sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/realism_tester')
import common as C
from rt import io_netmorph
c=json.load(open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/grow/cards/V2.json')); m=io_netmorph.load(c['netmorph_dir']); ct=np.array(m.cell_type); P=np.where(ct=='pyramidal')[0]; idx={int(x):i for i,x in enumerate(P)}; n=len(P)
pre,post,xyz,dist=C.candidates(m.seg_cell,m.seg_kind,m.p0,m.p1,ct,Dmax=0.3); k=np.isin(pre,P)&np.isin(post,P); a=np.array([idx[int(x)] for x in pre[k]]); b=np.array([idx[int(x)] for x in post[k]]); dd=dist[k]
out=[]
for D in np.round(np.arange(0.0170,0.0500,0.0005),4):
    s=dd<=D; M=np.zeros((n,n)); np.add.at(M,(a[s],b[s]),1); out.append((float(D),float((M>0).sum()/(n*(n-1))),float(M.sum()/max(1,(M>0).sum()))))
json.dump(out,open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/grow/cards/V2_finescan2.json','w'))
for o in out: print(o)
