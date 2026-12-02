from gen import *
import sys
RB=json.load(open('real_best.json'))
rs=np.random.RandomState(7)
for k in ['regrow_s12345','regrow_s23456','regrow_s34567','grow_010','final_s12345','final_s23456','grow_012','e4ctrl_s45679']:
    F=fit(k); r=[]; vi=[]
    for rep in range(12):
        G=gen(96,rs,F); a=best_set(G,8,rs,20); r.append((a['pairs'],a['min_in'])); A=G>0; vi.append(A.sum(0).var())
    r=np.array(r); real=RB[k]['b8']
    print('%-14s p%.3f kin%.1f kout%.1f | real K8 pairs %d min_in %.2f | sim pairs %.1f±%.1f [%d-%d] min_in %.2f±%.2f | indegvar sim %.1f real %.1f'%(k,F['p'],F['kin'],F['kout'],real['pairs'],real['min_in'],r[:,0].mean(),r[:,0].std(),r[:,0].min(),r[:,0].max(),r[:,1].mean(),r[:,1].std(),np.mean(vi),(lambda A:A.sum(0).var())(np.array([[1 if (a,b) in set() else 0]]))) if False else
          '%-14s p%.3f kin%.1f kout%.1f | real K8 pairs %d min_in %.2f | sim pairs %.1f±%.1f [%d-%d] min_in %.2f±%.2f | indegvar sim %.1f'%(k,F['p'],F['kin'],F['kout'],real['pairs'],real['min_in'],r[:,0].mean(),r[:,0].std(),r[:,0].min(),r[:,0].max(),r[:,1].mean(),r[:,1].std(),np.mean(vi)),flush=True)
