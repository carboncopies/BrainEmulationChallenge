#!/usr/bin/env python3
"""dscan_ip_h.py OUT.json KEY=DIR ...: read-only, offline. Int->Pyr contacts vs D_IP on the H growths (candidate pass, Dmax 0.6).
Per D: contacts per pyramid (mean, p10), Int->Pyr p, spp (mean, p90, max, share of pairs >12 = above A-09),
and B-05 total GABA per pyramid at weight 1 (10 receptors x 80 pS = 0.8 nS per contact): mean, p10.
Adapted from inhib_count/dscan_ip.py (Dmax 0.3 -> 0.6, finer grid, nS columns). Assumes added candidates behave as grown synapses (E)."""
import sys,json,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/B_hybrid'); sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/realism_tester')
import common as C
from rt import io_netmorph
GR=[0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.6]; GC=0.8
out={}
for kv in sys.argv[2:]:
    key,d=kv.split('=',1); m=io_netmorph.load(d); ct=np.array(m.cell_type); P=np.where(ct=='pyramidal')[0]; I=np.where(ct=='interneuron')[0]
    pi={int(c):i for i,c in enumerate(P)}; ii={int(c):i for i,c in enumerate(I)}
    pre,post,xyz,dist=C.candidates(m.seg_cell,m.seg_kind,m.p0,m.p1,ct,Dmax=0.6)
    k=np.isin(pre,I)&np.isin(post,P); a=np.array([ii[int(x)] for x in pre[k]],int); b=np.array([pi[int(x)] for x in post[k]],int); dd=dist[k]
    rows=[]
    for D in GR:
        s=dd<=D; M=np.zeros((len(P),len(I))); np.add.at(M,(b[s],a[s]),1)
        per=M.sum(1); pr=M[M>0]
        r=dict(D=D,n_int=len(I),mean=float(per.mean()),p10=float(np.percentile(per,10)),p=float((M>0).mean()),spp=float(pr.mean()),spp_p90=float(np.percentile(pr,90)),spp_max=float(pr.max()),frac_pairs_gt12=float((pr>12).mean()),
               b05_mean_nS=float(per.mean()*GC),b05_p10_nS=float(np.percentile(per,10)*GC),frac_pyr_ge84nS=float((per*GC>=84).mean()))
        rows.append(r); print(key,json.dumps(r),flush=True)
    out[key]=dict(dir=d,rows=rows); json.dump(out,open(sys.argv[1],'w'),indent=1)
