from gen import *
F5=pooled(['regrow_s12345','regrow_s23456','regrow_s34567'])
F10=pooled(['final_s12345','final_s23456','final_s34567','c1f_r1','c1f_r2','c1f_r3'])
rs=np.random.RandomState(5)
for k in ['regrow_s12345','regrow_s23456','regrow_s34567','final_s12345','grow_009','e4ctrl_s45679']:
    G,_=real(k); A=(G>0)*1.0
    for K in (8,6): a=best_set(A,K,rs,60); print('real',k,'K',K,'min in-degree in best set',a['min_in'],'pairs',a['pairs'])
for name,F,p in (('p5',F5,0.05),('p10',F10,0.10)):
    for N in (96,128):
        r={8:[],6:[]}
        for rep in range(12):
            G=gen(N,rs,F,p=p,R=185*np.sqrt(N/96),T=36); A=(G>0)*1.0
            for K in (8,6): r[K].append(best_set(A,K,rs,60)['min_in'])
        print('sim',name,'N',N,{K:(float(np.mean(v)),int(np.min(v)),int(np.max(v))) for K,v in r.items()})
