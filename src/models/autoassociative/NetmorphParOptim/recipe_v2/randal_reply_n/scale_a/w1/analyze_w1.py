import json,glob,sys,numpy as np
WIN=30.0
def score(d):
    sp={int(k):np.array(v) for k,v in d['spikes'].items()}; pats=d['patterns']; PYR=set(json.load(open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1/sets.json'))[d['key']]['pyr']); rows=[]
    fired=lambda c,a,b: c in sp and np.any((sp[c]>=a)&(sp[c]<b))
    for e in d['events']:
        t=min(tt for tt,c in e['cues']) if e['cues'] else e['t']; cue=set(e['cue']); P=set(pats[e['p']]) if e['p']>=0 else set()
        nonc=[c for c in P if c not in cue]; got=[c for c in nonc if fired(c,t-0.01,t+WIN)]
        spur=[c for c in PYR if c not in P and c not in cue and fired(c,t-0.01,t+WIN)]
        after=[x for c in PYR if c in sp for x in sp[c] if t-0.01<=x<t+2900 and not (c in cue and x<t+2.0)]
        rows.append(dict(kind=e['kind'],p=e['p'],complete=len(got)==len(nonc) and len(nonc)>0,nmem=len(got),nnon=len(nonc),spur=len(spur),last=(max(after)-t) if after else None,n_after=len(after)))
    return rows
res={}
for f in sorted(glob.glob('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1/raw/raw_*.json')):
    d=json.load(open(f)); d['mode']='_progcap' if f.endswith('progcap.json') else ''; rows=score(d); S=json.load(open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1/sets.json'))[d['key']]['sets'][str(d['K'])]
    for p in range(2):
        r={}
        for kind in ('full','p75','p50','p25','p1'):
            x=[y for y in rows if y['kind']==kind and y['p']==p]; ends=[y['last'] for y in x if y['complete'] and y['last'] is not None]
            r[kind]=dict(n=len(x),complete=sum(y['complete'] for y in x),recruit=sum(y['nmem']>0 for y in x),spur=sum(y['spur']>0 for y in x),ends_le50=sum(1 for y in x if y['complete'] and y['last'] is not None and y['last']<=50),median_last=float(np.median(ends)) if ends else None)
        un=[y for y in rows if y['kind']=='unrel']; bl=[y for y in rows if y['kind']=='blank']
        r['unrel_silent']=sum(y['n_after']==0 for y in un); r['blank_silent']=sum(y['n_after']==0 for y in bl)
        pas=r['p75']['complete']>=3 and r['p75']['ends_le50']>=r['p75']['complete'] and r['unrel_silent']==4 and r['blank_silent']==4
        r.update(PASS=bool(pas),d_min=S[p]['min_indeg'],pairs=S[p]['pairs'],K=d['K'])
        res['%s_K%d_set%d%s'%(d['key'],d['K'],p,d.get('mode',''))]=r
        print('%-26s d=%d pairs=%2d | p75 %d/4 (ends<=50: %d) p50 %d/4 p25 recruit %d | spur75 %d | unrel silent %d/4 blank %d/4 | PASS %s'%('%s K%d s%d%s'%(d['key'],d['K'],p,d.get('mode','')),S[p]['min_indeg'],S[p]['pairs'],r['p75']['complete'],r['p75']['ends_le50'],r['p50']['complete'],r['p25']['recruit'],r['p75']['spur'],r['unrel_silent'],r['blank_silent'],pas))
json.dump(res,open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scale_a/w1/results.json','w'),indent=1)
