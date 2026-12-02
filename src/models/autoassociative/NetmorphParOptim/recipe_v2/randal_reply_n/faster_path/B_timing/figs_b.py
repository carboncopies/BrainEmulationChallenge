"""Vm figure for Randal: NES Vm traces of the same 75% cue (s77777, event at 3020 ms) under two tuned candidates.
usage: figs_b.py TAG_A TAG_B OUT.png  (tags = runs_nes raw/vm tags, same assembly)."""
import sys, os, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
tags, out = sys.argv[1:3], sys.argv[3]
fig, ax = plt.subplots(4, 2, figsize=(12, 10), sharex=True, gridspec_kw=dict(height_ratios=[1.2, 1, 1, 1]))
for col, tag in enumerate(tags):
    d = json.load(open(os.path.join(HERE, 'runs_nes', 'raw_%s.json' % tag))); z = np.load(os.path.join(HERE, 'runs_nes', 'vm_%s.npz' % tag)); t, vm = z['t'], z['vm']
    A = d['A']; sp = {int(k): np.array(v) for k, v in d['spikes'].items()}
    e = [e for e in d['events'] if e['kind'] == 'p75' and min(x for x, c in e['cues']) + 400 < t[-1]][0]; t0 = min(x for x, c in e['cues'])
    win = (t >= t0 - 20) & (t < t0 + 400); tt = t[win] - t0
    cue = e['cue']; nonc = [m for m in A if m not in cue]; ints = [i for i in range(96, 116) if len(sp.get(i, [])) and ((sp[i] >= t0) & (sp[i] < t0 + 400)).any()]
    rows = list(A) + ints
    for r, cell in enumerate(rows):
        s = sp.get(cell, np.array([])); s = s[(s >= t0 - 20) & (s < t0 + 400)] - t0
        ax[0, col].plot(s, np.full(len(s), r), '|', ms=4, color=('C3' if cell in cue else 'C0' if cell in A else 'C2'))
    ax[0, col].set_ylabel('cell (red cue, blue member,\ngreen interneuron)'); c = d['candidate']
    ax[0, col].set_title('%s  (Vth %.1f, Rm %.0f, fAHP x%.2f, sAHP %.2f nS/%.0f ms,\nGABA x%.2f decay %.1f ms)' % (tag, c['Vth'], c['Rm'], c['fahp_s'], c['sahp_g'], c['sahp_decay'], c['gaba_f'], c['gaba_decay']), fontsize=9)
    for k, (cells, lab) in enumerate(((cue[:2], 'cue members'), (nonc[:2], 'non-cue members'), (ints[:2], 'interneurons'))):
        for cell in cells: ax[k + 1, col].plot(tt, vm[cell, win], lw=0.7, label='cell %d' % cell)
        ax[k + 1, col].set_ylabel('Vm (mV)\n' + lab); ax[k + 1, col].set_ylim(-95, 35); ax[k + 1, col].legend(fontsize=7, loc='upper right')
    ax[3, col].set_xlabel('ms after cue onset (75%% cue, event at %.0f ms)' % t0)
fig.suptitle('NES Vm, assembly s77777, same 75% cue: tuned candidate that ends the event (left) vs one that still reverberates (right)', fontsize=10)
fig.tight_layout(); fig.savefig(out, dpi=120); print('wrote', out)
