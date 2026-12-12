"""Stand-in prediction for C6: IPSP at V, V12, Vc, V12c for a B-only flash at 40 ms, noise off, no jitter."""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.dirname(H))
import standin as S
from protocol import design, OUTPUTS
sys.path.insert(0, os.path.join(os.path.dirname(H), 'analysis')); import vm_metrics as M
D = design(); S.GABA['E'] = D['E_GABA']
tB = np.array([[40.0]])
inb, _ = S.simulate([S.rec(tB, D['GIN'], D['dIN'], 'AMPA')], 120); INB = S.to_array(inb)
res = dict(IN_B_spike_ms=inb[0])
for b in ('V', 'V12', 'Vc', 'V12c'):
    c = OUTPUTS[b][0]
    _, vm = S.simulate([S.rec(np.array([[np.nan]]), D['GE'], D['dE'], 'AMPA'), S.rec(INB, D[c['gI']], D[c['dI']], 'GABA')], 120, record_vm=True)
    t = np.arange(0, 120, 0.1)
    res[b] = M.metrics(t, vm[0], 40.0)
print(json.dumps(res, indent=1)); json.dump(res, open(os.path.join(H, 'pred', 'vm_pred.json'), 'w'), indent=1)
