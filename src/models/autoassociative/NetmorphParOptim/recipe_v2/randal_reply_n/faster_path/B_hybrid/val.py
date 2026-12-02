"""Validation of D scaling: counter at D=0.035/0.05 on grown arbors vs the real growths with those D (same arbors?)."""
import glob, os, json, time, numpy as np, sys
from common import *
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/realism_tester')
from rt import io_netmorph
ROOT = '/home/johnjose/BrainGenix/wt/linefix-instance/out/Admonishing/NetmorphOutput'
def D_of(d):
    for l in open(glob.glob(ROOT + '/' + d + '/*.clp')[0]):
        if l.startswith('D_synmax.pyramidal.pyramidal'): return float(l.split('=')[1].strip().rstrip(';'))
rows = []
for d in sorted(os.listdir(ROOT)):
    try: Dpp = D_of(d)
    except Exception: continue
    if Dpp in (0.035, 0.05):
        g = glob.glob(ROOT + '/' + d + '/*neurons')
        if not g or not glob.glob(ROOT + '/' + d + '/*synapses'): continue
        n = len([l for l in open(g[0]) if l[0] != '#' and l.strip()])
        if n == 116: rows.append((d, Dpp))
print(rows)
res = []
for d, Dpp in rows:
    m = io_netmorph.load(ROOT + '/' + d); ct = np.array(m.cell_type); t = time.time()
    pre, post, xyz, dist = candidates(m.seg_cell, m.seg_kind, m.p0, m.p1, ct, 0.3)
    mine = table(pre, post, dist, ct, dict(pp=Dpp, pi=0.03, ip=0.03, ii=0.03)); real = table(m.syn_pre, m.syn_post, np.zeros(len(m.syn_pre)), ct, dict(pp=1, pi=1, ip=1, ii=1))
    # same-arbor E4 model: match by soma positions
    match = None
    for a in ('s11111','s16180','s22222','s27182','s31415','s33333','s44444','s55555','s66666','s77777'):
        L = lib(a)
        if np.allclose(L['soma'], m.soma, atol=1e-3): match = a
    res.append(dict(folder=d, D=Dpp, match=match, mine=mine, real=real, secs=time.time() - t))
    print(d[:8], Dpp, match, 'PP contacts mine %d real %d (ratio %.3f) p %.3f/%.3f spp %.2f/%.2f' % (mine['pp']['n'], real['pp']['n'], mine['pp']['n'] / real['pp']['n'], mine['pp']['p'], real['pp']['p'], mine['pp']['spp'], real['pp']['spp']), 'others ratio', {k: round(mine[k]['n'] / max(real[k]['n'], 1), 3) for k in ('pi', 'ip', 'ii')}, flush=True)
json.dump(res, open('val.json', 'w'), indent=1)
