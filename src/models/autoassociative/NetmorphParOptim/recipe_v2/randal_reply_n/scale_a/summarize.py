import json,glob,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
NS=[100,200,400,800,1600]; names=sorted(glob.glob('scale_S*.json'))
RB=json.load(open('real_best.json'))
fig,ax=plt.subplots(2,2,figsize=(11,8)); lines=[]
for f in names:
    s=f[6:-5]; d=json.load(open(f))
    for ki,K in enumerate(('8','6')):
        pr=[np.array(d[str(N)][K])[:,0] for N in NS]; mi=[np.array(d[str(N)][K])[:,1] for N in NS]
        ax[0,ki].errorbar(NS,[x.mean() for x in pr],[x.std() for x in pr],marker='o',label=s,capsize=2)
        ax[1,ki].errorbar(NS,[x.mean() for x in mi],[x.std() for x in mi],marker='o',label=s,capsize=2)
    # log-linear extrapolation of K8 pairs and min_in
    lx=np.log10(NS); m8=[np.array(d[str(N)]['8'])[:,0].mean() for N in NS]; mi8=[np.array(d[str(N)]['8'])[:,1].mean() for N in NS]
    b=np.polyfit(lx[1:],m8[1:],1); c=np.polyfit(lx[1:],mi8[1:],1)
    lines.append((s,[round(x,1) for x in m8],[round(x,2) for x in mi8],10**((52-b[1])/b[0]) if b[0]>0 else np.inf,10**((13.7-c[1])/c[0]) if c[0]>0 else np.inf))
for k,K in enumerate((8,6)):
    full=K*(K-1); ax[0,k].axhline(52 if K==8 else 28,color='k',ls='--'); ax[0,k].set_title('K=%d: best-set pairs present (of %d); dashed = E4 completer level'%(K,full))
    ax[1,k].axhline(13.7,color='k',ls='--'); ax[1,k].set_title('K=%d: weakest-member in-pattern input (nS); dashed = 13.7'%K)
    for a in ax[:,k]: a.set_xscale('log'); a.set_xlabel('pyramidal cells N'); a.legend(fontsize=6)
# real nets overlay at N=96
for k,v in RB.items():
    if k.startswith(('regrow','e4ctrl')): ax[0,0].plot(96,v['b8']['pairs'],'k*'); ax[1,0].plot(96,v['b8']['min_in'],'k*')
plt.tight_layout(); plt.savefig('fig_scale.png',dpi=110)
for l in lines: print(l)
# real-net relation p -> best 8
fig,ax=plt.subplots(1,2,figsize=(10,4))
p=[v['p'] for v in RB.values()]; ax[0].scatter(p,[v['b8']['pairs'] for v in RB.values()]); ax[0].set_xlabel('Pyr->Pyr p (measured, 96 cells)'); ax[0].set_ylabel('best 8-set pairs /56'); ax[0].axhline(52,ls='--',color='k')
ax[1].scatter(p,[v['b8']['min_in'] for v in RB.values()]); ax[1].axhline(13.7,ls='--',color='k'); ax[1].set_xlabel('p'); ax[1].set_ylabel('weakest-member input nS')
plt.tight_layout(); plt.savefig('fig_real_p.png',dpi=110)
