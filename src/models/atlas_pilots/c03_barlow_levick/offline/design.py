"""Stand-in prediction of the full c03 protocol (3 seeds), same trials and noise as run_nes.py.
Writes offline/pred/{trials,spikes}_s{seed}.json in the run_nes.py format."""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.dirname(H))
import standin as S
from protocol import make_trials, OUTPUTS, INTERNEURONS, ARMS, TRIAL_MS, NOISE, all_noise, cond_name, design
D = design(); S.GABA['E'] = D['E_GABA']
out = os.path.join(H, 'pred'); os.makedirs(out, exist_ok=True)
seeds = [int(x) for x in sys.argv[1:]] or [1, 2, 3]
for seed in seeds:
    tr = make_trials(seed); n = len(tr)
    arm = {a: np.array([t['t' + a] for t in tr])[:, None] for a in ARMS}
    NZ = all_noise(seed, n)
    INS = {}
    for name, a in INTERNEURONS.items():
        spk, _ = S.simulate([S.rec(arm[a], D['GIN'], D['dIN'], 'AMPA')], TRIAL_MS); INS[name] = spk
    cells = {}
    for b, cl in OUTPUTS.items():
        for ci, c in enumerate(cl):
            ins = [S.rec(arm[c['E']], D['GE'], D['dE'], 'AMPA')]
            if c['I']: ins.append(S.rec(S.to_array(INS[c['I']]), D[c['gI']], D[c['dI']], 'GABA'))
            ins += [S.rec(z, NOISE['g_nS'], NOISE['delay_ms'], 'AMPA') for z in NZ[(b, ci)]]
            spk, _ = S.simulate(ins, TRIAL_MS); cells['%s_c%d' % (b, ci)] = spk
            print('seed', seed, b, ci, flush=True)
    allc = dict(cells); allc.update(INS)
    spikes = {k: [i * TRIAL_MS + x for i, s in enumerate(v) for x in s] for k, v in allc.items()}
    tj = [dict(id=i, t_on_ms=i * TRIAL_MS, arm=b, condition=cond_name(tr[i]), expected=None,
               readout=['%s_c%d' % (b, ci) for ci in range(len(OUTPUTS[b]))], meta={a: tr[i]['t' + a] for a in ARMS})
          for i in range(n) for b in OUTPUTS]
    json.dump(dict(trials=tj), open(os.path.join(out, 'trials_s%d.json' % seed), 'w'))
    json.dump(spikes, open(os.path.join(out, 'spikes_s%d.json' % seed), 'w'))
print('done')
