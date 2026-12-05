import sys,re,glob,numpy as np; sys.path.insert(0,'../realism_tester')
from rt import io_nes, io_netmorph
from rt.model import AXON,DEND
def raw(ns):
    cls,h=io_nes.header(ns); mm=np.memmap(ns,dtype='u1',mode='r'); o=76
    sg,o=io_nes._arr(mm,o,io_nes.SG,h['SG']); sph,o=io_nes._arr(mm,o,io_nes.SPH,h['Sph']); cyl,o=io_nes._arr(mm,o,io_nes.CYL,h['Cyl']); box,o=io_nes._arr(mm,o,io_nes.BOX,h['Box']); comp,o=io_nes._arr(mm,o,io_nes.COMP,h['Comp']); rec,o=io_nes._arr(mm,o,io_nes.REC,h['Rec'])
    nl=io_nes._neuron_flats(mm,o,h); return h,sg,cyl,comp,rec,nl
for tag in ('cvold','cvnew2'):
    base='farm/%s/'%tag; lg=open(base+'jobs/CONV/job.log',errors='replace').read()
    nm=re.search(r'NETMORPH_OUT runID=\d+ arm=\S+ seed=\d+ dir=(\S+)',lg).group(1).rstrip('/')
    ns=glob.glob(base+'i0/out/Admonishing/Models/*CONV*')[0]
    m=io_netmorph.load(nm); h,sg,cyl,comp,rec,nl=raw(ns)
    geo=lambda ids:sg[comp['Shape'][ids]]['Idx'].astype(np.int64)
    L=lambda ids:float(np.linalg.norm(cyl['P1'][geo(ids)]-cyl['P0'][geo(ids)],axis=1).sum())
    nd=sum(len(n['dend']) for n in nl); na=sum(len(n['axon']) for n in nl)
    ndl=sum(L(n['dend']) for n in nl); nal=sum(L(n['axon']) for n in nl)
    nma=int((m.seg_kind==AXON).sum()); nmd=int((m.seg_kind==DEND).sum()); la=float(m.seg_len()[m.seg_kind==AXON].sum()); ld=float(m.seg_len()[m.seg_kind==DEND].sum())
    print('==',tag,'NetMorph dir',nm.split('/')[-1])
    print(' NetMorph: axon segs %d (%.0f um), dend segs %d (%.0f um), total %d'%(nma,la,nmd,ld,nma+nmd))
    print(' NES file: header Cyl %d, dend-list %d (%.0f um), axon-list %d (%.0f um)'%(h['Cyl'],nd,ndl,na,nal))
    ok=0
    for k,n in enumerate(nl):
        ok+= (len(n['dend'])==int(((m.seg_cell==k)&(m.seg_kind==DEND)).sum()) and len(n['axon'])==int(((m.seg_cell==k)&(m.seg_kind==AXON)).sum()))
    print(' neurons whose dend/axon list sizes equal NetMorph per-neuron counts: %d of %d'%(ok,len(nl)))
    ax=set(int(i) for n in nl for i in n['axon']); de=set(int(i) for n in nl for i in n['dend'])
    s=set(int(x) for x in rec['Src']); d=set(int(x) for x in rec['Dst'])
    print(' receptors: Src in axon list %d/%d, Dst in dend list %d/%d, Src in dend list %d, Dst in axon list %d'%(len(s&ax),len(s),len(d&de),len(d),len(s&de),len(d&ax)))
    m2=io_nes.load(ns); print(' tester NES adapter geometry_mode:',m2.meta['geometry_mode'],'labels:',m2.meta['axon_dendrite_labels'][:40])
