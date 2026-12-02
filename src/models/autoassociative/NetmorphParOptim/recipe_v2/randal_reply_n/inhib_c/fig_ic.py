import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def load(n): return json.load(open('runs/%s/rawI_%s.json'%(n,n)))
def ev(d, label):
    e=[x for x in d['events'] if x['label']==label][0]; sp={int(k):np.array(v) for k,v in d['spikes'].items()}; t0=e['t']
    out={c:(v[(v>=t0)&(v<t0+450)]-t0) for c,v in sp.items()}; return {c:v for c,v in out.items() if len(v)}, e
fig,ax=plt.subplots(2,2,figsize=(11,6),sharex=False)
on=load('I77c_s77777'); off=load('I77cx_s77777'); mem=on['A']
for col,(kind,lab) in enumerate((('p75','p75 12'),('p50','p50 7'))):
    for row,(d,name) in enumerate(((on,'GABA on (I77c)'),(off,'GABA OFF (ablation)'))):
        r,e=ev(d,lab); a=ax[row,col]
        ys={c:i for i,c in enumerate(mem)}
        for c,v in r.items():
            if c in ys: a.plot(v,[ys[c]]*len(v),'k|',ms=5)
            elif c<96: a.plot(v,[len(mem)+0.5]*len(v),'r|',ms=5)
            else: a.plot(v,[len(mem)+2]*len(v),'b|',ms=5)
        a.set_title('%s: %s, %s'%(lab,name,'cue %d of 16'%len(e['cue'])),fontsize=9); a.set_yticks([len(mem)/2,len(mem)+0.5,len(mem)+2]); a.set_yticklabels(['memory (16)','non-member','interneurons'],fontsize=7); a.axvline(50,color='gray',ls=':')
        a.set_xlim(0,450 if row==1 else 100)
for a in ax[1]: a.set_xlabel('ms after cue onset')

plt.tight_layout(); plt.savefig('fig_raster_I77c.png',dpi=130)
