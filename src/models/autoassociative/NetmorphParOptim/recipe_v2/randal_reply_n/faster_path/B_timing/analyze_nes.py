"""NES verification scoring (PREREGISTRATION_B.md section 5). For each runs_nes/raw_<TAG>.json: the preregistered objectives on ALL NES events
(recovery from the Vm-recorded events only), the strict post-hoc check, p50 completion, non-member spikes; side by side with the rnt prediction
for the same candidate/assembly on all events, and with the stored untuned NES baseline (partial_cue rawB_s*_LH_r1_f1). Writes nes_results.json."""
import sys, os, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import timing as T, tune
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
def score(rows):
    o = tune.objectives([(ev, m) for ev, m in rows if ev['kind'] != 'unrel']); v = tune.violations(o)
    o['p50_complete'] = float(np.mean([m['complete'] for ev, m in rows if ev['kind'] == 'p50'])) if any(ev['kind'] == 'p50' for ev, m in rows) else None
    o['unrel_nonmember'] = int(sum(m.get('nonmember_spikes', 0) for ev, m in rows if ev['kind'] == 'unrel'))
    o['nonmember_all'] = int(sum(m.get('nonmember_spikes', 0) for ev, m in rows))
    o['small_recruit_events'] = o['silent']
    passed = [k for k, x in v.items() if x == 0]
    return o, v, passed
out = []
def show(tag, o, v, passed):
    f = lambda k: ('%.1f' % o[k]) if isinstance(o.get(k), float) and o[k] == o[k] else str(o.get(k))
    print('%-22s pass %d/9 loss %6.2f | compl %s silent %s lat %s dur %s max %s spk %s burst %s isi %s lat_int %s rec %s | p50 %s nonmem %s' % (
        tag, len(passed), sum(v.values()), f('complete'), f('silent'), f('lat_pyr'), f('dur'), f('dur_max'), f('spk'), f('burst'), f('isi'), f('lat_int'), f('recovery'), f('p50_complete'), f('nonmember_all')))
for key in ('s66666', 's77777'):
    d = json.load(open(R + 'partial_cue/rawB_%s_LH_r1_f1.json' % key)); o, v, p = score(T.from_nes(d)); show('BASELINE_' + key, o, v, p)
    out.append(dict(tag='BASELINE_' + key, source='nes', o=o, v=v, passed=p))
for f in sorted(glob.glob(os.path.join(HERE, 'runs_nes', 'raw_*.json'))):
    d = json.load(open(f)); tag = d['bt_tag']; key = 's%d' % d['seed']
    vz = os.path.join(HERE, 'runs_nes', 'vm_%s.npz' % tag); vm = None
    if os.path.exists(vz): z = np.load(vz); vm = dict(t=z['t'], vm=z['vm'])
    o, v, p = score(T.from_nes(d, vm)); show(tag, o, v, p); out.append(dict(tag=tag, source='nes', key=key, cand=d['candidate'], o=o, v=v, passed=p, wall_s=d['wall_s']))
    x = np.array([d['candidate'][n] for n in tune.NAMES]); o2, v2, p2 = score(tune.simulate(key, x, which='all')); show('  rnt pred', o2, v2, p2)
    out.append(dict(tag=tag, source='rnt', key=key, o=o2, v=v2, passed=p2))
json.dump(out, open(os.path.join(HERE, 'nes_results.json'), 'w'), indent=1, default=float)
