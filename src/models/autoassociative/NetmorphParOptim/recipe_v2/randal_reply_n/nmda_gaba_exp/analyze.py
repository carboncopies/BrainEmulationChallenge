#!/usr/bin/env python3
"""raw_*.json -> events.json (one row per event) + tables.txt (per-condition tables) + scoring.txt (P0-P11). Definitions: PREREGISTRATION.md."""
import json, glob, os, sys, itertools, collections
import numpy as np
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/nmda_gaba_exp/'
GV = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/gaba_vm/'
NP = 96; N = 116; WC = 30.0

def rows_of(d):
    sp = {int(k): np.array(sorted(v)) for k, v in d['spikes'].items()}
    G = d['groups']; allmem = set(x for g in G for x in g['members'])
    def w(i, a, b): x = sp.get(i); return x[(x >= a) & (x < b)] if x is not None else np.array([])
    pyr_all = np.sort(np.concatenate([sp[i] for i in sp if i < NP])) if any(i < NP for i in sp) else np.array([])
    def npyr(a, b): return int(((pyr_all >= a) & (pyr_all < b)).sum())
    forced = collections.Counter()
    rows = []
    for e in d['events']:
        t = e['t']; gi = e['group']; g = G[gi]; nc = g['noncue']; mem = set(g['members'])
        nforced = sum(1 for tt, c in e['cues'] if t <= tt < t + 450)
        r = dict(tag=d['tag'], part=d['part'], seed=d['seed'], c=d['c'], r=d['r'], f=d['f'], kind=e['kind'], label=e['label'], group=gi, t=t, ncue=len(e['cue']))
        r['contaminated'] = npyr(t - 1500, t) > 60; r['pre_pyr'] = npyr(t - 1500, t)
        def comp(m_nc, t1, win): return all(len(w(m, t1, t1 + win)) > 0 for m in m_nc)
        def lat(m_nc, t1, win): return [round(float(w(m, t1, t1 + win)[0] - t1), 3) if len(w(m, t1, t1 + win)) else None for m in m_nc]
        r['complete30'] = comp(nc, t, WC); r['complete10'] = comp(nc, t, 10.0); r['lat'] = lat(nc, t, WC)
        r['nc_fired30'] = sum(len(w(m, t, t + WC)) > 0 for m in nc)
        r['late_member'] = int(sum(len(w(m, t + 15, t + 450)) for m in mem))
        r['nonmember_pyr'] = int(sum(len(w(i, t, t + 450)) for i in range(NP) if i not in allmem))
        r['pyr_spikes'] = npyr(t, t + 450); r['pyr_unforced'] = r['pyr_spikes'] - nforced
        r['runaway'] = (r['pyr_unforced'] if e['kind'] == 'train' else r['pyr_spikes']) > 50
        r['int_spikes'] = int(sum(len(w(i, t, t + 450)) for i in range(NP, N)))
        fi = [w(i, t, t + 450) for i in range(NP, N)]; fi = [x[0] for x in fi if len(x)]
        r['int_first'] = round(float(min(fi) - t), 3) if fi else None
        last = [x for i in range(NP) for x in w(i, t, t + 450)]; r['last_pyr'] = round(float(max(last) - t), 3) if last else None
        # cross-trigger: other memories (cells not in the cued memory)
        for win, nm in ((10.0, '10'), (WC, '30'), (450.0, '450')):
            other = set(x for j, h in enumerate(G) if j != gi for x in h['members']) - mem
            r['any_cross' + nm] = any(len(w(x, t, t + win)) for x in other)
            fx = 0
            for j, h in enumerate(G):
                if j == gi: continue
                ex = [m for m in h['noncue'] if m not in mem]
                if ex and all(len(w(m, t, t + win)) for m in ex): fx += 1
            r['full_cross' + nm] = fx
        if e['kind'] == 'pair':
            b = e['second']; t2 = t + e['delta']; nc2 = G[b]['noncue']
            r.update(second=b, delta=e['delta'], second_complete30=comp(nc2, t2, WC), second_complete10=comp(nc2, t2, 10.0), second_lat=lat(nc2, t2, WC),
                     second_prefire=int(sum(len(w(m, t, t2)) for m in nc2)))
        if e['kind'] == 'train':
            I = e['interval']; ks = []; ct = []
            for j in range(5):
                tk = t + j * I; ok = comp(nc, tk, min(I, WC)); ks.append(bool(ok))
                if ok: ct.append(float(max(w(m, tk, tk + min(I, WC))[0] for m in nc)))
            r.update(interval=I, train_complete=ks, n_train_complete=int(sum(ks)), train_intervals=[round(b_ - a_, 3) for a_, b_ in zip(ct, ct[1:])])
        rows.append(r)
    # discard validity needs the solo of the second memory in the same sim
    solo = {r['group']: r for r in rows if r['kind'] == 'solo'}
    for r in rows:
        if r['kind'] == 'pair':
            s = solo.get(r['second'])
            r['valid'] = (not r['contaminated']) and r['complete30'] and s is not None and (not s['contaminated']) and s['complete30']
            r['discard'] = bool(r['valid'] and not r['second_complete30'])
    return rows

def main():
    rows = []; prog = {}
    for f in sorted(glob.glob(HERE + 'raw_*.json')):
        d = json.load(open(f)); rows += rows_of(d); prog[d['tag']] = dict(program=d.get('program'), wall_s=d.get('wall_s'))
    json.dump(rows, open(HERE + 'events.json', 'w'), default=float)
    json.dump(prog, open(HERE + 'programs.json', 'w'), default=float, indent=0)
    print(len(rows), 'event rows from', len(prog), 'runs')
if __name__ == '__main__': main()
