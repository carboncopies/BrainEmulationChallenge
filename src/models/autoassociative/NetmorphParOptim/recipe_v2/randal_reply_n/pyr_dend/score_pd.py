#!/usr/bin/env python3
"""score_pd.py TAGDIR NAME...: realism tester (ca3_verified) on finished growths of farm/<tag>; writes scores/<name>.json (metrics subset + directive check)."""
import sys, os, re, json, glob, subprocess
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; H = RN + 'pyr_dend/'; PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
KEYS = ['length.dendrite.pyramidal', 'reach_max.dendrite.pyramidal', 'ball_index.dendrite.pyramidal', 'length.dendrite.interneuron', 'length.axon.interneuron', 'reach_max.axon.interneuron', 'ball_index.axon.interneuron',
        'length.axon.pyramidal', 'conn_prob.pyramidal.to.pyramidal', 'syn_per_pair.pyramidal.to.pyramidal', 'conn_prob.interneuron.to.pyramidal', 'syn_per_pair.interneuron.to.pyramidal', 'syn_dendrite.pyramidal.from.pyramidal']
tag = sys.argv[1]; os.makedirs(H + 'scores', exist_ok=True)
for name in sys.argv[2:]:
    lg = H + 'farm/%s/jobs/%s/job.log' % (tag, name); txt = open(lg, errors='replace').read()
    m = re.search(r'NETMORPH_OUT runID=(\d+) arm=(\S+) seed=(\d+) dir=(\S+)', txt)
    if not m: print(name, 'no NETMORPH_OUT'); continue
    md = m.group(4).rstrip('/'); od = H + 'tester/' + name
    if not os.path.exists(od + '/results.json'):
        subprocess.run([PY, RN + 'realism_tester/realism_tester.py', '--model', md, '--profile', 'ca3_verified', '--out', od], capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
    M = json.load(open(od + '/results.json'))['models'][0]['metrics']
    out = dict(name=name, seed=int(m.group(3)), netmorph_dir=md)
    for k in KEYS:
        if k in M: out[k] = dict(mean=M[k]['mean'], median=M[k].get('median'))
    st = json.load(open(H + 'farm/%s/jobs/%s/status.json' % (tag, name))); out['wall_s'] = st.get('wall_s')
    json.dump(out, open(H + 'scores/%s.json' % name, 'w'), indent=1)
    d = out['length.dendrite.pyramidal']; print(name, 'pyr dend mean %.0f median %.0f' % (d['mean'], d['median']), 'int dend %.0f' % out['length.dendrite.interneuron']['mean'], 'int axon %.0f' % out['length.axon.interneuron']['mean'], 'wall %s' % out['wall_s'], flush=True)
