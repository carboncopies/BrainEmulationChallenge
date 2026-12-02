import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = json.load(open('results.json'))
C = {'quadratic': '#257de0', 'gp': '#00b894', 'knn3': '#f47230'}
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
for a, s, t in [(ax[0], 'p_PP', 'Pyr→Pyr connection probability'), (ax[1], 'spp_IP', 'Int→Pyr synapses per pair')]:
    c = d['learning_curve']['curves'][s]
    for m in ('quadratic', 'gp', 'knn3'):
        a.plot(c[m]['k'], c[m]['ratio_to_noise'], '-o', color=C[m], ms=4, label={'gp': 'Gaussian process', 'knn3': '3-nearest-neighbour', 'quadratic': 'quadratic'}[m])
    a.axhline(1.25, ls='--', color='#666'); a.axhline(1.0, ls=':', color='#999')
    a.set_ylim(0.5, 3); a.set_xlabel('growths used to fit (2 inputs: cells, dm)'); a.set_ylabel('held-out RMSE / seed-noise SD'); a.set_title(t, loc='left', fontweight='bold', fontsize=11)
    a.text(41, 1.28, 'noise-limited', fontsize=8, color='#666', ha='right'); a.spines[['top', 'right']].set_visible(False); a.grid(alpha=.3)
ax[0].legend(frameon=False, fontsize=9)
sm = d['sampling']; names = list(sm); x = np.arange(len(names))
for i, (st, col, lab) in enumerate([('random', '#f47230', 'random draws'), ('lhs', '#6a4ce2', 'Latin hypercube'), ('seqgp', '#257de0', 'sequential GP')]):
    med = [sm[n]['d_extra=0'][st]['median'] for n in names]; p90 = [sm[n]['d_extra=0'][st]['p90'] for n in names]
    ax[2].bar(x + (i - 1) * 0.27, med, 0.25, color=col, label=lab)
    ax[2].errorbar(x + (i - 1) * 0.27, med, yerr=[np.zeros(len(med)), np.array(p90) - np.array(med)], fmt='none', ecolor='#444', lw=1)
ax[2].set_xticks(x); ax[2].set_xticklabels(['T1', 'R1', 'R2', 'R3', 'R4']); ax[2].set_ylabel('growths until first hit (median; bar to p90)')
ax[2].set_title('Reaching a target region (simulated)', loc='left', fontweight='bold', fontsize=11); ax[2].legend(frameon=False, fontsize=9)
ax[2].spines[['top', 'right']].set_visible(False); ax[2].text(0, -0.2, 'budget 60; p90 = 61 means >10% of runs failed', transform=ax[2].transAxes, fontsize=8, color='#666')
fig.tight_layout(); fig.savefig('fig_learning_and_sampling.png', dpi=140)
