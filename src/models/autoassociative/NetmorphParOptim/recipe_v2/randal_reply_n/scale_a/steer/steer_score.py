"""score finished steering growths: D scan to global p 0.05 / 0.10, per-group in-group pair rate and min in-degree, free best sets. usage: steer_score.py [NAME ...]"""
import sys,os,re,json,glob,itertools,time,numpy as np
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0,RN+'faster_path/B_hybrid'); sys.path.insert(0,RN+'realism_tester')
import common as C
from rt import io_netmorph
sys.path.insert(0,RN+'scale_a')
from lib import best_set
OUT=RN+'scale_a/steer/scores/'; os.makedirs(OUT,exist_ok=True)
GR=sorted(set([0.0005,0.001,0.0015,0.002,0.003,0.004,0.005,0.0075,0.01,0.015,0.0175,0.02,0.03,0.05,0.1,0.2,0.3]))
def find(name):
    lg=RN+'scale_a/farm/steer/jobs/%s/job.log'%name
    for line in open(lg,errors='replace'):
        m=re.search(r'NETMORPH_OUT runID=(\d+) arm=(\S+) seed=(\d+) dir=(\S+)',line)
        if m: return m.group(4).rstrip('/')
def done(d): 
    return d and os.path.isdir(d) and any('synapses' in f for f in os.listdir(d)) and any(f.endswith('.neurons') for f in os.listdir(d))
def group_stats(M,groups):
    res=[]
    n=len(M); A=(M>0)
    for gi,g in enumerate(groups):
        S=A[np.ix_(g,g)]; K=len(g); q=S.sum()/(K*(K-1)); indeg=S.sum(0)
        best6=max(min(A[np.ix_(c,c)].sum(0)) for c in itertools.combinations(range(K),6)) if K>=6 else None
        cnt=M[np.ix_(g,g)]; spp=float(cnt[cnt>0].mean()) if (cnt>0).any() else 0.
        res.append(dict(group=gi,q=float(q),pairs=int(S.sum()),min_indeg=int(indeg.min()),indeg=[int(x) for x in indeg],best6_min_indeg=int(best6) if best6 is not None else None,spp=spp,
                        meets_K8=bool(indeg.min()>=4),meets_K6=bool(best6 is not None and best6>=5)))
    return res
def score(name):
    d=find(name)
    if not done(d): return None
    st=json.load(open(RN+'scale_a/steer/main/%s/steer.json'%name)) if os.path.exists(RN+'scale_a/steer/main/%s/steer.json'%name) else None
    cf=OUT+name+'.json'
    if os.path.exists(cf): return json.load(open(cf))
    m=io_netmorph.load(d); ct=np.array(m.cell_type); P=np.where(ct=='pyramidal')[0]; idx={int(c):i for i,c in enumerate(P)}; n=len(P)
    pre,post,xyz,dist=C.candidates(m.seg_cell,m.seg_kind,m.p0,m.p1,ct,Dmax=0.3)
    k=np.isin(pre,P)&np.isin(post,P); a=np.array([idx[int(x)] for x in pre[k]],int); b=np.array([idx[int(x)] for x in post[k]],int); dd=dist[k]
    blocks=[list(range(8*g,8*g+8)) for g in range(n//8)]; groups=st['groups'] if st else blocks[:2]   # controls: null blocks
    rows=[]
    for D in GR:
        s=dd<=D; M=np.zeros((n,n)); np.add.at(M,(a[s],b[s]),1); pr=(M>0).sum()/(n*(n-1)); rows.append((D,pr,M))
    out=dict(name=name,dir=d,n=n,steered=bool(st),n_groups=len(groups),curve=[dict(D=D,p=p,spp=float(M.sum()/max(1,(M>0).sum()))) for D,p,M in rows])
    for tag,tp in (('p05',0.05),('p10',0.10)):
        j=int(np.argmin([abs(r[1]-tp) for r in rows])); D,p,M=rows[j]; A=(M>0)
        steered_cells=set(c for g in groups for c in g); other=[c for c in range(n) if c not in steered_cells]
        inmask=np.zeros((n,n),bool)
        for g in groups: inmask[np.ix_(g,g)]=True
        np.fill_diagonal(inmask,False); off=~inmask&~np.eye(n,dtype=bool)
        gs=group_stats(M,groups); rs=np.random.RandomState(4)
        b8=best_set(0.98*M,8,rs,40); b6=best_set(0.98*M,6,rs,40); f8=best_set(A*1.0,8,rs,60); f6=best_set(A*1.0,6,rs,60)
        out[tag]=dict(D=D,p=float(p),spp=float(M.sum()/max(1,A.sum())),indeg_var_over_mean=float(A.sum(0).var()/max(1e-9,A.sum(0).mean())),in_group_rate_mean=float(np.mean([g['q'] for g in gs])),
                      in_group_rate_best=float(max(g['q'] for g in gs)),out_group_rate=float(A[off].mean()),enrichment=float(np.mean([g['q'] for g in gs])/max(1e-9,A[off].mean())),
                      groups=gs,n_meet_K8=sum(g['meets_K8'] for g in gs),n_meet_K6=sum(g['meets_K6'] for g in gs),best_free8=b8,best_free6=b6,free8_min_indeg=int(f8['min_in']),free6_min_indeg=int(f6['min_in']))
        print(name,tag,'D',D,'p %.3f spp %.2f | in-group q mean %.2f best %.2f (out %.3f, x%.1f) | groups meeting K8 %d K6 %d | free8 d=%d pairs %d'%(p,out[tag]['spp'],out[tag]['in_group_rate_mean'],out[tag]['in_group_rate_best'],out[tag]['out_group_rate'],out[tag]['enrichment'],out[tag]['n_meet_K8'],out[tag]['n_meet_K6'],out[tag]['free8_min_indeg'],f8['pairs']),flush=True)
    json.dump(out,open(cf,'w'))
    return out
if __name__=='__main__':
    names=sys.argv[1:] or [os.path.basename(p) for p in sorted(glob.glob(RN+'scale_a/farm/steer/jobs/*'))]
    for nm in names:
        if nm.startswith('dry') : continue
        try: score(nm)
        except Exception as e: print(nm,'ERR',e)
