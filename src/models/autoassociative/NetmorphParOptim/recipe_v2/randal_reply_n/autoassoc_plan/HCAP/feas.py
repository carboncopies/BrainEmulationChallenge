import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../ND')
import hcaplib as H, nd_hub
P = json.load(open('../ND/runs/pipeline.json'))['final']
for k, s in enumerate(('63121', '63122', '63123')):
    G = nd_hub.graph_from_dir(P[s][1]); np.save('G_ND%d.npy' % (k + 1), G)
    inl = G.sum(0); ind = (G > 0).sum(0); outd = (G > 0).sum(1)
    print(s, 'inload q10/50/90 %.0f/%.0f/%.0f' % tuple(np.percentile(inl, [10, 50, 90])), 'indeg q10/50/90', np.percentile(ind, [10, 50, 90]), 'outdeg 50/90', np.percentile(outd, [50, 90]), 'spp', round(np.rint(G/H.GU).sum()/(G>0).sum(), 2))
G = np.load('G_ND1.npy')
for arm, val in [('none', None), ('indeg', 12), ('load', 40)]:
    T, _ = H.transform(G, arm, val, 0, 0); t = time.time(); r = H.capacity_distinct(T, 'H1', 0.75, 13.72)
    print(arm, val, 'cap', r['capacity'], 'nsingle', r['n_single_pass'], 'attr', r['n_single_attr'], r['reasons'], 'best', r['best_single'], '%.0f s' % (time.time() - t), flush=True)
