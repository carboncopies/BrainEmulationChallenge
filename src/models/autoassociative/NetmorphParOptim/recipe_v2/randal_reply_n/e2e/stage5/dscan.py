#!/usr/bin/env python3
"""Stage 5 / claim C2: D_synmax threshold scan on a grown network's own arbors (B_hybrid idea 1, code reused unchanged).
For each NetMorph dir: candidates() once (Dmax 0.3 um), then choose
  D_PP = largest grid value with Pyr->Pyr p <= 0.05 (middle of the 0.009-0.10 band, so seed noise keeps it inside),
  D_IP = smallest grid value with Int->Pyr spp >= 4.2 (margin over 4), D_PI = D_II = 0.03 (E4).
usage: dscan.py OUT.json KEY=NETMORPH_DIR [...]"""
import sys, json, time, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/B_hybrid')
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/realism_tester')
import common as C            # candidates(), table()  (chdirs into A_template)
from rt import io_netmorph
GRID_PP = [0.0005, 0.00075, 0.001, 0.0015, 0.002, 0.0025, 0.003, 0.004, 0.005, 0.0075, 0.01, 0.0175]
GRID_IP = [0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05, 0.06, 0.07, 0.08, 0.1, 0.15]
out = {}
for kv in sys.argv[2:]:
    key, d = kv.split('=', 1); t = time.time(); m = io_netmorph.load(d); ct = np.array(m.cell_type)
    pre, post, xyz, dist = C.candidates(m.seg_cell, m.seg_kind, m.p0, m.p1, ct, Dmax=0.3)
    e4 = C.table(pre, post, dist, ct, dict(pp=0.0175, pi=0.03, ip=0.03, ii=0.03))
    pp = {D: C.table(pre, post, dist, ct, dict(pp=D, pi=0.03, ip=0.03, ii=0.03))['pp'] for D in GRID_PP}
    ip = {D: C.table(pre, post, dist, ct, dict(pp=0.0175, pi=0.03, ip=D, ii=0.03))['ip'] for D in GRID_IP}
    dpp = max([D for D in GRID_PP if pp[D]['p'] <= 0.05], default=None)
    dip = min([D for D in GRID_IP if ip[D]['spp'] >= 4.2], default=None)
    chosen = dict(pp=dpp or GRID_PP[0], pi=0.03, ip=dip or GRID_IP[-1], ii=0.03)
    pred = C.table(pre, post, dist, ct, chosen)
    out[key] = dict(dir=d, n_candidates=int(len(pre)), e4=e4, scan_pp={str(k): v for k, v in pp.items()}, scan_ip={str(k): v for k, v in ip.items()},
                    chosen=chosen, found=dict(pp=dpp is not None, ip=dip is not None), predicted=pred, seconds=round(time.time() - t, 1))
    print(key, 'D', chosen, 'pred p_PP %.3f spp_IP %.2f' % (pred['pp']['p'], pred['ip']['spp']), 'E4 p_PP %.3f spp_IP %.2f' % (e4['pp']['p'], e4['ip']['spp']), flush=True)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
