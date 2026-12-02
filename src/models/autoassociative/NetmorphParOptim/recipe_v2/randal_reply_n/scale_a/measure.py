import json,numpy as np
D=json.load(open('pairs_all.json'))
bins=np.array([0,50,100,150,200,250,300,400,600])
for k in ['regrow_s12345','regrow_s23456','regrow_s34567','grow_010','final_s12345','e4ctrl_s45679']:
    r=D[k]; n=r['n']; pos=np.array(r['pos']); dist=np.linalg.norm(pos[:,None]-pos[None],axis=2)
    A=np.zeros((n,n)); G=np.zeros((n,n)); A[r['i'],r['j']]=1; G[r['i'],r['j']]=r['g']
    iu=~np.eye(n,dtype=bool); 
    ph=[]; 
    for a,b in zip(bins[:-1],bins[1:]):
        m=iu&(dist>=a)&(dist<b); ph.append(round(A[m].mean(),3) if m.sum()>20 else None)
    ind=A.sum(0); outd=A.sum(1); p=A[iu].mean()
    print(k,'p',round(p,3),'p(d)',ph)
    print('  indeg mean %.1f var %.1f (binom var %.1f) outdeg var %.1f'%(ind.mean(),ind.var(),(n-1)*p*(1-p),outd.var()),'extent(max dist) %.0f'%dist.max(), 'median nn dist %.0f'%np.median(np.sort(dist+1e9*np.eye(n),1)[:,0]))
    A2=np.maximum(A,A.T); tri=np.trace(np.linalg.matrix_power(A2,3))/6; deg=A2.sum(1); trip=(deg*(deg-1)/2).sum()/1; pu=A2[iu].mean()
    print('  clustering(undirected) %.3f vs p_und %.3f'%(3*tri/trip,pu))
    g=G[A>0]; print('  g values:',{round(v,2):int((np.round(g,2)==v).sum()) for v in np.unique(np.round(g,2))[:8]},'frac g>=2: %.3f'%(g>=1.95).mean(),'max %.2f'%g.max())
