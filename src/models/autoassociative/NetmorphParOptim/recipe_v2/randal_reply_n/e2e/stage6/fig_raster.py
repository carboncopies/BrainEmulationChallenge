import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/e2e/stage6/'
cases = [('e4ctrl_s45679', 'patterns_e4ctrl.json', 'E4-setting control (dm 0.9, W 0.9, new seed): Pyr→Pyr p 0.245'),
         ('final_s12345', 'patterns.json', 'Pipeline final network (reach/ball-optimised, E4 D_synmax): Pyr→Pyr p 0.12')]
fig, axes = plt.subplots(2, 4, figsize=(14, 7.5), sharey='row'); TITLES = []
for row, (key, pf, title) in enumerate(cases):
    d = json.load(open(H + 'raw/raw_%s_U_PA_D.json' % key)); PY = json.load(open(H + pf))[key]['pyramidal_ids']
    sp = {int(k): np.array(v) for k, v in d['spikes'].items()}; pats = d['patterns']
    ev = [e for e in d['events'] if e['kind'] == 'p75' and e['p'] == 0][:3] + [e for e in d['events'] if e['kind'] == 'unrel'][:1]
    order = pats[0] + [c for c in PY if c not in pats[0]]; ypos = {c: i for i, c in enumerate(order)}
    for ax, e in zip(axes[row], ev):
        t0 = min(t for t, c in e['cues'])
        for c in order:
            if c in sp:
                s = sp[c][(sp[c] >= t0 - 5) & (sp[c] < t0 + 60)] - t0
                col = '#257de0' if c in e['cue'] else ('#f47230' if c in pats[0] else '#666666')
                ax.plot(s, [ypos[c]] * len(s), '|', color=col, ms=7, mew=1.6)
        ax.axhline(7.5, color='#bbbbbb', lw=0.8); ax.set_xlim(-5, 60); ax.set_ylim(len(order), -1)
        ax.set_title(('75% cue, pattern 0' if e['kind'] == 'p75' else 'unrelated cue'), fontsize=9.5, loc='left')
        ax.set_xlabel('ms after first cue spike')
    axes[row][0].set_ylabel('pyramidal cells\n(pattern 0 members on top)')
    TITLES.append(title)
h = [plt.Line2D([], [], color=c, marker='|', ls='', ms=9, mew=2, label=l) for c, l in (('#257de0', 'forced cue cell'), ('#f47230', 'pattern member (recalled)'), ('#666666', 'other pyramidal cell'))]
fig.legend(handles=h, loc='lower center', ncol=3, frameon=False); fig.subplots_adjust(left=0.08, right=0.98, top=0.9, bottom=0.12, hspace=0.55, wspace=0.12)
for r, t in enumerate(TITLES):
    y = axes[r][0].get_position().y1 + 0.045; fig.text(0.08, y, t, fontsize=11, fontweight='bold')
fig.savefig(H + 'fig_raster_stdp.png', dpi=130)
