#!/usr/bin/env python3
"""inhib_c NES runner (PREREGISTRATION.md). One simulation per process, deleted in finally.
usage: ic_run.py SEED NAME PORT        NAME = key of designs.json (parameters a, b, interneuron subset, GABA on/off)
Path: std_nes/c_cap/c_run.py + partial_cue/run_pl.py (copied, not edited) with
  * member block = c_cap flat design F(T4, c) (members of s77777 minus hub cell 3), non-member background as c_run (cap-lowered);
  * NO STD (Simulation/SetSTD is never sent; the std build is !268 + line-379 fix with STD off, bit-identical to it);
  * Pyr->Int AMPA (members -> selected interneurons) = min(a*G, 6.86) nS per pair, per-interneuron total input <= 49.5 nS (non-member input stays as built);
  * Int->Pyr GABA (selected interneurons -> all pyramids) = min(b*G, 6.86) nS per pair, per-pyramid total GABA input <= 49.5 nS; every other GABA pair
    (non-selected interneurons, Int->Int) = f0*0.2*G with f0 = 1 (as built) -- in the ABLATION every GABA pair is set to weight 0;
  * cues: new key M2025b- (as c_cap) + 2 blank events (no cue spikes), 9,000 ms spacing, r 1.0 NMDA on member pairs (as c_cap).
Writes runs/<NAME>_s<seed>/rawI_<NAME>_s<seed>.json."""
import sys, os, json, time, zlib, numpy as np
H = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE = H + 'inhib_c/'
sys.path.insert(0, HERE); sys.path.insert(0, H + 'std_nes/c_cap'); sys.path.insert(0, H + 'nmda_gaba_exp'); sys.path.insert(0, H + 'fresh_learn'); sys.path.insert(0, H + 'partial_cue')
import design_c as DC
import run_exp as X, fllib as FL      # run_exp puts the receptor-strength client first on sys.path
import run_pl as M
O, NES, L = X.O, X.NES, X.L
sys.path.insert(0, H + 'std_nes'); import std_run as SR; SR.add_route()   # client route-set checksum only; Simulation/SetSTD is NEVER sent (STD stays off)
NP = 96; N = 116; CAP = 6.86; INCAP = 49.5; SPACING = 9000.0; CUEKEY = 'M2026i-'; DROP = {66666: (), 77777: (0,)}
DES = json.load(open(HERE + 'designs.json'))

def blank_events(orig, cuekey):
    def mk(A, k):
        ev, run_ms = orig(A, cuekey + k)
        # insert 2 blank events at fixed positions (no cue): after event 5 and after event 17 in the shuffled order; retime everything
        ev = list(ev)
        for pos in (17, 5):
            ev.insert(pos, dict(kind='blank', cue=[], cues=[]))
        for i, e in enumerate(ev): e['t'] = M.T0 + i * M.SP; e['cues'] = M.cue_times_lin(e['t'], e['cue']) if e['cue'] else []; e['label'] = '%s %d' % (e['kind'], i)
        return ev, M.T0 + len(ev) * M.SP
    return mk

