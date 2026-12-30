"""R2 planner (PREREG_R2.md). Usage:
  r2_plan.py pilot  -> specs/pilot_*.json  (part A pilot: 20 trials; part B pilot: 3 cues, GABA off and on)
  r2_plan.py main   -> reads runs/pilot_*.json, applies DYN-04 spacing, writes specs/main_*.json and plan/spacing.json
Choices the prereg leaves open (logged in DEVIATIONS R2-1): part A pilot = first 20 trials at >= 30 nS in H′1's random order, GABA off, 3 s apart;
part B pilot = first 3 cues, 20 s apart, GABA off and on; H′2/H′3 use H′1's part A spacing; part B cue size = ceil(0.75 x 30) = 23;
'every other Pyr->Pyr pair at weight 0' (part A) is applied network-wide, as written."""
import sys, os, json, math, hashlib, numpy as np
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # python -I drops the script dir
from r2lib import H, nets, structure, cue_lin, rs_of, merge_forced, s_max_of, fatigue_replay
mode = sys.argv[1]; SP = os.path.join(H, 'specs'); PL = os.path.join(H, 'plan'); RU = os.path.join(H, 'runs')
for d in (SP, PL, RU): os.makedirs(d, exist_ok=True)
T0 = 20.0; CHUNK = 60; NT_TGT = 8; ELIG = 40.0; POOLMIN = 40.0; REPS = 4; NBLANK = 24; K = 30; NCUE_B = 20; CUE_B = int(math.ceil(0.75 * K))
LEV_FULL = [5.0 + 2.5 * i for i in range(15)]; LEV_3 = [15.0, 20.0, 25.0]
NETS = nets()

def plan_A(net, levels, blanks):
    st = structure(NETS[net]['model_w1'], NETS[net]['netmorph_dir']); P = set(st['pyr']); g = {}
    for (p, q), G in st['ampa'].items():
        if p in P and q in P and p != q and G > 0: g.setdefault(q, {})[p] = G
    elig = sorted(q for q in st['pyr'] if sum(g.get(q, {}).values()) >= ELIG)
    tg = sorted(int(x) for x in rs_of('r2-targets-%s' % net).choice(elig, size=NT_TGT, replace=False))
    pools = {}
    for t in tg:
        pre = sorted(g[t]); r = rs_of('r2-pool-%s-%d' % (net, t)); order = [pre[i] for i in r.permutation(len(pre))]; pool = []; s = 0.0
        for p in order:
            pool.append(p); s += g[t][p]
            if s >= POOLMIN: break
        pools[t] = pool
    trials = []; fails = []
    for t in tg:
        for li, L in enumerate(levels):
            for rep in range(REPS):
                r = rs_of('r2-%s-%d-%d-%d' % (net, t, li, rep)); got = None
                for _ in range(200):
                    perm = [pools[t][i] for i in r.permutation(len(pools[t]))]; cue = []; s = 0.0
                    for p in perm:
                        if s + g[t][p] <= L + 1.25: cue.append(p); s += g[t][p]
                        if s >= L - 1.25: break
                    if L - 1.25 <= s <= L + 1.25: got = (sorted(cue), s); break
                if got is None: fails.append([t, L, rep]); continue
                trials.append(dict(kind='cue', target=t, level=L, rep=rep, cue=got[0], sumG=round(got[1], 4), n_cue=len(got[0])))
    for i in range(blanks): trials.append(dict(kind='blank', target=-1, level=0.0, rep=i, cue=[], sumG=0.0, n_cue=0))
    order = rs_of('r2-order-%s' % net).permutation(len(trials)); trials = [trials[i] for i in order]
    for i, e in enumerate(trials): e['idx'] = i
    ampa = [[p, q, (G if (q in pools and p in pools[q]) else 0.0)] for (p, q), G in st['ampa'].items() if p in P and q in P and p != q]
    nmda = [[p, q, 0.0] for (p, q) in st['nmda'] if q in pools]
    gaba0 = [[p, q, 0.0] for (p, q) in st['gaba']]
    plan = dict(net=net, model=NETS[net]['model_name'], levels=levels, eligible=elig, targets=tg, pools={str(k): v for k, v in pools.items()},
                pool_sumG={str(t): round(sum(g[t][p] for p in pools[t]), 3) for t in tg}, target_maxG={str(t): round(sum(g[t].values()), 3) for t in tg},
                draw_failures=fails, trials=trials, n_pyr=len(st['pyr']), n_int=len(st['ints']), pyr=st['pyr'], ints=st['ints'])
    plan['hash'] = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()[:16]
    return plan, dict(AMPA=ampa, NMDA=nmda), gaba0

