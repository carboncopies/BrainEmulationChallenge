import json, collections
from nclib import passes
from sweep import ok
out=json.load(open('stage2.json')); S=('66666','77777')
def p6(a): return passes(a,5,3,6)
def p30(a): return passes(a,5,3,6)  # same fractions on 30/class
def mech(kw): return '+'.join(k for k in ('std','sahp','gabab','tha') if k in kw) or 'none'
rows=[]
for o in out:
    tr=all(ok(o['train'][s]) for s in S); h6=all(p6(o['h6'][s]) for s in S); h30=all(p30(o['h30'][s]) for s in S)
    f30=min(min(o['h30'][s]['p75']['comp_end']/30,o['h30'][s]['p50']['comp_end']/30) for s in S)
    sil=sum(o['h30'][s]['p25']['anyunc']+o['h30'][s]['p1']['anyunc'] for s in S)
    rows.append(dict(o=o,m=mech(o['kw']),tr=tr,h6=h6,h30=h30,p50=min(o['h30'][s]['p50']['comp_end']/30 for s in S),p75=min(o['h30'][s]['p75']['comp_end']/30 for s in S),sil=sil))
c=collections.defaultdict(lambda:[0,0,0,0])
for r in rows:
    d=c[r['m']]; d[0]+=1; d[1]+=r['tr']; d[2]+=r['h6']; d[3]+=r['h30']
print('mech n train_pass heldout6_pass heldout30_pass'); 
for k,v in sorted(c.items(), key=lambda x:-x[1][3]): print(k,v)
print('train-pass failing h6:',sum(r['tr'] and not r['h6'] for r in rows),'of',sum(r['tr'] for r in rows))
best=sorted([r for r in rows if r['h30']],key=lambda r:-(r['p50']+r['p75']))[:15]
for r in best: o=r['o']; print(r['m'],o['kw'],o['des'],o['f'],o['r'],'p75 %.2f p50 %.2f sil %d'%(r['p75'],r['p50'],r['sil']))
json.dump([dict(m=r['m'],kw=r['o']['kw'],des=r['o']['des'],f=r['o']['f'],r=r['o']['r'],tr=r['tr'],h6=r['h6'],h30=r['h30'],p75=r['p75'],p50=r['p50'],sil=r['sil']) for r in rows],open('stage2_summary.json','w'))