def inh_tables(c0, members, ints, a, b, gaba_on, b_nm=None, gcap_total=False, int_floor=False):
    """per-pair programmed nS from the LIVE connectome c0 ({type: {(pre,post): (w, g)}}; 1 AMPA, 2 GABA, 3 NMDA).
    returns (ampa_pairs [(pre,post,cond,g)], gaba_sel [(pre,post,nS)], report)."""
    ampa = []; rep = {}
    ints = [NP + i for i in ints]
    # Pyr->Int AMPA: members -> selected ints = min(a*G, 6.86); non-member -> int stays as built (0.2 G); per-int total <= 49.5
    nonmem_in = {j: sum(0.2 * g for (p, q), (w, g) in c0[1].items() if q == j and p not in members and p < NP) for j in ints}
    for j in ints:
        mp = [(p, min(a * g, CAP), g) for (p, q), (w, g) in c0[1].items() if q == j and p in members]
        tot = sum(x[1] for x in mp); room = max(INCAP - nonmem_in[j], 0.0); nm_used = nonmem_in[j]
        if int_floor and tot > room:   # D2: lower the non-member -> interneuron background toward 0.1 G (the same box floor as pyramids) before scaling the member drive
            nmp = [(p, g) for (p, q), (w, g) in c0[1].items() if q == j and p not in members and p < NP]
            fl_sum = sum(0.1 * g for p, g in nmp); target = max(fl_sum, INCAP - tot)
            lo_, hi_ = 0.0, 0.2
            for _ in range(60):
                m_ = (lo_ + hi_) / 2; sm = sum(max(0.1 * g, m_ * g) for p, g in nmp); lo_, hi_ = (m_, hi_) if sm <= target else (lo_, m_)
            for p, g in nmp: ampa.append((p, j, round(max(0.1 * g, lo_ * g), 6), g))
            nm_used = sum(max(0.1 * g, lo_ * g) for p, g in nmp); room = max(INCAP - nm_used, 0.0)
        f = min(1.0, room / tot) if tot > 0 else 1.0
        for p, cond, g in mp: ampa.append((p, j, round(cond * f, 6), g))
        rep['int%d' % j] = dict(member_in_nS=round(tot * f, 2), nonmember_in_nS=round(nm_used, 2), nonmember_default_nS=round(nonmem_in[j], 2), scaled=round(f, 4), n_member_pairs=len(mp))
    # Int->Pyr GABA: selected ints -> every pyramid
    gaba = {}
    for (p, q), (w, g) in c0[2].items():
        if p in ints and q < NP: gaba[(p, q)] = min(b * g, CAP)
    for q in range(NP):
        s = sum(v for (p, qq), v in gaba.items() if qq == q)
        if s > INCAP:
            for k in [k for k in gaba if k[1] == q]: gaba[k] *= INCAP / s
    if b_nm:   # DEVIATIONS D1: every interneuron -> every NON-member pyramid at min(b_nm*G, 6.86) (members keep the design above)
        for (p, q), (w, g) in c0[2].items():
            if q < NP and q not in members: gaba[(p, q)] = min(b_nm * g, CAP)
        for q in range(NP):
            if q in members: continue
            s_ = sum(v for (p, qq), v in gaba.items() if qq == q)
            if s_ > INCAP:
                for k in [k for k in gaba if k[1] == q]: gaba[k] *= INCAP / s_
    gsel = []
    for (p, q), (w, g) in c0[2].items():
        if not gaba_on: v = 0.0
        elif (p, q) in gaba: v = gaba[(p, q)]
        else: v = 0.2 * g                       # as built: non-selected interneurons and Int->Int
        gsel.append((p, q, v))
    if gcap_total and gaba_on:   # D1: TOTAL GABA input per pyramid (selected + as built) <= 49.5, one uniform factor per cell
        tot = {}
        for p, q, v in gsel:
            if q < NP: tot[q] = tot.get(q, 0.0) + v
        gsel = [(p, q, v * (INCAP / tot[q] if q < NP and tot[q] > INCAP else 1.0)) for p, q, v in gsel]
    gm = {(p, q): v for p, q, v in gsel}
    rep['gaba_total_max_any_pyramid_nS'] = round(max(sum(v for (p, q), v in gm.items() if q == m) for m in range(NP)), 2)
    rep['gaba_total_max_nonmember_nS'] = round(max(sum(v for (p, q), v in gm.items() if q == m) for m in range(NP) if m not in members), 2)
    rep['gaba_member_in_nS'] = {str(m): round(sum(v for (p, q), v in gm.items() if q == m and p >= NP and (p in ints)), 2) for m in members}
    rep['gaba_max_pair_nS'] = round(max([v for (p, q), v in gm.items() if p >= NP and q < NP and (gaba_on and ((p, q) in gaba))] or [0.0]), 3)
    rep['gaba_all_max_member_in_nS'] = round(max(sum(v for (p, q), v in gm.items() if q == m) for m in members), 2)
    return ampa, gsel, rep