def plan_B(net='Hp1'):
    st = structure(NETS[net]['model_w1'], NETS[net]['netmorph_dir']); pyr = st['pyr']; ix = {c: i for i, c in enumerate(pyr)}; n = len(pyr)
    G = np.zeros((n, n))
    for (p, q), g in st['ampa'].items():
        if p in ix and q in ix and p != q: G[ix[p], ix[q]] = g          # G[pre, post]
    deg = (G > 0).sum(0) + (G > 0).sum(1); s = int(np.argsort(-deg, kind='stable')[0]); S = [s]
    while len(S) < K:   # engram_j cluster_seed: add the cell with the largest summed conductance to and from the set
        link = G[S, :].sum(0) + G[:, S].sum(1); link[S] = -1; S.append(int(np.argmax(link)))
    members = sorted(pyr[i] for i in S); M = set(members)
    cues = [sorted(int(members[i]) for i in rs_of('r2b-cue-%d' % k).choice(K, size=CUE_B, replace=False)) for k in range(NCUE_B)]
    ampa = [[p, q, G_] for (p, q), G_ in st['ampa'].items() if p in M and q in M and p != q]
    gaba0 = [[p, q, 0.0] for (p, q) in st['gaba']]
    plan = dict(net=net, model=NETS[net]['model_name'], seed_cell=int(pyr[s]), seed_degree=int(deg[s]), members=members, K=K, cue_size=CUE_B, cues=cues,
                n_set_pairs=len(ampa), set_sumG=round(sum(x[2] for x in ampa), 3), pyr=pyr, ints=st['ints'])
    plan['hash'] = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()[:16]
    return plan, dict(AMPA=ampa), gaba0

def spec(name, plan, setd, gaba0, gaba, trials_cues, spacing_ms):
    s = {k: v for k, v in setd.items()}
    if gaba == 'off': s['GABA'] = gaba0
    onsets = [T0 + k * spacing_ms for k in range(len(trials_cues))]
    ap = [[t, c] for t0, cue in zip(onsets, trials_cues) for t, c in cue_lin(t0, cue)]
    return dict(name=name, model=plan['model'], gaba=gaba, set=s, ap=ap, onsets=onsets, spacing_ms=spacing_ms, run_ms=T0 + len(trials_cues) * spacing_ms, out=os.path.join(RU, name + '.json'))

def dump(o, p): json.dump(o, open(p, 'w'), separators=(',', ':'))

if mode == 'pilot':
    A, setA, g0A = plan_A('Hp1', LEV_FULL, NBLANK); dump(A, os.path.join(PL, 'plan_A_Hp1.json'))
    pil = [e for e in A['trials'] if e['kind'] == 'cue' and e['level'] >= 30.0][:20]
    s = spec('pilot_A_Hp1_off', A, setA, g0A, 'off', [e['cue'] for e in pil], 3000.0); s['trials'] = [e['idx'] for e in pil]; dump(s, os.path.join(SP, s['name'] + '.json'))
    B, setB, g0B = plan_B(); dump(B, os.path.join(PL, 'plan_B_Hp1.json'))
    for gb in ('off', 'on'):
        s = spec('pilot_B_Hp1_' + gb, B, setB, g0B, gb, B['cues'][:3], 20000.0); dump(s, os.path.join(SP, s['name'] + '.json'))
    print('plan A', A['hash'], 'targets', A['targets'], 'eligible', len(A['eligible']), 'trials', len(A['trials']), 'draw failures', len(A['draw_failures']))
    print('plan B', B['hash'], 'seed', B['seed_cell'], 'members', B['members'], 'set pairs', B['n_set_pairs'], 'sumG', B['set_sumG'])

