#!/usr/bin/env python3
"""stdp_enc encode runner (PREREG_encode.md + Addendum A, config hash frozen/enc_config.sha). One simulation per process, deleted in finally. No STD (SetSTD never sent), no NES source change.
usage: enc_run.py train NET PORT NAME DOSE PROTO [dev]      PROTO R1 (random chain, 0.1 ms apart) | SIM (all members same step; biased control)
       enc_run.py test  NET PORT NAME TRAIN_RAW GABA [dev]  GABA on|off; learned Pyr->Pyr AMPA transferred, caps enforced mechanically, STDP off."""
import sys, os, json, time, zlib, hashlib, numpy as np
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE = RN + 'stdp_enc/'
sys.path[:0] = [RN + 'overnight/recall', RN + 'nmda_gaba_exp', RN + 'gaba_vm', RN + 'std_nes']
import run_exp as X
import std_run as SR; SR.add_route()      # client route-set checksum only; Simulation/SetSTD is NEVER sent
import rc_lib as R
NES = X.NES
_gs = NES.Simulation.Simulation.GetStatus
def _gs_retry(self, *a, **k):
    for i in range(60):
        try: return _gs(self, *a, **k)
        except ConnectionError: time.sleep(10)
    return _gs(self, *a, **k)
NES.Simulation.Simulation.GetStatus = _gs_retry
CFG = json.load(open(HERE + 'enc_config.json')); assert hashlib.sha256(json.dumps(CFG, sort_keys=True, indent=1).encode()).hexdigest()[:16] == open(HERE + 'frozen/enc_config.sha').read().strip(), 'config hash'
INIT = CFG['init_ampa_weight']

def setup(net, port):
    X.PORT = port; nc = CFG['nets'][net]; spec = json.load(open(RN + nc['spec'])); f, nm = nc['design'].split(':'); D = json.load(open(RN + f))[nm]
    return nc, spec, D

def tables(c0, spec, D, gaba_on):
    """frozen-design tables except the Pyr->Pyr AMPA block: returns (ampa non-pyr-target list, nmda list, gaba list, report)"""
    pyr, ints, members = spec['pyr'], spec['ints'], spec['members']; P = set(pyr)
    ampa, nmda, gaba, rep = R.eq2_tables(c0, pyr, ints, members, D['M'], D['b'], gaba_on, D.get('zero_ints', ()), D.get('sel'), D.get('r_nmda', 1.0))
    ampa_i = [(p, q, v, g) for p, q, v, g in ampa if q in set(ints)]
    nm = {(p, q): v for p, q, v in nmda}; tot = {}
    for (p, q) in c0[3]: tot[q] = tot.get(q, 0.0) + nm.get((p, q), R.asbuilt(c0, 3, p, q))
    rep['nmda_cell_scaled'] = {}
    for q, t in tot.items():      # DEVIATIONS D1: a pyramid whose NMDA input alone exceeds 49.5 cannot meet the cell cap whatever STDP does: scale its NMDA to 24.75 (half cap)
        if q in P and t > R.INCAP:
            f = 0.5 * R.INCAP / t; rep['nmda_cell_scaled'][str(q)] = [round(t, 1), round(f, 4)]
            for (p, qq) in c0[3]:
                if qq == q: nm[(p, qq)] = nm.get((p, qq), R.asbuilt(c0, 3, p, qq)) * f
    nmda = [(p, q, v) for (p, q), v in nm.items()]
    return ampa_i, nmda, gaba, rep

