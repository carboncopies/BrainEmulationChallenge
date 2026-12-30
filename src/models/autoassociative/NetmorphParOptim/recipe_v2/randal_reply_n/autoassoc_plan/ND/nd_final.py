"""ND (PREREG_ND.md §4-5): offline stage on the chosen 3-seed set (E). Attractor metrics (nd_hub.attractors, G 13.72) and the O-2 capacity
sweep with the frozen o2lib (trim, capacity; unchanged): bases grown, x1.5, x2; E_max none/240/150/100 x draws 0-2; cue 0.75; G 13.72 and 14.7.
Network index k (0,1,2 for seeds 63121-63123) uses O-2's name H<k+1> inside o2lib, so the seeded candidate and trim streams are O-2's.
Usage: nd_final.py <out.json> <netmorph_dir_63121> <dir_63122> <dir_63123>"""
import sys, os, json, time
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import nd_hub, o2lib
OUT, DIRS = sys.argv[1], sys.argv[2:5]
GR = {k: nd_hub.graph_from_dir(d) for k, d in enumerate(DIRS)}
BASES = [('grown', 1.0), ('a_m1.5', 1.5), ('a_m2', 2.0)]


def attr(a):
    k, b, m = a; return ('attr', k, b), nd_hub.attractors(GR[k] * m, k, 13.72)


def cap(a):
    k, b, m, emax, draw, Gn = a; h = o2lib.NETS[k]; G0 = GR[k] * m; G, rem = o2lib.trim(G0, emax, draw, h); t = time.time()
    r = o2lib.capacity(G, h, 0.75, Gn)
    r.update(k=k, base=b, emax=emax, draw=draw, G=Gn, n_removed=len(rem), frac_E_removed=float(sum(x[2] for x in rem) / G0.sum()) if G0.sum() else 0.0,
             cells_trimmed=int((G0.sum(0) > (emax or 1e9) + 1e-9).sum()), secs=time.time() - t)
    return ('cap', k, b, emax, draw, Gn), r


if __name__ == '__main__':
    t0 = time.time(); NW = int(os.environ.get('NWORK', '8'))
    A = [(k, b, m) for k in range(3) for b, m in BASES]
    C = [(k, b, m, e, d, g) for g in (13.72, 14.7) for k in range(3) for b, m in BASES for e in o2lib.EMAX for d in (o2lib.DRAWS if e else [0])]
    out = dict(dirs=DIRS, attractors={}, capacity=[])
    with Pool(NW) as P:
        for key, r in P.imap_unordered(attr, A): out['attractors']['%d|%s' % key[1:]] = r
        print('attractors done %.0f s' % (time.time() - t0), flush=True)
        for i, (key, r) in enumerate(P.imap_unordered(cap, C)):
            out['capacity'].append(r)
            if i % 20 == 0: print('cap', i + 1, '/', len(C), '%.0f s' % (time.time() - t0), flush=True)
    out['secs'] = time.time() - t0; json.dump(out, open(OUT, 'w'), indent=1, default=str); print('ALL DONE', len(out['capacity']), '%.0f s' % out['secs'])
