"""HCAP runner (PREREG_HCAP.md). Offline only. Each job: build graph, transform, singles() once, then select() under rule D and rule D2.
Families:
  reg_o2 : the O-2 G_needed rerun set (o2lib.base_graphs: H1-3 x 5 bases x E_max none/240/150/100 x draws; G 13.72, 14.7) = 300 jobs
  reg_nd : the ND set (ND seeds 1-3 x grown/x1.5/x2 x E_max x draws; G 13.72, 14.7) = 180 jobs
  hcap   : ND grown x H-cap arms (ARMS) x draws; G 13.72, 14.7 = 252 jobs
Network index k uses o2lib.NETS[k] for the candidate and trim streams (as O-2 and ND did).
Usage: run_hcap.py <out.json>   (NWORK workers, default 8)"""
import sys, os, json, time, hashlib, numpy as np
from multiprocessing import Pool
HD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HD); sys.path.insert(0, os.path.join(HD, '..', 'ND'))
import hcaplib as H, o2lib
GS = [13.72, 14.7]
ARMS = [('none', None)] + [('load', v) for v in (100, 60, 40, 30)] + [('indeg', v) for v in (32, 24, 16, 12, 8)] + \
       [('outdeg', v) for v in (24, 12)] + [('spp', v) for v in (2, 1)] + [('spp2_indeg', 16), ('spp2_load', 60)]
DRAWN = {'load', 'indeg', 'outdeg', 'spp2_indeg', 'spp2_load'}
O2BG = o2lib.base_graphs()
NDG = [np.load(os.path.join(HD, 'G_ND%d.npy' % (k + 1))) for k in range(3)]
MULT = {'grown': 1.0, 'a_m1.5': 1.5, 'a_m2': 2.0}


def graph(fam, k, base, arm, val, draw):
    if fam == 'reg_o2': G0 = O2BG[(o2lib.NETS[k], base)]; return G0, o2lib.trim(G0, val, draw, o2lib.NETS[k])
    if fam == 'reg_nd': G0 = NDG[k] * MULT[base]; return G0, o2lib.trim(G0, val, draw, o2lib.NETS[k])
    G0 = NDG[k]; return G0, H.transform(G0, arm, val, draw, k)


def job(a):
    fam, k, base, arm, val, draw, Gn = a; t = time.time(); h = o2lib.NETS[k]
    G0, (G, rem) = graph(fam, k, base, arm, val, draw)
    cands = H.singles(G, h, 0.75, Gn)
    out = dict(fam=fam, k=k, base=base, arm=arm, val=val, draw=draw, G=Gn, n_single_pass=int(sum(x[0] for x in cands)),
               best_single=int(max(x[1] for x in cands)), n_single_attr=H.n_attr(cands), n_removed=len(rem),
               frac_E_removed=float(sum(x[2] for x in rem) / G0.sum()) if G0.sum() else 0.0,
               p=float((G > 0).sum() / (len(G) * (len(G) - 1))), spp=float(np.rint(G / H.GU).sum() / max((G > 0).sum(), 1)),
               in_median=float(np.median(G.sum(0))), in_max=float(G.sum(0).max()), indeg_median=float(np.median((G > 0).sum(0))))
    for rule, sd in (('D', True), ('D2', False)):
        out[rule] = H.select(G, cands, 0.75, Gn, seed_disjoint=sd)
    out['secs'] = time.time() - t
    return out


def jobs():
    J = []
    for g in GS:
        for k in range(3):
            for b in o2lib.BASE:
                for e in o2lib.EMAX:
                    for d in (o2lib.DRAWS if e else [0]): J.append(('reg_o2', k, b, 'load', e, d, g))
            for b in MULT:
                for e in o2lib.EMAX:
                    for d in (o2lib.DRAWS if e else [0]): J.append(('reg_nd', k, b, 'load', e, d, g))
            for arm, v in ARMS:
                for d in ((0, 1, 2) if arm in DRAWN else [0]): J.append(('hcap', k, 'grown', arm, v, d, g))
    return J


if __name__ == '__main__':
    import nd_hub
    P = json.load(open(os.path.join(HD, '..', 'ND', 'runs', 'pipeline.json')))['final']
    for k, s in enumerate(('63121', '63122', '63123')):
        assert np.array_equal(nd_hub.graph_from_dir(P[s][1]), NDG[k]), 'G_ND%d differs from the ND Netmorph output' % (k + 1)
    J = jobs(); c = {f: sum(j[0] == f for j in J) for f in ('reg_o2', 'reg_nd', 'hcap')}; print('jobs', len(J), c, flush=True)
    assert c == {'reg_o2': 300, 'reg_nd': 180, 'hcap': 252}
    # longest families first is irrelevant for correctness; hcap first so the main result exists early
    J.sort(key=lambda j: ({'hcap': 0, 'reg_nd': 1, 'reg_o2': 2}[j[0]]))
    NW = int(os.environ.get('NWORK', '8')); t0 = time.time(); out = []
    with Pool(NW) as Pp:
        for i, r in enumerate(Pp.imap_unordered(job, J)):
            out.append(r)
            if i % 25 == 0 or i == len(J) - 1: print('done', i + 1, '/', len(J), '%.0f s' % (time.time() - t0), flush=True)
            if i % 100 == 99: json.dump(out, open(sys.argv[1] + '.partial', 'w'), default=str)
    json.dump(dict(results=out, secs=time.time() - t0), open(sys.argv[1], 'w'), default=str)
    print('ALL DONE', len(out), '%.0f s' % (time.time() - t0), flush=True)
