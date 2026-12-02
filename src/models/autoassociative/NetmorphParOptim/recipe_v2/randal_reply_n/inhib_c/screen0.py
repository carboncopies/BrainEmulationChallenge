import sys; sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/inhib_c')
import numpy as np, ic_model as IM, rnt_c as RC, json
from multiprocessing import Pool
def job(args):
    seed,a,bb,nint,abl=args
    S,Z,Xbg=IM.design(seed); kp=S['keep']
    b0=RC.build_c('s%d'%seed,Z,stress=1.15); n=17
    # interneurons ranked by member drive (sum G_pi)
    rank=np.argsort(-b0['CA'][:n,n:].sum(0)); ints=sorted(rank[:nint]) if nint else range(20)
    b=IM.build_i(seed,Z,a,bb,ints,ablate=abl)
    ev=IM.events_for(seed,kp); ras=IM.run(b,seed,*[ev] if False else [ev])
    rows=IM.stats(ras,ev[1],kp)
    def sm(kind):
        x=[r for r in rows if r['kind']==kind]; return x
    out=dict(seed=seed,a=a,b=bb,nint=nint,abl=abl)
    for k in ('p75','p50'):
        x=sm(k); out[k+'_comp']=sum(r['complete'] for r in x); out[k+'_n']=len(x); out[k+'_end']=sum(r['complete'] and r['last_ms']<=50 and r['end'] for r in x)
        out[k+'_med_last']=float(np.median([r['last_ms'] for r in x if r['complete']] or [0])); out[k+'_int']=float(np.median([r['int_first_ms'] or -1 for r in x if r['complete']] or [-1]))
    out['p25_rec']=sum(r['recruit'] for r in sm('p25')); out['p1_rec']=sum(r['recruit'] for r in sm('p1'))
    out['max_last']=max([r['last_ms'] for r in rows if r['complete']] or [0])
    return out
if __name__=='__main__':
    jobs=[]
    for seed in (77777,66666):
        jobs.append((seed,0.2,0.2,0,True))   # ablation = GABA off
        for a in (0.2,0.5,1.0):
            for bb in (0.2,0.5,1.0):
                for nint in (0,8):
                    jobs.append((seed,a,bb,nint,False))
    with Pool(8) as p: res=p.map(job,jobs,chunksize=1)
    json.dump(res,open('screen0.json','w'),indent=1)
    for r in res: print({k:(round(v,1) if isinstance(v,float) else v) for k,v in r.items()})
