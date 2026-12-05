import json, glob, numpy as np
rows = []
for fn in sorted(f for f in glob.glob('raw/bias_*.json') if 'INVALID' not in f and 'D1' not in f):
    d = json.load(open(fn)); P = np.array(d['pairs']); a, b, w0, w1, g = P.T; dw = (w1 - w0) / 40.0
    fw = a < b; bw = a > b; F = dw[fw].mean(); B = dw[bw].mean(); AI = (F - B) / (F + B) if F + B > 0 else float('nan')
    gap = np.abs(a - b); bins = [(0, 20), (20, 50), (50, 128)]
    gb = ['%s: F %.4f B %.4f' % (str(x), dw[fw & (gap >= x[0]) & (gap < x[1])].mean() if (fw & (gap >= x[0]) & (gap < x[1])).any() else float('nan'), dw[bw & (gap >= x[0]) & (gap < x[1])].mean() if (bw & (gap >= x[0]) & (gap < x[1])).any() else float('nan')) for x in bins]
    r = dict(build=d['build'], cond=d['cond'], n_fw=int(fw.sum()), n_bw=int(bw.sum()), F=round(F, 5), B=round(B, 5), AI=round(AI, 3), fracF=round(float((dw[fw] > 1e-3 / 40).mean()), 3), fracB=round(float((dw[bw] > 1e-3 / 40).mean()), 3),
             w1F=round(float(w1[fw].mean()), 3), w1B=round(float(w1[bw].mean()), 3), n_dec_set=int((w1 < w0 - 1e-6).sum()), n_dec_all=d['n_decreased_all'], outside_moved=len(d['outside_moved']),
             nonforced=len(d['nonforced_spiking']), extra_forced_spikes=int(sum(v - d['expected_per_cell'] for k, v in d['spikes_per_cell'].items() if int(k) in d['cells'] and v != d['expected_per_cell'])), bins=gb)
    rows.append(r); print(json.dumps(r))
json.dump(rows, open('bias_results.json', 'w'), indent=1)
