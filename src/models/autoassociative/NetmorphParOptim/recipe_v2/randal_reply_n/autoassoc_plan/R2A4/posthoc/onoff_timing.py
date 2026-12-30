"""POSTHOC (R2A4 and R2): why part A GABA on = off. Pairs each part A trial between the on and off arms (same plan, same trial order),
and reports target first-spike latency, interneuron spikes before the target's first spike, and spike totals. Usage: onoff_timing.py <R2 or R2A4 dir>"""
import sys, os, json, glob, numpy as np
D = sys.argv[1]; W = 30.0
plan = json.load(open(os.path.join(D, 'plan', 'plan_A_Hp1.json'))); ints = set(plan['ints']); pyr = set(plan['pyr'])
def trials(arm):
    out = {}
    for f in sorted(glob.glob(os.path.join(D, 'specs', 'main_A_Hp1_%s_c*.json' % arm))):
        s = json.load(open(f)); r = json.load(open(s['out'])); sp = {int(c): np.asarray(v) for c, v in r['spikes'].items()}
        T = {e['idx']: e for e in plan['trials']}
        for idx, t0 in zip(s['trials'], s['onsets']):
            e = T[idx]; win = {c: v[(v >= t0) & (v < t0 + W)] - t0 for c, v in sp.items()}; win = {c: v for c, v in win.items() if len(v)}
            tg = e['target']; lat = float(win[tg].min()) if tg in win else None
            cue = set(e['cue']); ispk = sorted(float(x) for c in win if c in ints for x in win[c])
            out[idx] = dict(kind=e['kind'], level=e['level'], target=tg, lat=lat, int_spikes=len(ispk), int_first=(ispk[0] if ispk else None),
                            int_before=(sum(1 for x in ispk if lat is not None and x < lat)), total=sum(len(v) for v in win.values()),
                            noncue_pyr=sum(len(v) for c, v in win.items() if c in pyr and c not in cue))
    return out
on, off = trials('on'), trials('off'); assert set(on) == set(off)
cue = [i for i in on if on[i]['kind'] == 'cue']; fired_on = [i for i in cue if on[i]['lat'] is not None]; fired_off = [i for i in cue if off[i]['lat'] is not None]
both = [i for i in cue if on[i]['lat'] is not None and off[i]['lat'] is not None]
dl = [abs(on[i]['lat'] - off[i]['lat']) for i in both]
lat = [on[i]['lat'] for i in both]; ifirst = [on[i]['int_first'] - on[i]['lat'] for i in both if on[i]['int_first'] is not None]
O = dict(dir=D, n_cue_trials=len(cue), fired_on=len(fired_on), fired_off=len(fired_off), fired_differ=len(set(fired_on) ^ set(fired_off)), paired_fired=len(both),
         latency_diff_max_ms=max(dl), latency_median_ms=float(np.median(lat)), latency_range_ms=[min(lat), max(lat)],
         trials_with_int_spike_before_target=sum(1 for i in both if on[i]['int_before'] > 0),
         int_spikes_per_trial_on=float(np.mean([on[i]['int_spikes'] for i in cue])), int_spikes_per_trial_off=float(np.mean([off[i]['int_spikes'] for i in cue])),
         trials_with_any_int_spike_on=sum(1 for i in cue if on[i]['int_spikes']),
         first_int_spike_minus_target_ms=(dict(n=len(ifirst), min=min(ifirst), median=float(np.median(ifirst))) if ifirst else None),
         total_spikes_on=sum(on[i]['total'] for i in cue), total_spikes_off=sum(off[i]['total'] for i in cue),
         noncue_pyr_on=sum(on[i]['noncue_pyr'] for i in cue), noncue_pyr_off=sum(off[i]['noncue_pyr'] for i in cue))
print(json.dumps(O, indent=1)); json.dump(O, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'onoff_timing_%s.json' % os.path.basename(D.rstrip('/'))), 'w'), indent=1)
