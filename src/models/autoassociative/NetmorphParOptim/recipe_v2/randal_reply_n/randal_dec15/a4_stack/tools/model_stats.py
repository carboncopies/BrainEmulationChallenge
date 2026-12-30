"""Structure statistics of a saved LIFC model (file version 0 or 1), for the a4 smoke comparison (2026-12-29).
Usage: model_stats.py <model> <out.json>
Gives: header counts, delays, receptors per neurotransmitter (NT 0/1/2), compartments per neuron and in all,
cylinder radii (End1), and per neuron pair (by NES neuron name): contacts (= distinct receptor shapes, one box per
Netmorph synapse) and receptors. Pathways are named by cell-name prefix (e.g. PyrMid -> PyrOut)."""
import sys, os, json, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_file as MF

def stats(path):
    h, off, ver = MF.layout(path); fl = MF.neurons(path, h, off); c2n = MF.comp_to_neuron(fl)
    r = np.memmap(path, dtype=MF.REC, mode='r', offset=off, shape=(h['Rec'],))
    assert (np.asarray(r['ID']) == np.arange(h['Rec'])).all(), 'receptor IDs not 0..N-1: layout mismatch'
    hsize = off - (72 + 16 * h['SG'] + 40 * h['Sph'] + 64 * h['Cyl'] + 56 * h['Box'] + 32 * h['Comp'])
    cyl_off = hsize + 72 + 16 * h['SG'] + 40 * h['Sph']
    CYL = np.dtype([('pre', 'u1', (28,)), ('R0', '<f4'), ('P0', '<f4', (3,)), ('R1', '<f4'), ('P1', '<f4', (3,)), ('pad', 'u1', (4,))])
    cy = np.memmap(path, dtype=CYL, mode='r', offset=cyl_off, shape=(h['Cyl'],))
    R1 = np.asarray(cy['R1'], dtype=float); L = np.linalg.norm(np.asarray(cy['P1'], float) - np.asarray(cy['P0'], float), axis=1)
    names = [n['name'] for n in fl]; typ = lambda i: names[i].split('-')[0]
    src = np.array([c2n.get(int(c), -1) for c in r['Src']]); dst = np.array([c2n.get(int(c), -1) for c in r['Dst']])
    nt = np.asarray(r['NT']); shp = np.asarray(r['Shape'])
    pair_c = collections.defaultdict(set); pair_r = collections.Counter(); path_rec = collections.defaultdict(collections.Counter)
    for s, d, t, sh in zip(src, dst, nt, shp):
        k = '%s>%s' % (names[s], names[d]); pair_c[k].add(int(sh)); pair_r[k] += 1
        path_rec['%s>%s' % (typ(s), typ(d))][str(int(t))] += 1
    pc = {k: len(v) for k, v in pair_c.items()}; pv = np.array(list(pc.values()) or [0])
    path_contacts = collections.Counter(); path_pairs = collections.Counter()
    for k, v in pc.items():
        a, b = k.split('>'); pk = '%s>%s' % (a.split('-')[0], b.split('-')[0]); path_contacts[pk] += v; path_pairs[pk] += 1
    dl = np.asarray(r['Delay'], float)
    return dict(model=path, file_version=ver, header=h, n_neurons=len(fl),
                unmapped_receptor_ends=int((src < 0).sum() + (dst < 0).sum()),
                compartments=dict(total=int(h['Comp']), soma=sum(len(n['soma']) for n in fl), dend=sum(len(n['dend']) for n in fl), axon=sum(len(n['axon']) for n in fl)),
                cylinders=dict(n=int(h['Cyl']), radius_end1_um=dict(min=float(R1.min()), median=float(np.median(R1)), p99=float(np.percentile(R1, 99)), max=float(R1.max())),
                               length_um_total=float(L.sum())),
                receptors=dict(n=int(h['Rec']), per_NT={str(k): int(v) for k, v in zip(*np.unique(nt, return_counts=True))}),
                delays_ms=dict(min=float(dl.min()), max=float(dl.max()), values={('%.4g' % k): int(v) for k, v in zip(*np.unique(dl.round(4), return_counts=True))}),
                contacts=dict(n=int(len(np.unique(shp))), connected_pairs=len(pc), per_pair_mean=float(pv.mean()), per_pair_median=float(np.median(pv)), per_pair_max=int(pv.max())),
                pathways={k: dict(pairs=path_pairs[k], contacts=path_contacts[k], receptors_per_NT=dict(path_rec[k])) for k in sorted(path_rec)},
                per_pair_contacts=dict(sorted(pc.items())), per_pair_receptors=dict(sorted(pair_r.items())))

if __name__ == '__main__':
    s = stats(sys.argv[1]); json.dump(s, open(sys.argv[2], 'w'), indent=1)
    print(json.dumps({k: v for k, v in s.items() if not k.startswith('per_pair')}, indent=1)[:3000])
