#!/usr/bin/env python3
"""make_grow.py PLAN.json OUTDIR: like scale_a/steer/make_steer.py (sample_arch pipeline) with the Q1 generator copy and bio_ranges copy; one job per item."""
import json, os, subprocess, sys
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE=RN+'overnight/grow/'; MY=RN+'pyr_dend/'
D=RN+'faster_path/D_tool'; PY='/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
GEN=HERE+'gen_mt2_p1000.py'
plan=json.load(open(sys.argv[1])); outdir=os.path.abspath(sys.argv[2]); os.makedirs(outdir,exist_ok=True)
base=json.load(open(RN+'e2e/stage1/spec_e2e.json')); jobs=None
for it in plan['items']:
    spec=dict(n=1,seed=1,design='random',rows_per_sheet=1,params={},nesfarm=dict(base.get('nesfarm',{}),generator=GEN))
    for k,v in base['params'].items():
        if v['type']=='fixed': spec['params'][k]=v
    for k,v in it['setting'].items(): spec['params'][k]={'type':'fixed','value':v}
    spec['params']['randomseed']={'type':'fixed','value':it['seed']}
    for k,v in it['dsyn'].items(): spec['params'][k]={'type':'fixed','value':v}
    sd=os.path.join(outdir,it['name']); os.makedirs(sd,exist_ok=True); json.dump(spec,open(os.path.join(sd,'spec.json'),'w'),indent=1)
    r=subprocess.run([PY,D+'/sample_arch.py',D+'/ca3_arch.json',os.path.join(sd,'spec.json'),'--out',os.path.join(sd,'design'),'--mode','both','--base',D+'/ca3_base_E4','--limits','reject','--bio-ranges',HERE+'bio_ranges_Q1.json'],capture_output=True,text=True,env=dict(os.environ,PYTHONPATH='/home/johnjose/cos/netmorph_work/extra'))
    assert r.returncode==0 and '1/1 samples ok' in r.stdout+r.stderr,(it['name'],r.stdout[-800:],r.stderr[-800:])
    j=json.load(open(os.path.join(sd,'design','jobs_nesfarm.json'))); job=j['jobs'][0]; job['name']=it['name']; job['slots']=1
    assert job['cmd'][1]==GEN, job['cmd'][1]
    if plan.get('savemodels'): job['cmd'].insert(job['cmd'].index('-deleteresident'),'-savemodels')
    if jobs is None: jobs=dict(_comment='W1 overnight',defaults=j['defaults'],jobs=[])
    jobs['jobs'].append(job)
json.dump(jobs,open(os.path.join(outdir,'jobs.json'),'w'),indent=1); print('wrote',len(jobs['jobs']),'jobs')
