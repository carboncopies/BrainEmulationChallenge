#!/usr/bin/env python3
"""make_steer.py PLAN.json OUTDIR : like e2e/make_jobs.py (same sample_arch pipeline) plus per-item steering post-processing of the generated modelfile.
item: {"name","setting":{...},"seed", "dsyn":{...}, "steer": {"groups": [[idx...],...] | "mod": null}}  idx = pyramidal index within region In (0-based).
Steering edits design/sheets/modelfile.netmorph: for steered cells, region-level 'In.attractedto' loses NGF_In (kept NGF_In_int); each steered cell
gets idx.In.pyramidal.k.attractors=NGF_G<g> and idx.In.pyramidal.k.attractedto=NGF_G<g>. Unsteered cells (G2 arm) keep the region-level attraction only if
'region_attraction': true (then region-level line is left as is and steered cells ADD their group chemical)."""
import json, os, subprocess, sys, re
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
D = RN + 'faster_path/D_tool'; PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
plan = json.load(open(sys.argv[1])); outdir = os.path.abspath(sys.argv[2]); os.makedirs(outdir, exist_ok=True)
base_spec = json.load(open(RN + 'e2e/stage1/spec_e2e.json')); jobs = None
for it in plan['items']:
    spec = dict(n=1, seed=1, design='random', rows_per_sheet=1, params={}, nesfarm=base_spec.get('nesfarm', {}))
    for k, v in base_spec['params'].items():
        if v['type'] == 'fixed': spec['params'][k] = v
    for k, v in it['setting'].items(): spec['params'][k] = {'type': 'fixed', 'value': v}
    spec['params']['randomseed'] = {'type': 'fixed', 'value': it['seed']}
    for k, v in it.get('dsyn', {}).items(): spec['params'][k] = {'type': 'fixed', 'value': v}
    sd = os.path.join(outdir, it['name']); os.makedirs(sd, exist_ok=True); json.dump(spec, open(os.path.join(sd, 'spec.json'), 'w'), indent=1)
    r = subprocess.run([PY, D + '/sample_arch.py', D + '/ca3_arch.json', os.path.join(sd, 'spec.json'), '--out', os.path.join(sd, 'design'), '--mode', 'both', '--base', D + '/ca3_base_E4', '--limits', 'reject'],
                       capture_output=True, text=True, env=dict(os.environ, PYTHONPATH='/home/johnjose/cos/netmorph_work/extra'))
    assert r.returncode == 0 and '1/1 samples ok' in r.stdout + r.stderr, (it['name'], r.stdout[-800:], r.stderr[-800:])
    st = it.get('steer')
    if st:
        mf = os.path.join(sd, 'design', 'sheets', 'modelfile.netmorph'); txt = open(mf).read()
        assert txt.count('\nIn.attractedto=NGF_In NGF_In_int;') == 1, 'region line not found'
        steered = [k for g in st['groups'] for k in g]
        lines = []
        if not st.get('region_attraction'): txt = txt.replace('\nIn.attractedto=NGF_In NGF_In_int;', '\nIn.attractedto=NGF_In_int;')
        for gi, g in enumerate(st['groups']):
            for k in g:
                lines.append('idx.In.pyramidal.%d.attractors=NGF_G%d;' % (k, gi)); lines.append('idx.In.pyramidal.%d.attractedto=NGF_G%d;' % (k, gi))
        txt += '\n# STEERING (scale_a): per-cell group attractors\n' + '\n'.join(lines) + '\n'; open(mf, 'w').write(txt)
        json.dump(st, open(os.path.join(sd, 'steer.json'), 'w'))
    j = json.load(open(os.path.join(sd, 'design', 'jobs_nesfarm.json'))); job = j['jobs'][0]; job['name'] = it['name']; job['slots'] = 1
    if plan.get('savemodels'): job['cmd'].insert(job['cmd'].index('-deleteresident'), '-savemodels')
    if jobs is None: jobs = dict(_comment='scale_a steer', defaults=j['defaults'], jobs=[])
    jobs['jobs'].append(job)
json.dump(jobs, open(os.path.join(outdir, 'jobs.json'), 'w'), indent=1); print('wrote', len(jobs['jobs']), 'jobs')