def program_and_audit(sim, c0, al, nmda, gaba, spec, tagdir, tag, mode):
    ints, pyr = spec['ints'], spec['pyr']; out = {}
    t2 = time.time(); X.batch(sim, [(p, q, v) for p, q, v, g in al], 'AMPA')
    if nmda: X.batch(sim, nmda, 'NMDA')
    if gaba: X.batch(sim, gaba, 'GABA')
    out['program_s'] = time.time() - t2; c1 = X.read_conn(sim); wa = {(p, q): v for p, q, v, g in al}
    eff = lambda t, k: (c1[t][k][0] if t == 1 else min(1.0, c1[t][k][0])) * c1[t][k][1]
    bad_a = [k for k, v in wa.items() if abs(eff(1, k) - v) > 1e-3 * max(1.0, v)]
    bad_n = [(p, q) for p, q, v in nmda if abs(eff(3, (p, q)) - v) > 1e-3 * max(1.0, v)]; bad_g = [(p, q) for p, q, v in gaba if abs(eff(2, (p, q)) - v) > 1e-3 * max(1.0, v)]
    out['audit'] = dict(n_ampa=len(wa), n_nmda=len(nmda), n_gaba=len(gaba), ampa_mismatch=len(bad_a), nmda_mismatch=len(bad_n), gaba_mismatch=len(bad_g))
    rb = [[p, q, 'AMPA', c1[1][(p, q)][0], c1[1][(p, q)][1], eff(1, (p, q)), v] for (p, q), v in wa.items()] + [[p, q, 'NMDA', c1[3][(p, q)][0], c1[3][(p, q)][1], eff(3, (p, q)), v] for p, q, v in nmda] + [[p, q, 'GABA', c1[2][(p, q)][0], c1[2][(p, q)][1], eff(2, (p, q)), v] for p, q, v in gaba]
    json.dump(dict(tag=tag, columns=['pre', 'post', 'receptor', 'weight', 'G', 'nS_effective', 'nS_intended'], pairs=rb), open(tagdir + 'readback.json', 'w'), separators=(',', ':'))
    cell_in = {}
    for t_ in (1, 3):
        for (p, q) in c1[t_]: cell_in.setdefault(q, [0.0, 0.0]); cell_in[q][0 if t_ == 1 else 1] += eff(t_, (p, q))
    pc = {k: eff(1, k) + (eff(3, k) if k in c1[3] else 0.0) for k in c1[1]}; pc.update({k: eff(3, k) for k in c1[3] if k not in c1[1]})
    out['audit'].update(max_pair_ampa_plus_nmda=round(max(pc.values()), 3), n_pairs_combined_over_6p86=int(sum(1 for v in pc.values() if v > R.CAP + 1e-3)),
                        n_cells_over_49p5=int(sum(1 for q, v in cell_in.items() if v[0] + v[1] > R.INCAP + 1e-2)), max_cell_total=round(max(v[0] + v[1] for v in cell_in.values()), 2))
    out['cell_excitatory_input_readback'] = {str(q): [round(v[0], 3), round(v[1], 3), round(v[0] + v[1], 3)] for q, v in cell_in.items()}
    print('audit', json.dumps(out['audit']), flush=True)
    if mode == 'counted': assert not (bad_a or bad_n or bad_g), out['audit']
    return out, c1

def new_sim(client, tag, stdp):
    cf = NES.Simulation.Configuration(); cf.Name = 'enc-' + tag; cf.Seed = 0; sim = client.CreateSimulation(cf); assert sim.ID >= 0
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=bool(stdp)); return sim

