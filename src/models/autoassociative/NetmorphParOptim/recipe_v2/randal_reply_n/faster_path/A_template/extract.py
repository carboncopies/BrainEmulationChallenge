"""Template library: read-only parse of the 10 grown E4 NetMorph models -> lib/<seed>.npz (segments with axon/dendrite labels, soma, types, real synapses). Uses rt.io_netmorph."""
import sys, os, json, numpy as np, time
from multiprocessing import Pool
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/realism_tester'; sys.path.insert(0, R)
from rt import io_netmorph
roots = json.load(open(R + '/roots.json')); ROOT = roots['netmorph_roots'][0]
def job(alias):
    t = time.time(); path = os.path.join(ROOT, roots['aliases'][alias]['netmorph']); m = io_netmorph.load(path)
    reg = m.region
    np.savez_compressed('lib/%s.npz' % alias, types=np.array(m.cell_type), soma=m.soma, soma_r=m.soma_r, seg_cell=m.seg_cell.astype(np.int32), seg_kind=m.seg_kind.astype(np.int8),
        p0=m.p0.astype(np.float32), p1=m.p1.astype(np.float32), syn_pre=m.syn_pre.astype(np.int32), syn_post=m.syn_post.astype(np.int32), syn_xyz=m.syn_xyz.astype(np.float32), syn_sign=m.syn_sign.astype(np.int8),
        region=json.dumps(reg), path=path)
    return alias, len(m.seg_cell), len(m.syn_pre), time.time() - t
if __name__ == '__main__':
    os.makedirs('lib', exist_ok=True)
    with Pool(10) as p:
        for r in p.imap_unordered(job, list(roots['aliases'])): print(r, flush=True)
