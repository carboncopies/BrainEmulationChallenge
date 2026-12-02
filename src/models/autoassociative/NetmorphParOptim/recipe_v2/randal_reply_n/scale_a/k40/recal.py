import sys,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
import large as L
from large import *
L.T=31.0   # recalibrated from the NES K=30-40 tests: a member fires when ~6-7 cued inputs (~30-35 nS) arrive
for N,p,Ks in ((128,0.10,(30,40,60)),(128,0.15,(30,40)),(500,0.05,(40,60,100)),(500,0.10,(40,60,100)),(1000,0.05,(60,100)),(1000,0.10,(40,60,100)),(2000,0.05,(60,100)),(2000,0.10,(60,100))):
    for K in Ks:
        r=[];c=[]
        for rep in range(3):
            rs=np.random.RandomState(abs(hash((N,int(p*100),K,rep,'r')))%2**31); G=gen(N,rs,F5 if p<.1 else F10,p=p,R=185*np.sqrt(N/96),T=36.); A=G>0
            S=select(A,K,rs,restarts=4,iters=200); r.append(stats(A,S)); c.append(complete(A,S,rs,10))
        print('N%4d p%.2f K%3d | selected d min %.1f p5 %.1f mean %.1f | P(all) %.2f frac %.2f'%(N,p,K,np.mean([x['min'] for x in r]),np.mean([x['p5'] for x in r]),np.mean([x['mean'] for x in r]),np.mean([x[0] for x in c]),np.mean([x[1] for x in c])),flush=True)