def train(net, port, name, dose, proto, mode):
    nc, spec, D = setup(net, port); dose = int(dose); pyr, ints, members = spec['pyr'], spec['ints'], spec['members']; M = set(members)
    tag = '%s_%s' % (net, name); rd = HERE + ('runs/' if mode == 'counted' else 'runs_dev/') + tag + '/'; os.makedirs(rd, exist_ok=True); outp = rd + 'raw_%s.json' % tag; assert not os.path.exists(outp)
    rs = np.random.RandomState(zlib.crc32(('enc-train-%s-%s' % (net, proto)).encode()) & 0x7fffffff); T0 = CFG['t0_ms']; INT = CFG['volley_interval_ms']; sp_ = CFG['chain_spacing_ms']; tl = []
    for v in range(dose):
        t = T0 + INT * v
        if proto == 'R1': tl += [(t + i * sp_, int(c)) for i, c in enumerate(rs.permutation(members))]
        elif proto == 'SIM': tl += [(t, int(c)) for c in members]
        else: raise SystemExit('proto')
    run_ms = T0 + INT * dose + 300.0; t_start = time.time(); client = X.connect(); sim = new_sim(client, tag, True); sid = sim.ID; print('train sim', sid, tag, flush=True)
    out = dict(tag=tag, net=net, name=name, dose=dose, proto=proto, mode=mode, members=members, config_hash=open(HERE + 'frozen/enc_config.sha').read().strip(), run_ms=run_ms, n_forced=len(tl), n_setstd=0)
    try:
        sim.ModelLoad(spec['model']); assert len(sim.GetSomaPositions().get('SomaCenters', [])) == spec['N']
        c0 = X.read_conn(sim); ampa_i, nmda, gaba, irep = tables(c0, spec, D, True)
        P = set(pyr); pp = [(p, q) for (p, q) in c0[1] if p in P and q in P]
        al = ampa_i + [(p, q, round(INIT * c0[1][(p, q)][1], 6), c0[1][(p, q)][1]) for p, q in pp]
        aud, c1 = program_and_audit(sim, c0, al, nmda, gaba, spec, rd, tag, mode); out['audit_init'] = aud['audit']
        w0 = {k: c1[1][k][0] for k in c1[1]}
        r = sim.SetSpecificAPTimes(sorted(tl)); assert r.get('StatusCode', 1) == 0, r
        sim.RecordAll(1.0); t3 = time.time(); sim.RunAndWait(Runtime_ms=run_ms, Dt_ms=CFG['train_dt_ms'], timeout_s=28800.0); out['run_s'] = time.time() - t3
        sp = sim.GetSpikeTimes()['SpikeTimes']; nsp = {int(k): len(v['tSpike_ms']) for k, v in sp.items() if v['tSpike_ms']}; c2 = X.read_conn(sim)
        out['spikes_per_cell'] = nsp; out['n_spikes_outside_members'] = int(sum(v for k, v in nsp.items() if k not in M)); out['n_extra_spikes_members'] = int(sum(v - dose for k, v in nsp.items() if k in M and v != dose))
        out['pyr_pyr'] = [[p, q, w0[(p, q)], c2[1][(p, q)][0], c2[1][(p, q)][1]] for p, q in pp]
        out['pyr_int_drift'] = [[p, q, w0[(p, q)], c2[1][(p, q)][0], c2[1][(p, q)][1]] for (p, q) in c2[1] if q in set(ints) and abs(c2[1][(p, q)][0] - w0[(p, q)]) > 1e-4]
        out['n_decreased_all'] = int(sum(1 for k in c2[1] if c2[1][k][0] < w0[k] - 1e-6)); out['n_ampa'] = len(c2[1])
        mp = np.array([[p, q, w0[(p, q)], c2[1][(p, q)][0], c2[1][(p, q)][1]] for p, q in pp if p in M and q in M]); dw = (mp[:, 3] - mp[:, 2]) / dose
        bad = {c for c in members if nsp.get(c, 0) != dose}; cl = np.array([(int(a) not in bad) and (int(b) not in bad) for a, b in mp[:, :2]]); fw = mp[:, 0] < mp[:, 1]; bw = ~fw
        mm = lambda mask: float(dw[mask].mean()) if mask.any() else float('nan'); F, B = mm(fw), mm(bw); Fc, Bc = mm(fw & cl), mm(bw & cl)
        out['bias'] = dict(n_fw=int(fw.sum()), n_bw=int(bw.sum()), F=F, B=B, AI=(F - B) / (F + B + 1e-12), F_clean=Fc, B_clean=Bc, AI_clean=(Fc - Bc) / (Fc + Bc + 1e-12), n_clean=int(cl.sum()),
                           w_mean_after=float(mp[:, 3].mean()), n_pairs_saturated=int((mp[:, 3] >= 0.999).sum()), n_pairs=len(mp))
        print('bias', json.dumps(out['bias']), flush=True)
    finally:
        try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
        except Exception as e: print('DELETE FAILED', sid, e, flush=True)
    out['wall_s'] = time.time() - t_start; assert not SR.SETS, 'SetSTD was sent'
    json.dump(out, open(outp, 'w'), separators=(',', ':'), default=float); print('done', tag, 'wall', round(out['wall_s']), 'run_s', round(out['run_s']), flush=True)

