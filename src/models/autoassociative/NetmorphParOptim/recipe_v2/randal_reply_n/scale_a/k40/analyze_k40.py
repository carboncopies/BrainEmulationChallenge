import json,glob,numpy as np
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; WIN=30.0
sets=json.load(open(RN+'scale_a/k40/sets_k40.json')); res={}
for f in sorted(glob.glob(RN+'scale_a/k40/raw/raw_*.json')):
    d=json.load(open(f)); S=sets[d['name']]; PYR=set(S['pyr']); P=set(d['members']); sp={int(k):np.array(v) for k,v in d['spikes'].items()}
    fired=lambda c,a,b: c in sp and np.any((sp[c]>=a)&(sp[c]<b)); rows=[]
    for e in d['events']:
        t=min(tt for tt,c in e['cues']) if e['cues'] else e['t']; cue=set(e['cue']); nonc=[c for c in P if c not in cue]; got=[c for c in nonc if fired(c,t-0.01,t+WIN)]
        spur=[c for c in PYR if c not in P and c not in cue and fired(c,t-0.01,t+WIN)]
        after=[x for c in PYR if c in sp for x in sp[c] if t-0.01<=x<t+2900 and not (c in cue and x<t+2.0)]
        late=[x for x in after if x>=t+100]
        rows.append(dict(kind=e['kind'],frac=(len(got)/len(nonc) if nonc else None),full=(len(got)==len(nonc) and len(nonc)>0),spur=len(spur),last=(max(after)-t) if after else None,n_after=len(after),late=len(late)))
    r={}
    for kind in ('full','p75','p50','p25','p1'):
        x=[y for y in rows if y['kind']==kind]; ok75=[y for y in x if y['frac'] is not None and y['frac']>=0.75]
        r[kind]=dict(n=len(x),frac=[round(y['frac'],2) for y in x if y['frac'] is not None],ok75=len(ok75),full=sum(y['full'] for y in x),ends_le50=sum(1 for y in ok75 if y['last'] is not None and y['last']<=50),spur_med=float(np.median([y['spur'] for y in x])),spur_max=max(y['spur'] for y in x),late=sum(y['late']>0 for y in x))
    un=[y for y in rows if y['kind']=='unrel']; bl=[y for y in rows if y['kind']=='blank']; r['unrel_silent']=sum(y['n_after']==0 for y in un); r['blank_silent']=sum(y['n_after']==0 for y in bl)
    a=r['p75']; pas=a['ok75']>=3 and a['ends_le50']>=a['ok75'] and r['unrel_silent']==4 and r['blank_silent']==4 and a['spur_med']<=2
    r.update(PASS=bool(pas),K=d['K'],d_min=min(d['indeg'].values()),d_mean=float(np.mean(list(d['indeg'].values()))),programmed_input_max=d['programmed_input_max'])
    res['%s_K%d'%(d['name'],d['K'])]=r
    print('%-14s K%d d min %d mean %.1f | p75 frac %s ok75 %d/4 ends<=50 %d spur med %.0f max %d | p50 frac %s ok75 %d/4 | p25 %s | unrel %d/4 blank %d/4 | late %d | PASS %s'%(d['name'],d['K'],r['d_min'],r['d_mean'],a['frac'],a['ok75'],a['ends_le50'],a['spur_med'],a['spur_max'],r['p50']['frac'],r['p50']['ok75'],r['p25']['frac'],r['unrel_silent'],r['blank_silent'],a['late'],pas))
json.dump(res,open(RN+'scale_a/k40/results.json','w'),indent=1)
