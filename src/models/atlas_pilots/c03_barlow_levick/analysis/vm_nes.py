"""C6 from the NES Vm sim: IPSP metrics per output build for the 10 B-only trials (no noise, no jitter)."""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vm_metrics as M
d = sys.argv[1]; R = json.load(open(d + '/vm.json')); T = json.load(open(d + '/trials.json'))['trials']
t = np.array(R['t_ms']); out = {}
btr = sorted({(x['id'], x['t_on_ms'], x['meta']['B']) for x in T if x['condition'] == 'B'})
for cell in ('V_c0', 'V12_c0', 'Vc_c0', 'V12c_c0', 'Vh_c0', 'E0_c0'):
    vm = np.array(R['vm'][cell]); per = []
    for _, t0, tb in btr:
        m = (t >= t0) & (t < t0 + 120); per.append(M.metrics(t[m], vm[m], t0 + tb))
    out[cell] = M.summarise(per)
out['n_samples'] = len(t)
s = json.dumps(out, indent=1); print(s); open(sys.argv[2], 'w').write(s)
