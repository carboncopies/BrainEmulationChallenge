import json,glob,collections,sys
import numpy as np
for run in ['G300W_w1y_ON26t1','G300W_t1_ON26t1','G300W_t2_ON26t1','G300W_t3_ON26t1','G300W_t4_ON26t1','G300W_f1_ON27F','G300W_f1x_ON27F']:
    d=json.load(open(glob.glob(run+'/raw*.json')[0]))
    P=d['programmed']; mem=set(d['members']); ints=set(d['ints'])
    W=collections.defaultdict(float)
    for rec in ('ampa','nmda'):
        for a,b,w in P.get(rec,[]): W[(a,b)]+=w
    inn=collections.defaultdict(list)
    for (a,b),w in W.items(): inn[b].append((a,w))
    dmem={m:sum(1 for a,w in inn[m] if a in mem) for m in mem}
    sp={int(k):np.array(v) for k,v in d['spikes'].items()}
    print('==',run,d['design'])
    for ev in d['events']:
        if ev['kind'] not in ('p25','p50'): continue
        t0=ev['t']; cue=set(ev['cue'])
        def first(c):
            s=sp.get(c); 
            if s is None: return None
            x=s[(s>=t0)&(s<t0+30)]
            return x[0]-t0 if len(x) else None
        cin={m:sum(w for a,w in inn[m] if a in cue) for m in mem-cue}
        ncue={m:sum(1 for a,w in inn[m] if a in cue) for m in mem-cue}
        fired=[(m,first(m)) for m in mem-cue if first(m) is not None]
        intf=[first(i) for i in ints]; intf=[x for x in intf if x is not None]
        fi=min(intf) if intf else None
        vals=sorted(cin.values(),reverse=True)
        if ev['kind']=='p25':
            print(ev['label'],'leak',[(m,round(t,1),dmem[m],ncue[m],round(cin[m],1)) for m,t in sorted(fired,key=lambda x:x[1])],'firstInt',None if fi is None else round(fi,1),'top5 cued-input',[round(v,1) for v in vals[:5]])
        else:
            early=[(m,round(t,1),round(cin[m],1)) for m,t in fired if t< (fi or 99)]
            print(ev['label'],'n fired',len(fired),'firstInt',None if fi is None else round(fi,1),'pre-int fired cin min',min([c for _,_,c in early]) if early else None, 'n pre-int',len(early),'top5',[round(v,1) for v in vals[:5]])
