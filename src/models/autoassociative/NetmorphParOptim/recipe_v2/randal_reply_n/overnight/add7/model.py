import json,glob,collections
import numpy as np
rng=np.random.default_rng(1)
def load(run):
    d=json.load(open(glob.glob(run+'/raw*.json')[0]))
    mem=d['members']; idx={m:i for i,m in enumerate(mem)}
    K=len(mem); W=np.zeros((K,K))
    for rec in ('ampa','nmda'):
        for a,b,w in d['programmed'].get(rec,[]):
            if a in idx and b in idx: W[idx[a],idx[b]]+=w
    return d,mem,idx,W
data=[]
for run in ['G300W_t1_ON26t1','G300W_f1_ON27F']:
    d,mem,idx,W=load(run)
    sp={int(k):np.array(v) for k,v in d['spikes'].items()}
    for ev in d['events']:
        if ev['kind']!='p25':continue
        t0=ev['t'];c=np.zeros(len(mem));c[[idx[x] for x in ev['cue']]]=1
        cin=c@W
        for m in mem:
            if m in ev['cue']:continue
            s=sp.get(m,np.array([]));f=((s>=t0)&(s<t0+30)).any()
            data.append((cin[idx[m]],f))
a=np.array(data)
for lo,hi in [(0,15),(15,18),(18,20),(20,22),(22,24),(24,26),(26,28),(28,40)]:
    sel=(a[:,0]>=lo)&(a[:,0]<hi); print(f'cin {lo}-{hi}: n {sel.sum()} fired {a[sel,1].sum():.0f}')
# cascade model on f1 W
d,mem,idx,W=load('G300W_f1_ON27F'); K=len(mem)
def pf(x,th,k): return 1/(1+np.exp(-(x-th)/k))
def run_ev(frac,s,th=27.0,k=2.0,casc_th=None,n=4000):
    leak=0;comp=0;rec=[]
    for _ in range(n):
        cue=rng.choice(K,int(frac*K),replace=False); act=np.zeros(K,bool);act[cue]=True
        # direct
        for it in range(6):
            inp=(act.astype(float)@W)*s
            p=pf(inp,th if it==0 else (casc_th or th),k)
            new=(~act)&(rng.random(K)<p)
            if not new.any():break
            act|=new
        nrec=act.sum()-len(cue); rec.append(nrec)
        leak+= nrec>=1; comp+= act.sum()>=0.75*K
    return leak/n, comp/n, np.mean(rec)
for th in (24,26,28):
  print('th',th)
  for s in (1.0,0.95,0.9,0.85,0.8,0.75,0.7):
    l25,c25,r25=run_ev(0.25,s,th,2.0,n=1500); l50,c50,r50=run_ev(0.5,s,th,2.0,n=600)
    print(f' s {s}: 25% P(leak/event) {l25:.2f} (6-event P(0 leaks) {(1-l25)**6:.2f}), 50% P(complete) {c50:.2f} mean rec {r50:.1f}')
from math import comb
print('--- grid: P(confirm pass) = P(0 leaks/6 at 25%) * P(>=3/6 complete at 50%) * P(>=5/6 at 75%)')
for th in (25,26,27,28):
  for T in (37,35,33,32,31,30,29):
    s=T/41
    l25,_,_=run_ev(0.25,s,th,2.0,n=2000); _,c50,_=run_ev(0.5,s,th,2.0,n=500); _,c75,_=run_ev(0.75,s,th,2.0,n=200)
    p50=sum(comb(6,k)*c50**k*(1-c50)**(6-k) for k in range(3,7)); p75=sum(comb(6,k)*c75**k*(1-c75)**(6-k) for k in range(5,7))
    print(f'th {th} T {T}: leak/ev {l25:.3f} P0/6 {(1-l25)**6:.2f} c50 {c50:.2f} c75 {c75:.2f} -> Ppass {(1-l25)**6*p50*p75:.2f}')
