import json,glob,csv,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R={}
for f in glob.glob('dscan_all_*.json'): R.update(json.load(open(f)))
E='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
S={r['id']:r for r in csv.DictReader(open(E+'e2e/stage1/design/samples.csv'))}
fig,ax=plt.subplots(1,3,figsize=(15,4.3))
dm={}
for k,v in R.items():
    kk=k[3:] if k.startswith('db_') else k
    x=float(S[kk]['dm.weight']) if (kk in S and not k.startswith('db_')) else (0.1303 if k.startswith('db_') else np.nan)
    dm[k]=x
    rows=[r for r in v['rows'] if r['p']>0]
    c=plt.cm.viridis((np.log10(x)+1)/1) if x==x else 'r'
    ax[0].plot([r['p'] for r in rows],[r['spp'] for r in rows],color=c,alpha=.6,lw=1)
ax[0].set_xscale('log'); ax[0].set_xlabel('Pyr->Pyr p (D_PP scan 0.001-0.3 um)'); ax[0].set_ylabel('synapses per connected pair'); ax[0].axvspan(.02,.10,color='y',alpha=.2); ax[0].axhline(2,ls='--',color='k'); ax[0].set_ylim(1,8); ax[0].set_title('76 growths, colour = pyramidal dm (dark 0.1 -> yellow 1.0)')
rows=json.load(open('lever_rows.json')); x=[];y=[];z=[]
for k,r in rows:
    if dm.get(k)==dm.get(k) and not k.startswith('db_') and k in dm: x.append(dm[k]); y.append(r['spp05']); z.append(r['ivm05'])
ax[1].scatter(x,y); ax[1].set_xscale('log'); ax[1].set_xlabel('pyramidal dm.weight'); ax[1].set_ylabel('spp at p=0.05'); ax[1].axhline(2,ls='--',color='k'); ax[1].set_ylim(1,2.1); ax[1].set_title('spp at fixed p = 5% (e2e 50 growths)')
ax[2].scatter(x,z); ax[2].set_xscale('log'); ax[2].set_xlabel('pyramidal dm.weight'); ax[2].set_ylabel('in-degree var/mean at p=0.05 (hubs)'); ax[2].set_title('hub structure')
plt.tight_layout(); plt.savefig('fig_lever.png',dpi=110)
# prediction at corner
X=[];Y=[]
for k,r in rows:
    if k.startswith('db_') or k not in S: continue
    p=S[k]; X.append([np.log(float(p['dm.weight'])),float(p['shape.radius'])]); Y.append((r['spp05'],r['ivm05'],r['b8p']))
X=np.array(X);Y=np.array(Y); A=np.c_[np.ones(len(X)),X]
for j,n in enumerate(('spp05','ivm05','b8p')):
    b=np.linalg.lstsq(A,Y[:,j],rcond=None)[0]; res=Y[:,j]-A@b
    print(n,'dm=1.0 r=200:',round(float(b@[1,0,200]),3),'dm=0.1 r=200',round(float(b@[1,np.log(.1),200]),3),'resid sd',round(res.std(),3))
print('max spp05 observed',Y[:,0].max(),'max b8p',Y[:,2].max())
# coupling: spp-1 vs p across all rows pooled
P=[];SP=[]
for k,v in R.items():
    for r in v['rows']:
        if 0.02<r['p']<0.6: P.append(r['p']); SP.append(r['spp'])
P=np.array(P);SP=np.array(SP); b=np.polyfit(np.log(P),np.log(SP-1+1e-3),1); print('log(spp-1)=%.2f log p + %.2f'%tuple(b), 'spp(p=.05)=',1+np.exp(b[1])*0.05**b[0],'spp(.25)=',1+np.exp(b[1])*0.25**b[0])
# does any growth reach spp>=1.5 at p<=0.10?  any row p<0.1 with spp>1.3?
cnt=[(k,r['p'],r['spp']) for k,v in R.items() for r in v['rows'] if r['p']<0.12 and r['spp']>1.3]
print('rows p<0.12 with spp>1.3:',cnt[:5],len(cnt))
mx=max(((r['spp'],k,r['p']) for k,v in R.items() for r in v['rows'] if r['p']<=0.10)); print('max spp at p<=0.10:',mx)
mx=max(((r['spp'],k,r['p']) for k,v in R.items() for r in v['rows'] if r['p']<=0.20)); print('max spp at p<=0.20:',mx)
