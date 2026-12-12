"""Per-(build, trial) spike-count agreement between an NES run and the stand-in on identical inputs."""
import sys, json, collections
nes_dir, pred_dir, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
tr = json.load(open(nes_dir + '/trials.json'))['trials']; sp = json.load(open(nes_dir + '/spikes.json'))
ps = json.load(open('%s/spikes_s%d.json' % (pred_dir, seed)))
W = (15.0, 105.0); agree = tot = 0; dis = collections.Counter(); lat = []
for t in tr:
    t0 = t['t_on_ms']
    cn = sum(1 for c in t['readout'] for x in sp.get(c, []) if t0 + W[0] <= x < t0 + W[1])
    cp = sum(1 for x in ps[t['arm']] if t0 + W[0] <= x < t0 + W[1])
    tot += 1; agree += cn == cp
    if cn != cp: dis[(t['arm'], t['condition'], cn, cp)] += 1
    if t['arm'] == 'R' and cn and cp:
        a = min(x for c in t['readout'] for x in sp[c] if t0 + W[0] <= x < t0 + W[1]); b = min(x for x in ps['R'] if t0 + W[0] <= x < t0 + W[1]); lat.append(a - b)
print('agreement %d/%d = %.3f' % (agree, tot, agree / tot))
print('first-spike time NES - standin (R):', ['%.2f' % x for x in lat[:12]])
for k, v in dis.most_common(15): print('  disagree', k, 'x', v)
