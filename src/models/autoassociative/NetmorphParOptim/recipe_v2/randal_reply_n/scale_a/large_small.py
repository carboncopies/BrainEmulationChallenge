import sys,json,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
from large import *
for N in (96,128):
    for p,F in ((0.03,F5),(0.05,F5),(0.10,F10)):
        for K in (12,20,30,40):
            r=[];c=[]
            for rep in range(8):
                rs=np.random.RandomState(hash((N,int(p*100),K,rep,'s'))%2**31); G=gen(N,rs,F,p=p,R=185*np.sqrt(N/96),T=36.); A=G>0; S=select(A,K,rs); r.append(stats(A,S)); c.append(complete(A,S,rs,10))
            print('N%3d p%.2f K%2d | selected d min %.1f p5 %.1f mean %.1f | P(complete) %.2f frac %.2f | K/N %.2f'%(N,p,K,np.mean([x['min'] for x in r]),np.mean([x['p5'] for x in r]),np.mean([x['mean'] for x in r]),np.mean([x[0] for x in c]),np.mean([x[1] for x in c]),K/N),flush=True)