def main():
    seed, name, port = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); key = 's%d' % seed; P = DES[name]
    a, b, ints, gaba_on, T4, c = P['a'], P['b'], P['ints'][key], P['gaba'], P['T4'], P['c']
    tag = '%s_s%d' % (name, seed); run_dir = HERE + 'runs/%s/' % tag; os.makedirs(run_dir, exist_ok=True); out_json = run_dir + 'rawI_%s.json' % tag
    assert not os.path.exists(out_json), out_json
    S, Z, Xbg = DC.make(seed, 'F', T4, c, DROP[seed]); A17 = S['A']; kp = S['keep']; members = [A17[j] for j in kp]
    al = json.load(open(H + 'partial_cue/alloc_b.json')); al[key] = dict(al[key]); al[key]['A17'] = members; json.dump(al, open(run_dir + 'alloc_b.json', 'w'))
    M.HERE = run_dir; M.X.PORT = port; M.SP = SPACING
    CUEKEY_RUN = P.get('cuekey', CUEKEY); M.make_events = blank_events(M.make_events, CUEKEY_RUN)
    D, _ = O.load(key); assert D.N == N; net = FL.Net(key)
    Xm, info = FL.build_F(net, [A17], 3.0); Xx = Xm.copy(); Xx[np.ix_(A17, A17)] = Z; Xx[np.ix_(S['non'], A17)] = Xbg
    G = net.G; plist = []
    for p in range(NP):
        for q in range(NP):
            if p != q and G[p, q] > 0 and abs(Xx[p, q] - 0.2 * G[p, q]) > 1e-9: plist.append((p, q, round(float(Xx[p, q]), 6), float(G[p, q])))
    ins = Xx.sum(0); mem_in = {str(m): float(ins[m]) for m in members}
    assert max(c_ for p, q, c_, g in plist) <= CAP + 1e-6 and all(c_ <= g * (1 + 1e-5) + 1e-6 for p, q, c_, g in plist)
    assert max(mem_in.values()) <= INCAP + 1e-6, max(mem_in.values())
    ev, run_ms = M.make_events(members, key); cues = sorted((float(t), int(cc)) for e in ev for t, cc in e['cues'])
    t_start = time.time()
    client = X.connect(); cf = NES.Simulation.Configuration(); cf.Name = 'ic-' + tag; cf.Seed = 0
    sim = client.CreateSimulation(cf); sid = sim.ID; assert sid >= 0; print('sim', sid, tag, flush=True)
    out = dict(tag=tag, name=name, seed=seed, A=members, params=P, events=ev, run_ms=run_ms, sim_id=sid, api_port=port,
               spikes_note='spikes keyed by neuron id; pyramids 0-95, interneurons 96-115')
    try:
        sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
        sim.ModelLoad(O.MODELS[key]['model'])
        n = len(sim.GetSomaPositions().get('SomaCenters', [])); assert n == N, n
        c0 = X.read_conn(sim)
        ampa_i, gsel, irep = inh_tables(c0, set(members), P['ints'][key], a, b, gaba_on, P.get('b_nm'), P.get('gcap_total', False), P.get('int_floor', False))
        pl_all = plist + ampa_i
        assert sum(1 for p, q, cond, g in pl_all if (p, q) not in c0[1]) == 0
        # design record + caps (programmed values; unprogrammed pairs counted at their file value x0.2 G)
        flags = dict(max_pair_pyr=max(c_ for p, q, c_, g in plist), max_pair_pi=max([c_ for p, q, c_, g in ampa_i] or [0.0]), max_pair_gaba=irep['gaba_max_pair_nS'],
                     max_member_input_pyr=max(mem_in.values()), members_over_cap=int(sum(v > INCAP + 1e-6 for v in mem_in.values())), member_input=mem_in, inh=irep)
        out['flags'] = flags
        # program AMPA (Pyr->Pyr design + Pyr->Int), NMDA (member pairs, r 1.0), GABA (table)
        ra = L.apply_pairs(sim, pl_all); assert ra['n_readback_mismatch'] == 0, ra
        sel = [(p, q, 1.0 * cond) for p, q, cond, g in plist if (p, q) in c0[3] and cond > 0]
        if sel: X.batch(sim, sel, 'NMDA')
        X.batch(sim, gsel, 'GABA')
        c1 = X.read_conn(sim)
        badG = [(p, q) for p, q, v in gsel if abs(min(1.0, c1[2][(p, q)][0]) * c1[2][(p, q)][1] - v) > 1e-4 * max(1.0, v)]
        badA = [(p, q) for p, q, cond, g in pl_all if abs(min(1.0, c1[1][(p, q)][0]) * c1[1][(p, q)][1] - cond) > 1e-3 * max(1.0, cond)]
        out['program'] = dict(ampa=dict((k, v) for k, v in ra.items() if k != 'mismatches'), n_gaba_set=len(gsel), gaba_mismatch=len(badG), ampa_mismatch=len(badA), nmda_set=len(sel),
                              gaba_on=gaba_on, gaba_nonzero=int(sum(1 for p, q, v in gsel if v > 0)))
        print('program', json.dumps(out['program']), flush=True)
        assert not badG and not badA, (badG[:3], badA[:3])
        sim.SetSTDP(_DoSTDP=False)
        rr = sim.SetSpecificAPTimes(cues); assert rr.get('StatusCode', 1) == 0, rr
        sim.RecordAll(1.0); sim.RunAndWait(Runtime_ms=float(run_ms), Dt_ms=0.1, timeout_s=14400.0)
        sp = sim.GetSpikeTimes()['SpikeTimes']; out['spikes'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}
    finally:
        try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
        except Exception as e: print('DELETE FAILED', sid, e, flush=True)
    out['wall_s'] = time.time() - t_start
    json.dump(out, open(out_json, 'w'), separators=(',', ':'), default=float)
    print('done', tag, 'wall', round(out['wall_s']), 'spikes', sum(len(v) for v in out['spikes'].values()), flush=True)

if __name__ == '__main__': main()
