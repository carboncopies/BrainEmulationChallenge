import json,glob,csv,numpy as np
R={}
for f in glob.glob('dscan_all_*.json'): R.update(json.load(open(f)))
E='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
S={r['id']:r for r in csv.DictReader(open(E+'e2e/stage1/design/samples.csv'))}
SB={r['id']:r for r in csv.DictReader(open(E+'days_b/design/samples.csv'))}
def row(k):
    v=R[k]; a=v['p05']; b=v['p10']
    # spp at fixed p by interpolation over D rows (log p)
    rows=[r for r in v['rows'] if r['p']>0]; lp=np.log([r['p'] for r in rows]); out={}
    for tp in (0.03,0.05,0.08,0.10,0.15):
        out['spp%02d'%round(tp*100)]=float(np.interp(np.log(tp),lp,[r['spp'] for r in rows])) if lp.min()<=np.log(tp)<=lp.max() else np.nan
        out['ivm%02d'%round(tp*100)]=float(np.interp(np.log(tp),lp,[r['indeg_var_over_mean'] for r in rows])) if lp.min()<=np.log(tp)<=lp.max() else np.nan
    out.update(p05=a['p'],b8p=a['b8']['pairs'],b8m=a['b8']['min_in'],b6p=a['b6']['pairs'],b6m=a['b6']['min_in'],pmax=rows[-1]['p'],sppmax=rows[-1]['spp'])
    return out
rows=[]
for k in R:
    base=k[3:] if k.startswith('db_') else k
    par=(SB if k.startswith('db_') else S).get(base)
    rows.append((k,par,row(k)))
json.dump([(k,r) for k,p,r in rows],open('lever_rows.json','w'))
print('N',len(rows)); 
import statistics
for key in ('spp03','spp05','spp10','ivm05','b8p','b8m','b6p','pmax','sppmax'):
    v=np.array([r[key] for k,p,r in rows]); v=v[~np.isnan(v)]; print(key,'min %.2f med %.2f max %.2f'%(v.min(),np.median(v),v.max()))
# top by spp05
print('top spp@p5:'); 
for k,p,r in sorted(rows,key=lambda x:-(x[2]['spp05'] if x[2]['spp05']==x[2]['spp05'] else 0))[:8]:
    print(k,'spp05 %.3f ivm %.1f spp10 %.2f b8 %d/%.2f'%(r['spp05'],r['ivm05'],r['spp10'],r['b8p'],r['b8m']), {c:p[c] for c in ('dm.weight','days','shape.radius','shape.thickness') if p and c in p} if p else '')
# regression for e2e samples
X=[];Y={}
names=['log_dm','radius','thick','days','minsep','log_W']
for k,p,r in rows:
    if p is None or k.startswith('db_'): continue
    X.append([np.log(float(p['dm.weight'])),float(p['shape.radius']),float(p['shape.thickness']),float(p['days']),float(p['minneuronseparation']),np.log(float(p['all_interneuron_axons.axondm.dm_weight']))])
    for key in ('spp05','spp10','ivm05','b8p','b8m','b6p','pmax','sppmax'): Y.setdefault(key,[]).append(r[key])
X=np.array(X); Z=(X-X.mean(0))/X.std(0); n=len(Z)
print('n e2e',n)
for key,y in Y.items():
    y=np.array(y); ok=~np.isnan(y); A=np.c_[np.ones(ok.sum()),Z[ok]]; b,res,_,_=np.linalg.lstsq(A,y[ok],rcond=None)
    pred=A@b; r2=1-((y[ok]-pred)**2).sum()/((y[ok]-y[ok].mean())**2).sum(); se=np.sqrt(np.diag(np.linalg.inv(A.T@A))*((y[ok]-pred)**2).sum()/(ok.sum()-A.shape[1]))
    print('%-7s mean %.3f sd %.3f R2 %.2f | '%(key,y[ok].mean(),y[ok].std(),r2)+' '.join('%s %+.3f(t%.1f)'%(nm,b[i+1],b[i+1]/se[i+1]) for i,nm in enumerate(names)))
# pyr D=0.0175 (E4) p and spp vs dm:
