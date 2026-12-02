import sys; sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/inhib_c')
import numpy as np, ic_model as IM, rnt_c as RC, json, itertools
from multiprocessing import Pool
def job(args):
    seed,a,bb,i0,k,st=args
    S,Z,Xbg=IM.design(seed); kp=S['keep']
    b0=RC.build_c('s%d'%seed,Z,stress=st); n=17
    rank=np.argsort(-b0['CA'][:n,n:].sum(0)); ints=sorted(rank[i0:i0+k])
    b=IM.build_i(seed,Z,a,bb,ints,stress=st)
    ev=IM.events_for(seed,kp); ras=IM.run(b,seed,ev); rows=IM.stats(ras,ev[1],kp)
    out=dict(seed=seed,a=a,b=bb,i0=i0,k=k,stress=st)
    for kk in ('p75','p50'):
        x=[r for r in rows if r['kind']==kk]; out[kk]=(sum(r['complete'] and r['end'] and r['last_ms']<=50 for r in x),len(x)); out[kk+'_comp']=sum(r['complete'] for r in x)
        out[kk+'_maxlast']=round(max([r['last_ms'] for r in x if r['complete']] or [0]),1)
    out['int_first']=round(float(np.median([r['int_first_ms'] or -1 for r in rows if r['kind']=='p75'])),1)
    out['rec']=sum(r['recruit'] for r in rows if r['kind'] in ('p25','p1'))
    return out
if __name__=='__main__':
    seed=int(sys.argv[1]); jobs=[(seed,a,bb,i0,k,1.15) for a in (0.2,0.3,0.4,0.5) for bb in (0.75,1.0) for i0,k in ((0,3),(0,6),(3,5),(3,8),(5,8),(8,8))]
    with Pool(8) as p: res=p.map(job,jobs,chunksize=1)
    json.dump(res,open('screen2_s%d.json'%seed,'w'),indent=1)
    res.sort(key=lambda r:-(r['p75'][0]+r['p50'][0]))
    for r in res[:14]: print(r)
