"""Per-(build, trial) spike-count agreement between an NES run and the stand-in on identical inputs (c03: keys are cell names).
usage: compare_standin.py NES_DIR PRED_DIR SEED [NTRIALS]"""
import sys, json, collections
nes_dir, pred_dir, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
tr = json.load(open(nes_dir + '/trials.json'))['trials']; sp = json.load(open(nes_dir + '/spikes.json'))
ps = json.load(open('%s/spikes_s%d.json' % (pred_dir, seed)))
W = (15.0, 105.0); agree = tot = 0; dis = collections.Counter(); lat = []; inlat = []
cnt = lambda S, cells, t0: sum(1 for c in cells for x in S.get(c, []) if t0 + W[0] <= x < t0 + W[1])
for t in tr:
    t0 = t['t_on_ms']; cn, cp = cnt(sp, t['readout'], t0), cnt(ps, t['readout'], t0)
    tot += 1; agree += cn == cp
    if cn != cp: dis[(t['arm'], t['condition'], cn, cp)] += 1
    if t['arm'] == 'V' and cn and cp:
        f = lambda S: min(x for x in S['V_c0'] if t0 + W[0] <= x < t0 + W[1]); lat.append(f(sp) - f(ps))
for k in ('IN_B', 'IN_C'):
    a, b = sp.get(k, []), [x for x in ps.get(k, []) if x < max([t['t_on_ms'] for t in tr]) + 120]
    inlat.append('%s NES %d spikes, stand-in %d' % (k, len(a), len(b)))
print('agreement %d/%d = %.3f' % (agree, tot, agree / tot))
print('first-spike time NES - standin (V):', ['%.2f' % x for x in lat[:12]])
print('; '.join(inlat))
for k, v in dis.most_common(15): print('  disagree', k, 'x', v)
