#!/usr/bin/env python3
"""card.py NAME [--noscan]: growth card for one finished growth: realism tester (item 1), pathway p/spp from the NES viz dump at the grown D (item 2), D scan of Pyr->Pyr on its own arbors,
Int->Pyr p/spp, saved-model path and NES ids. Writes cards/NAME.json and appends a line to CARDS.md."""
import sys,json,os,re,glob,subprocess,numpy as np
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; GR=RN+'overnight/grow/'; PY='/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
name=sys.argv[1]; card=dict(name=name)
for t in ('ovg0','ovg1','ovg2','ovg3','ovgdry'):
    lg=GR+'farm/%s/jobs/%s/job.log'%(t,name)
    if os.path.exists(lg): tag=t; break
card['tag']=tag; txt=open(lg,errors='replace').read()
m=re.search(r'NETMORPH_OUT runID=(\d+) arm=(\S+) seed=(\d+) dir=(\S+)',txt); card['seed']=int(m.group(3)); mdir=m.group(4).rstrip('/'); card['netmorph_dir']=mdir
card['viz']=GR+'farm/%s/jobs/%s/viz/sample_0000.json'%(tag,name); card['models_dir']=GR+'farm/%s/i0/out/Admonishing/Models'%tag
card['saved_models']=sorted(glob.glob(card['models_dir']+'/*%s*'%name)) 
st=json.load(open(GR+'farm/%s/jobs/%s/status.json'%(tag,name))); card['wall_s']=st.get('wall_s'); card['rc']=st.get('rc')
od=GR+'cards/%s_tester'%name
if not os.path.exists(od+'/results.json'):
    subprocess.run([PY,RN+'realism_tester/realism_tester.py','--model',mdir,'--profile','ca3_verified','--out',od],capture_output=True,text=True,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
M=json.load(open(od+'/results.json'))['models'][0]['metrics']; g=lambda k:M[k]['mean']
card['arbor']={k:g(k) for k in ('length.axon.interneuron','reach_max.axon.interneuron','reach_mean.axon.interneuron','ball_index.axon.interneuron','ball_index.axon.pyramidal','length.axon.pyramidal','conn_prob.pyramidal.to.pyramidal','syn_per_pair.pyramidal.to.pyramidal','conn_prob.interneuron.to.pyramidal','syn_per_pair.interneuron.to.pyramidal','conn_prob.pyramidal.to.interneuron','syn_per_pair.pyramidal.to.interneuron')}
L=card['arbor']['length.axon.interneuron']; Rm=card['arbor']['reach_max.axon.interneuron']
card['item1']=dict(length_ok=bool(21000<=L<=59000),reach_ok=bool(Rm>=380),pass_=bool(21000<=L<=59000 and Rm>=380),ball_le_2=bool(card['arbor']['ball_index.axon.interneuron']<=2))
d=json.load(open(card['viz'])); ty={n['id']:n['soma_type'] for n in d['neurons']}; card['ids']=dict(pyramidal=[i for i,t in ty.items() if t==1],interneuron=[i for i,t in ty.items() if t==2]); n1=len(card['ids']['pyramidal']); n2=len(card['ids']['interneuron'])
pw={}
for c in d['connections']:
    k=(ty[c['pre']],ty[c['post']]); a=pw.setdefault(k,{}); a[(c['pre'],c['post'])]=a.get((c['pre'],c['post']),0)+c['g_peak_sum']
names={(1,1):'PP',(1,2):'PI',(2,1):'IP',(2,2):'II'}; nn={1:n1,2:n2}
card['pathways']={names[k]:dict(p=len(v)/(nn[k[0]]*(nn[k[1]]-(1 if k[0]==k[1] else 0))),pairs=len(v),spp_by_g=sum(v.values())/0.98/len(v)) for k,v in pw.items() if k in names}
gab={i:0.0 for i in card['ids']['pyramidal']}
for (pre,post),gv in pw.get((2,1),{}).items(): gab[post]+=gv
gv=np.array(list(gab.values())); card['gaba_per_pyr']=dict(definition='sum over all interneurons of g_peak_sum(Int->Pyr) at weight 1, per pyramid (nS)',median=float(np.median(gv)),min=float(gv.min()),p5=float(np.percentile(gv,5)),max=float(gv.max()),frac_below_50=float((gv<50).mean()),reference_nS='50-76 (s77777 needed ~76)')
json.dump({str(k):v for k,v in gab.items()},open(GR+'cards/%s_gaba_per_pyr.json'%name,'w'))
card['dump_ids_note']='ids from viz dump: first pyramidal id %d, first interneuron id %d (not assumed 0-95); order in dump'%(min(card['ids']['pyramidal']),min(card['ids']['interneuron']))
p=card['pathways']['PP']['p']; card['item2']=dict(p=p,verdict='full' if 0.02<=p<=0.10 else ('fallback' if 0.10<p<=0.15 else 'out'))
if '--noscan' not in sys.argv:
    out=GR+'cards/%s_dscan.json'%name
    if not os.path.exists(out): subprocess.run([PY,RN+'scale_a/dscan_all.py',out,'%s=%s'%(name,mdir)],capture_output=True,text=True,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    if os.path.exists(out): card['dscan']=json.load(open(out))[name]['rows']; card['dscan_file']=out
json.dump(card,open(GR+'cards/%s.json'%name,'w'),indent=1)
open(GR+'CARDS.md','a').write('| %s | %s | wall %.0f min | int axon len %.0f um, reach_max %.0f, ball %.1f -> item1 %s | PP p %.3f spp %.2f (item2 %s) | IP p %.2f spp %.2f | GABA/pyr med %.0f min %.0f nS (all pyramids) | saved: %s |\n'%(name,tag,(card['wall_s'] or 0)/60,L,Rm,card['arbor']['ball_index.axon.interneuron'],'PASS' if card['item1']['pass_'] else 'fail',p,card['pathways']['PP']['spp_by_g'],card['item2']['verdict'],card['pathways']['IP']['p'],card['pathways']['IP']['spp_by_g'],card['gaba_per_pyr']['median'],card['gaba_per_pyr']['min'],len(card['saved_models'])))
print(json.dumps({k:card[k] for k in ('name','item1','item2','pathways','gaba_per_pyr')},indent=1))
