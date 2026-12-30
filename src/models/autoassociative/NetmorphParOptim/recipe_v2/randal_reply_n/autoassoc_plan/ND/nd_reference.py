"""ND feasibility / reference (PREREG_ND.md §6): nd_hub metrics on H1-H3 (old stack, the O-2 graphs) and R1's Hp1-Hp3 (same seeds, D_IP 0.40).
Writes reference_hub.json. Hp1-3 Pyr->Pyr graphs come from the R1 Netmorph folders (R1_RESULTS.md)."""
import json, sys, os, numpy as np
from multiprocessing import Pool
import nd_hub, dlib
HP = {'Hp1': '750b036e-16fa-44ef-88be-2930f30baa63', 'Hp2': '653306c6-2156-4595-8355-6fb72f829829', 'Hp3': '6699edaf-e9f6-489e-97a8-4eadd77b9b54'}
def job(a):
    name, idx = a
    d = dlib.netdir('H%d' % (idx + 1)) if name.startswith('H') and not name.startswith('Hp') else '/var/lib/BrainGenix/NES/Admonishing/NetmorphOutput/' + HP[name]
    G = nd_hub.graph_from_dir(d)
    if name[1] != 'p': assert np.allclose(G, np.load(nd_hub.RN + '/engram_j/G_%s.npy' % name))   # same as the O-2 graph
    return name, dict(dir=d, **nd_hub.all_metrics(G, idx, d))
if __name__ == '__main__':
    jobs = [('H1', 0), ('H2', 1), ('H3', 2), ('Hp1', 0), ('Hp2', 1), ('Hp3', 2)]
    with Pool(6) as P: R = dict(P.map(job, jobs))
    json.dump(R, open('reference_hub.json', 'w'), indent=1)
    for k, v in R.items(): print(k, json.dumps(v['load']), json.dumps(v['spatial']), json.dumps(v['attractors']))