def test(net, port, name, train_raw, gaba, mode):
    nc, spec, D = setup(net, port); D = dict(D); D['gaba'] = (gaba == 'on'); pyr, ints, members = spec['pyr'], spec['ints'], spec['members']; P = set(pyr)
    tr = json.load(open(train_raw)); assert tr['net'] == net and tr['config_hash'] == open(HERE + 'frozen/enc_config.sha').read().strip()
    tag = '%s_%s_%s' % (net, name, 'G' + gaba); rd = HERE + ('runs/' if mode == 'counted' else 'runs_dev/') + tag + '/'; os.makedirs(rd, exist_ok=True); outp = rd + 'raw_%s.json' % tag; assert not os.path.exists(outp)
    key = nc['cue_key']; ev, run_ms = R.make_events(members, pyr, key, 'confirm')
    if mode == 'dev': ev = [e for e in ev if e['kind'] in ('p75', 'blank')][:3]; run_ms = R.T0 + len(ev) * R.SP; [e.update(t=R.T0 + i * R.SP, cues=R.cue_lin(R.T0 + i * R.SP, e['cue'])) for i, e in enumerate(ev)]
    t_start = time.time(); client = X.connect(); sim = new_sim(client, tag, False); sid = sim.ID; print('test sim', sid, tag, flush=True)
    out = dict(tag=tag, net=net, name=name, key=key, protocol='confirm', mode=mode, design=D, members=members, pyr=pyr, ints=ints, events=ev, run_ms=run_ms, sim_id=sid, api_port=port, n_setstd=0, train_raw=train_raw, train_dose=tr['dose'], train_proto=tr['proto'])
    try:
        sim.ModelLoad(spec['model']); assert len(sim.GetSomaPositions().get('SomaCenters', [])) == spec['N']
        c0 = X.read_conn(sim); ampa_i, nmda, gaba_l, irep = tables(c0, spec, D, D['gaba'])
        learned = [(int(p), int(q), round(min(max(w1, 0.0), 1.0) * g, 6), g) for p, q, w0, w1, g in tr['pyr_pyr']]; assert all((p, q) in c0[1] for p, q, v, g in learned)
        al = ampa_i + learned; al, nmda, trim = R.trim_combined(c0, al, nmda); out['pair_trim'] = trim; print('pair_trim', json.dumps(trim), flush=True)
        nm_eff = {(p, q): v for p, q, v in nmda}; cell_n = {}
        for (p, q) in c0[3]: cell_n[q] = cell_n.get(q, 0.0) + nm_eff.get((p, q), R.asbuilt(c0, 3, p, q))
        cell_a = {}
        for p, q, v, g in al:
            if q in P: cell_a[q] = cell_a.get(q, 0.0) + v
        scale = {q: max(R.INCAP - cell_n.get(q, 0.0), 0.0) / a for q, a in cell_a.items() if a + cell_n.get(q, 0.0) > R.INCAP and a > 0}
        pre_in = {m: cell_a.get(m, 0.0) + cell_n.get(m, 0.0) for m in members}
        al = [(p, q, round(v * scale.get(q, 1.0), 6) if q in P else v, g) for p, q, v, g in al]
        learned_before = {(p, q): v for p, q, v, g in learned}; learned_after = {(p, q): v for p, q, v, g in al if q in P}
        out['transfer'] = dict(n_learned_pairs=len(learned), n_pairs_gt_0p5nS_before=int(sum(1 for v in learned_before.values() if v > 0.5)), n_pair_trim=trim, n_cells_scaled=len(scale), scaled_cells={str(q): round(f, 4) for q, f in scale.items()},
                               sum_learned_before_nS=round(sum(learned_before.values()), 2), sum_learned_after_nS=round(sum(learned_after.values()), 2), member_input_before_cap={str(m): round(v, 2) for m, v in pre_in.items()})
        aud, c1 = program_and_audit(sim, c0, al, nmda, gaba_l, spec, rd, tag, mode); out.update(aud)
        if mode == 'counted': assert out['audit']['n_pairs_combined_over_6p86'] == 0 and out['audit']['n_cells_over_49p5'] == 0, out['audit']
        ci = out['cell_excitatory_input_readback']; out['flags'] = dict(member_block={str(m): dict(d=sum(1 for (p, q) in c1[1] if q == m and p in set(members)), readback_ampa_plus_nmda=ci[str(m)][2]) for m in members}, inh=irep, family='eq2')
        sim.SetSTDP(_DoSTDP=False); rr = sim.SetSpecificAPTimes(sorted((float(t), int(c)) for e in ev for t, c in e['cues'])); assert rr.get('StatusCode', 1) == 0, rr
        sim.RecordAll(1.0); t3 = time.time(); sim.RunAndWait(Runtime_ms=float(run_ms), Dt_ms=CFG['test_dt_ms'], timeout_s=28800.0); out['run_s'] = time.time() - t3; out['wall_per_sim_s'] = out['run_s'] / (run_ms / 1000.0)
        sp = sim.GetSpikeTimes()['SpikeTimes']; out['spikes'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}
    finally:
        try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
        except Exception as e: print('DELETE FAILED', sid, e, flush=True)
    out['wall_s'] = time.time() - t_start; assert not SR.SETS, 'SetSTD was sent'
    json.dump(out, open(outp, 'w'), separators=(',', ':'), default=float); print('done', tag, 'wall', round(out['wall_s']), 'run_s', round(out['run_s']), 'spikes', sum(len(v) for v in out['spikes'].values()), flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'train': train(a[1], int(a[2]), a[3], a[4], a[5], a[6] if len(a) > 6 else 'counted')
    else: test(a[1], int(a[2]), a[3], a[4], a[5], a[6] if len(a) > 6 else 'counted')
