import json,glob,os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=json.load(open('results_enc.json'))
# Fig1 uncued-member firing fraction vs cue size
fig,ax=plt.subplots(1,2,figsize=(11,4),sharey=True)
for a,net in zip(ax,['V2T140','G300W']):
    for t,d in sorted(R.items()):
        if not t.startswith(net): continue
        u=d.get('uncued_members_firing_30ms') 
        if u is None: continue
        xs,ys=[],[]
        for k,c in (('p25',25),('p50',50),('p75',75)):
            v=u[k]; xs.append(c); ys.append(sum(a_/b_ for a_,b_ in v)/len(v))
        a.plot(xs,ys,'o-' if 'Gon' in t else 's--',label=t[len(net)+1:])
    a.set_title(net);a.set_xlabel('cue size (% of members)');a.set_xticks([25,50,75])
ax[0].set_ylabel('mean fraction of UNCUED members that fire');ax[1].legend(fontsize=7)
plt.tight_layout();plt.savefig('fig1_uncued_completion.png',dpi=120)
# Fig3 F vs B training
fig,a=plt.subplots(figsize=(7,4));names=[];F=[];B=[]
for f in sorted(glob.glob('runs/*_tr*/raw_*_tr?.json')):
    d=json.load(open(f));
    if 'bias' not in d: continue
    names.append(d['tag']+('\n'+d['proto']));F.append(d['bias']['F']);B.append(d['bias']['B'])
import numpy as np
x=np.arange(len(names));a.bar(x-.2,F,.4,label='forward (pre idx<post idx)');a.bar(x+.2,B,.4,label='backward')
a.set_xticks(x);a.set_xticklabels(names,fontsize=7);a.set_ylabel('dw per volley');a.legend();plt.tight_layout();plt.savefig('fig3_fwd_bwd.png',dpi=120)
# Fig2 member input
dry={'V2T140':json.load(open('dry_V2T140.json')),'G300W':json.load(open('dry_G300W.json'))}
fig,a=plt.subplots(figsize=(7,4));lab=[];i=0
Tdes={'V2T140':41,'G300W':31}
for t,d in sorted(R.items()):
    if '_Gon' not in t or 'trC' in t: continue
    m=d.get('member_input_before_cap') 
    if m is None: continue
    ma=d.get('member_input_after')
    a.bar(i-.2,m['median'],.4,color='C0');a.bar(i+.2,ma['median'],.4,color='C1');lab.append(t.replace('_Gon',''));i+=1
a.axhline(41,ls=':',c='k');a.axhline(31,ls='--',c='k');a.set_xticks(range(i));a.set_xticklabels(lab,fontsize=8)
a.set_ylabel('median member input (nS)');a.set_title('learned input before (blue) / after (orange) cap; lines: T 41 (V2T140), 31 (G300W)')
plt.tight_layout();plt.savefig('fig2_member_input.png',dpi=120)
# pyr->int drift >10%
for f in sorted(glob.glob('runs/*_tr?/raw_*_tr?.json')):
    d=json.load(open(f));dr=d['pyr_int_drift'];
    big=sum(1 for p,q,w0,w1,*_ in dr if w0>0 and abs(w1-w0)/w0>0.1)
    print(d['tag'],'pyr_int pairs moved>1e-4',len(dr),'>10%',big)