elif mode == 'main':
    def smax(name):
        R = json.load(open(os.path.join(RU, name + '.json'))); S = json.load(open(os.path.join(SP, name + '.json')))
        sp = merge_forced(R['spikes'], S['ap']); return s_max_of(sp, S['onsets'], S['spacing_ms']), fatigue_replay(sp), R.get('run_s'), S['run_ms']
    sa = smax('pilot_A_Hp1_off'); sb = [smax('pilot_B_Hp1_' + g) for g in ('off', 'on')]
    rule = lambda s: max(3000.0, math.ceil(s * 1000.0 / 500.0) * 500.0)
    spA = rule(sa[0]); spB = rule(max(x[0] for x in sb))
    SPC = dict(rule='ITI = max(3 s, s_max x 1 s), rounded up to 0.5 s (DYN-04)', A=dict(s_max=sa[0], fatigue_max=sa[1], run_s=sa[2], sim_ms=sa[3], spacing_ms=spA),
               B=dict(s_max_off=sb[0][0], s_max_on=sb[1][0], fatigue_max_off=sb[0][1], fatigue_max_on=sb[1][1], run_s=[x[2] for x in sb], spacing_ms=spB))
    dump(SPC, os.path.join(PL, 'spacing.json')); print('spacing', json.dumps(SPC))
    if spB > 30000.0 or spA > 30000.0: print('STOP: spacing above 30 s; review before main'); sys.exit(4)
    A, setA, g0A = plan_A('Hp1', LEV_FULL, NBLANK); assert A['hash'] == json.load(open(os.path.join(PL, 'plan_A_Hp1.json')))['hash']
    jobs = []
    for gb in ('on', 'off'):
        for k in range(0, len(A['trials']), CHUNK):
            ch = A['trials'][k:k + CHUNK]; s = spec('A_Hp1_%s_c%02d' % (gb, k // CHUNK), A, setA, g0A, gb, [e['cue'] for e in ch], spA); s['trials'] = [e['idx'] for e in ch]; s['chunk'] = k // CHUNK; jobs.append(s)
    for net in ('Hp2', 'Hp3'):
        P, setP, g0P = plan_A(net, LEV_3, 0); dump(P, os.path.join(PL, 'plan_A_%s.json' % net))
        for k in range(0, len(P['trials']), CHUNK):
            ch = P['trials'][k:k + CHUNK]; s = spec('A_%s_on_c%02d' % (net, k // CHUNK), P, setP, g0P, 'on', [e['cue'] for e in ch], spA); s['trials'] = [e['idx'] for e in ch]; s['chunk'] = k // CHUNK; jobs.append(s)
        print('plan', net, P['hash'], 'targets', P['targets'], 'eligible', len(P['eligible']), 'trials', len(P['trials']), 'draw failures', len(P['draw_failures']))
    B, setB, g0B = plan_B()
    for gb in ('on', 'off'): jobs.append(spec('B_Hp1_' + gb, B, setB, g0B, gb, B['cues'], spB))
    jobs.sort(key=lambda s: -s['run_ms'])   # longest first
    for s in jobs: dump(s, os.path.join(SP, 'main_' + s['name'] + '.json'))
    open(os.path.join(SP, 'main_list.txt'), 'w').write('\n'.join(os.path.join(SP, 'main_' + s['name'] + '.json') for s in jobs) + '\n')
    print('main jobs', len(jobs), 'total sim s', round(sum(s['run_ms'] for s in jobs) / 1000))
