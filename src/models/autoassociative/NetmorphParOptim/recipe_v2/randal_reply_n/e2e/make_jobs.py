#!/usr/bin/env python3
"""Emit one-growth sheets + a nesfarm job file for explicit settings, via faster_path/D_tool/sample_arch.py (fixed-value specs).
usage: make_jobs.py PLAN.json OUTDIR
PLAN.json: {"savemodels": true|false, "items": [{"name": "c1f_r1", "setting": {sheet/raw params...}, "seed": 123,
                                                 "dsyn": {"D_synmax.pyramidal.pyramidal": 0.002, ...}}]}"""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, '..', 'faster_path', 'D_tool')
PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
plan = json.load(open(sys.argv[1])); outdir = os.path.abspath(sys.argv[2]); os.makedirs(outdir, exist_ok=True)
base_spec = json.load(open(os.path.join(H, 'stage1', 'spec_e2e.json')))
jobs = None
for it in plan['items']:
    spec = dict(n=1, seed=1, design='random', rows_per_sheet=1, params={}, nesfarm=base_spec.get('nesfarm', {}))
    for k, v in base_spec['params'].items():
        if v['type'] == 'fixed':
            spec['params'][k] = v
    for k, v in it['setting'].items():
        spec['params'][k] = {'type': 'fixed', 'value': v}
    spec['params']['randomseed'] = {'type': 'fixed', 'value': it['seed']}
    for k, v in it.get('dsyn', {}).items():
        spec['params'][k] = {'type': 'fixed', 'value': v}
    sd = os.path.join(outdir, it['name']); os.makedirs(sd, exist_ok=True)
    json.dump(spec, open(os.path.join(sd, 'spec.json'), 'w'), indent=1)
    r = subprocess.run([PY, os.path.join(D, 'sample_arch.py'), os.path.join(D, 'ca3_arch.json'), os.path.join(sd, 'spec.json'), '--out', os.path.join(sd, 'design'),
                        '--mode', 'both', '--base', os.path.join(D, 'ca3_base_E4'), '--limits', 'reject'],
                       capture_output=True, text=True, env=dict(os.environ, PYTHONPATH='/home/johnjose/cos/netmorph_work/extra'))
    assert r.returncode == 0 and '1/1 samples ok' in r.stdout + r.stderr, (it['name'], r.stdout[-800:], r.stderr[-800:])
    j = json.load(open(os.path.join(sd, 'design', 'jobs_nesfarm.json')))
    job = j['jobs'][0]; job['name'] = it['name']; job['slots'] = 1
    if plan.get('savemodels'):
        job['cmd'].insert(job['cmd'].index('-deleteresident'), '-savemodels')
    if jobs is None:
        jobs = dict(_comment='e2e make_jobs.py', defaults=j['defaults'], jobs=[])
    jobs['jobs'].append(job)
json.dump(jobs, open(os.path.join(outdir, 'jobs.json'), 'w'), indent=1)
print('wrote', len(jobs['jobs']), 'jobs to', os.path.join(outdir, 'jobs.json'))
