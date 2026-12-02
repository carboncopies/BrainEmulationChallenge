from gen import *
import sys,time
F5=pooled(['regrow_s12345','regrow_s23456','regrow_s34567'])
F10=pooled(['final_s12345','final_s23456','final_s34567','c1f_r1','c1f_r2','c1f_r3'])
Fer=dict(F5); Fer['kin']=1e6; Fer['kout']=1e6
NS=[100,200,400,800,1600]; REP={100:20,200:16,400:12,800:10,1600:8}
SC={'S1_expanded_p5_g1':dict(F=F5,p=.05,mode='P',gm=1),'S2_compact_p5_g1':dict(F=F5,p=.05,mode='C',gm=1),
    'S3_expanded_p5_g2x':dict(F=F5,p=.05,mode='P',gm=2),'S4_expanded_p10':dict(F=F10,p=.10,mode='P',gm=1),'S5_ER_p5_g1':dict(F=Fer,p=.05,mode='ER',gm=1)}
which=sys.argv[1:] or list(SC)
out={}
for s in which:
    c=SC[s]; out[s]={}
    for N in NS:
        res={8:[],6:[]}; t=time.time()
        for rep in range(REP[N]):
            rs=np.random.RandomState(1000*N+rep+hash(s)%97)
            if c['mode']=='C': R,T=200.,50.
            else: R,T=185.*np.sqrt(N/96.),36.
            G=gen(N,rs,c['F'],p=c['p'],R=R,T=T,gmult=c['gm'],kern=(c['mode']!='ER'))
            for K in (8,6):
                a=best_set(G,K,rs,{100:30,200:40,400:60,800:100,1600:150}[N]); res[K].append((a['pairs'],a['min_in'],a['mean_in']))
        out[s][N]={K:np.array(v).tolist() for K,v in res.items()}
        r8=np.array(res[8]); r6=np.array(res[6])
        print(s,N,'K8 pairs %.1f/56 min_in %.2f (max %.2f) | K6 pairs %.1f/30 min_in %.2f | %.0fs'%(r8[:,0].mean(),r8[:,1].mean(),r8[:,1].max(),r6[:,0].mean(),r6[:,1].mean(),time.time()-t),flush=True)
    json.dump(out[s],open('scale_%s.json'%s,'w'))
