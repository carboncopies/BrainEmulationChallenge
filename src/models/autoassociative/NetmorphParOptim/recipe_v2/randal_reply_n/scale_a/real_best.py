from lib import *
import sys
out={}
for k in D:
    G,_=real(k); rs=np.random.RandomState(1)
    a=best_set(G,8,rs); b=best_set(G,6,rs)
    out[k]=dict(n=len(G),p=D[k]['p'],b8=a,b6=b)
    print(k,round(D[k]['p'],3),'K8 pairs',a['pairs'],'/56 min_in %.2f'%a['min_in'],'| K6 pairs',b['pairs'],'/30 min_in %.2f'%b['min_in'],flush=True)
json.dump(out,open('real_best.json','w'))
