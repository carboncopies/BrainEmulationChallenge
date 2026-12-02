import sys,json,numpy as np
sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a')
from large import *
def cap_trial(A,K,M,rs,bgscale=0.2,trials=10):
    N=len(A); sets=[sorted(rs.choice(N,K,replace=False)) for _ in range(M)]
    W=weights(A,sets); bg=0.2*1.06*(A&(W==0))        # background: 0.2 x ~1.06 nS on pairs not programmed
    res=[]
    for t in range(trials):
        mem=sets[0]; cue=rs.choice(mem,int(round(.75*K)),replace=False)
        f=cascade(W,cue,bg); nm=np.ones(N,bool); nm[mem]=False; res.append((f[mem].mean(),int((f&nm).sum())))
    return res
def cap_sel_trial(A,K,M,rs,trials=10):
    """selected memory 0 (dense), further memories random; same cascade"""
    N=len(A); S0=select(A,K,rs); sets=[S0]+[sorted(rs.choice(N,K,replace=False)) for _ in range(M-1)]
    W=weights(A,sets); bg=0.2*1.06*(A&(W==0)); res=[]
    for t in range(trials):
        cue=rs.choice(S0,int(round(.75*K)),replace=False); f=cascade(W,cue,bg); nm=np.ones(N,bool); nm[S0]=False; res.append((f[S0].mean(),int((f&nm).sum())))
    return res
if __name__=='__main__':
    out=[]
    for N,p,K,Ms in ((500,0.05,40,(1,2,4,8,16)),(1000,0.05,60,(1,2,4,8,16,32)),(1000,0.05,100,(1,2,4,8,16)),(2000,0.05,100,(1,4,8,16,32,64)),(2000,0.05,60,(1,8,16,32,64)),(2000,0.10,40,(1,8,16,32,64)),(1000,0.10,40,(1,4,8,16,32))):
        for M in Ms:
            fr=[];fm=[]
            for rep in range(3):
                rs=np.random.RandomState(hash((N,K,M,rep))%2**31); G=gen(N,rs,F5 if p<.1 else F10,p=p,R=185*np.sqrt(N/96),T=36.); A=G>0
                r=cap_sel_trial(A,K,M,rs,6); fr+= [x[0] for x in r]; fm+=[x[1] for x in r]
            print('N%d p%.2f K%d M%2d | member completion mean %.2f P(all) %.2f | false recruits mean %.1f max %d (%.1f%% of N) P(no false) %.2f'%(N,p,K,M,np.mean(fr),np.mean(np.array(fr)>=0.999),np.mean(fm),max(fm),100*np.mean(fm)/N,np.mean(np.array(fm)==0)),flush=True)
            out.append(dict(N=N,p=p,K=K,M=M,comp=fr,fals=fm)); json.dump(out,open('capacity.json','w'))
