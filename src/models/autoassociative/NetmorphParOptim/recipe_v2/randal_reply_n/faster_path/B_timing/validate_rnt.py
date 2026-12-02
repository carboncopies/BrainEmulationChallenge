"""Inner-loop fidelity: rnt vs the stored NES runs of the manual timing history (neuron_reset_ahp LH runs + partial_cue LH baselines).
For each run: same assembly, same cue sets, same neuron arm (reset / sAHP), NMDA r, GABA factor f. rnt simulates each event from rest (NES events are
3 s apart and carry history). Writes validate_rnt.json. Usage: python validate_rnt.py [dt]"""
import sys, json, glob, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rnt, timing as T
R = rnt.R; dt = float(sys.argv[1]) if len(sys.argv) > 1 else 0.1; MODE = sys.argv[2] if len(sys.argv) > 2 else 'sim2'
ARMS = {'N0': {}, 'R': dict(reset='FIX'), 'S2': dict(sahp=(30., 1000., 2., 4.)), 'RS2': dict(reset='FIX', sahp=(30., 1000., 2., 4.)),
        'RS3': dict(reset='FIX', sahp=(30., 1500., 3., 6.))}
runs = sorted(glob.glob(R + 'neuron_reset_ahp/raw_LH_s*_r*_f*.json')) + sorted(glob.glob(R + 'partial_cue/rawB_s*_LH_r*_f*.json'))
out = []
for f in runs:
    d = json.load(open(f)); key = 's%d' % d['seed']; arm = d.get('neuron_arm', 'N0'); r, fg = float(d['r']), float(d['f'])
    b = rnt.build(key, f_gaba=fg, r=r); assert list(b['A']) == list(d['A'])
    a = ARMS[arm]; cv = rnt.cellvec(17, 20, pyr=dict(sahp=a['sahp']) if 'sahp' in a else None)
    idx = {c: i for i, c in enumerate(d['A'])}; cl, meta = [], []
    for e in d['events']:
        if e['kind'] == 'unrel': continue
        t0 = min(t for t, c in e['cues']); cl.append([(t - t0 + 5.0, idx[c]) for t, c in e['cues']]); meta.append(dict(kind=e['kind'], cue=[idx[c] for c in e['cue']], t=5.0))
    ras, _ = (rnt.sim2(b, cl, cv, T=455., dt=dt, reset='TOVM' if a.get('reset') is None else 'FIX') if MODE == 'sim2' else rnt.sim(b['XA'], b['XN'], b['XG'], cl, cv, T=455., dt=dt, reset='TOVM' if a.get('reset') is None else 'FIX'))
    mr = T.from_rnt(ras, meta, dt=dt); mn = [m for m in T.from_nes(d) if m[0]['kind'] != 'unrel']
    rows = []
    for (ev, x), (_, y) in zip(mr, mn):
        rows.append(dict(kind=ev['kind'], nes_complete=y['complete'], rnt_complete=x['complete'], nes_recruit=y['recruit_frac'] > 0, rnt_recruit=x['recruit_frac'] > 0,
                         nes_last=y['last_member'], rnt_last=x['last_member'], nes_spk=y['spk_per_member'], rnt_spk=x['spk_per_member'],
                         nes_lat=y['lat_pyr_med'], rnt_lat=x['lat_pyr_med'], nes_latint=y['lat_int_rel'], rnt_latint=x['lat_int_rel'], nes_nint=y['n_int_fired'], rnt_nint=x['n_int_fired']))
    tag = os.path.basename(f); out.append(dict(run=tag, arm=arm, r=r, f=fg, rows=rows))
    agree = np.mean([(q['nes_recruit'] == q['rnt_recruit']) and (q['nes_complete'] == q['rnt_complete']) for q in rows])
    act = [q for q in rows if q['nes_recruit'] and q['rnt_recruit']]
    stop = np.mean([((q['nes_last'] or 0) < 100) == ((q['rnt_last'] or 0) < 100) for q in act]) if act else float('nan')
    med = lambda k: round(float(np.nanmedian([q[k] if q[k] is not None else np.nan for q in act])), 1) if act else None
    print('%-36s cat-agree %.2f stop100-agree %.2f | last nes %s rnt %s | spk nes %s rnt %s | lat nes %s rnt %s | int-lat nes %s rnt %s' % (
        tag, agree, stop, med('nes_last'), med('rnt_last'), med('nes_spk'), med('rnt_spk'), med('nes_lat'), med('rnt_lat'), med('nes_latint'), med('rnt_latint')), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validate_rnt_%s.json' % MODE), 'w'), default=lambda o: None if o != o else float(o))
