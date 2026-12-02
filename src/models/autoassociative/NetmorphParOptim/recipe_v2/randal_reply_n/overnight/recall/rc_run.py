#!/usr/bin/env python3
"""W2 general NES recall runner. One simulation per process, deleted in finally. No STD (SetSTD never sent), no NES source change.
usage: rc_run.py SPEC.json DESIGNS.json NAME KEY PROTOCOL PORT MODE      PROTOCOL = tuning|confirm ; MODE = dev|counted
SPEC = {"net","model","N","pyr":[ids],"ints":[ids],"members":[ids]} (ids from the model dump, never assumed 0-95).
Guards: key ON26H* only with frozen/<net>_<NAME>.sha equal to the hash of the design; raw output is never overwritten.
Writes <recall>/runs[_dev]/<net>_<NAME>_<KEY>/raw_<...>.json (spikes, events, programmed-weight record, read-back audit)."""
import sys, os, json, time
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE = RN + 'overnight/recall/'
sys.path.insert(0, HERE); sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm'); sys.path.insert(0, RN + 'std_nes')
import run_exp as X
import std_run as SR; SR.add_route()      # client route-set checksum only; Simulation/SetSTD is NEVER sent
import rc_lib as R
NES = X.NES
_gs = NES.Simulation.Simulation.GetStatus   # status polls can return HTTP 204 on a busy API (killed G300W w1x at 46 min): retry the read-only poll, nothing else
def _gs_retry(self, *a, **k):
    for i in range(60):
        try: return _gs(self, *a, **k)
        except ConnectionError: time.sleep(10)
    return _gs(self, *a, **k)
NES.Simulation.Simulation.GetStatus = _gs_retry

def main():
    spec_f, des_f, name, key, protocol, port, mode = sys.argv[1:8]; port = int(port)
    spec = json.load(open(spec_f)); D = json.load(open(des_f))[name]; net = spec['net']; X.PORT = port
    pyr, ints, members = spec['pyr'], spec['ints'], spec['members']; dh = R.design_hash(D)
    if 'ON26H' in key or 'ON27F' in key or 'ON27G' in key:
        sf = HERE + 'frozen/%s_%s.sha' % (net, name); assert os.path.exists(sf) and open(sf).read().strip() == dh, 'confirm key needs a frozen design hash (%s)' % dh
        assert mode == 'counted'
    tag = '%s_%s_%s' % (net, name, key.rstrip('-')); rd = HERE + ('runs/' if mode == 'counted' else 'runs_dev/') + tag + '/'; os.makedirs(rd, exist_ok=True)
    out_json = rd + 'raw_%s.json' % tag; assert not os.path.exists(out_json), out_json
    ev, run_ms = R.make_events(members, pyr, key, protocol)
    t_start = time.time(); client = X.connect(); cf = NES.Simulation.Configuration(); cf.Name = 'rc-' + tag; cf.Seed = 0
    sim = client.CreateSimulation(cf); sid = sim.ID; assert sid >= 0; print('sim', sid, tag, flush=True)
    out = dict(tag=tag, net=net, name=name, key=key, protocol=protocol, mode=mode, design=D, design_hash=dh, members=members, pyr=pyr, ints=ints, events=ev, run_ms=run_ms, sim_id=sid, api_port=port, n_setstd=0)
    try:
        sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
        t1 = time.time(); sim.ModelLoad(spec['model']); out['load_s'] = time.time() - t1
        nn = len(sim.GetSomaPositions().get('SomaCenters', [])); assert nn == spec['N'], nn
        c0 = X.read_conn(sim)
        plist, nmda, mrep = R.member_block(c0, pyr, members, D['T'], D.get('r_nmda', 1.0))
        eq2 = D.get('family') == 'eq2'
        if eq2:
            ampa_i, nm_i, gaba, irep = R.eq2_tables(c0, pyr, ints, members, D['M'], D['b'], D['gaba'], D.get('zero_ints', ()), D.get('sel'), D.get('r_nmda', 1.0))
            al = plist + ampa_i; nmda = nmda + nm_i; sel = list(ints)
            assert all((p, q) in c0[1] for p, q, v, g in al) and all(p != q for p, q, v, g in al) and max(v for p, q, v, g in al) <= R.CAP + 1e-6, 'pair cap'
            out['flags'] = dict(max_pair_pyr=max([v for p, q, v, g in plist] or [0]), max_pair_pi=max([v for p, q, v, g in ampa_i] or [0]), max_pair_gaba=irep['gaba_max_pair_nS'], member_block=mrep, inh=irep, family='eq2')
        else:
            elig, bad_ints = R.eligible_ints(c0, pyr, members, ints); rank, drive = R.drive_rank(c0, members, elig); lo = D.get('rank_lo', 0); sel = rank[lo:lo + D['n_sel']]
            out['ints_not_programmed_over_cap_asbuilt'] = bad_ints
            ampa_i, gaba, irep = R.inhibition(c0, pyr, ints, members, sel, D['a'], D['b'], D['gaba'], D.get('b_nm'), D.get('int_floor', True))
            al = plist + ampa_i
            assert all((p, q) in c0[1] for p, q, v, g in al) and all(p != q for p, q, v, g in al)
            assert max(v for p, q, v, g in al) <= R.CAP + 1e-6, 'pair cap'
            # per-cell excitatory input (programmed + as built) for members and selected interneurons <= 49.5
            want_a = {(p, q): v for p, q, v, g in al}; tot = {}
            for (p, q), (w, g) in c0[1].items():
                if q in set(members) or q in set(sel): tot[q] = tot.get(q, 0.0) + want_a.get((p, q), min(1.0, w) * g)
            assert max(tot.values()) <= R.INCAP + 1e-3, max(tot.values())
            want_n = {(p, q): v for p, q, v in nmda}; tot_n = {j: sum(want_n.get((p, q), R.asbuilt(c0, 3, p, q)) for (p, q) in c0[3] if q == j) for j in members}
            strict = {j: tot[j] + tot_n[j] for j in members}; assert max(strict.values()) <= R.INCAP + 1e-3, ('AMPA+NMDA', max(strict.values()))
            out['flags'] = dict(max_pair_pyr=max([v for p, q, v, g in plist] or [0]), max_pair_pi=max([v for p, q, v, g in ampa_i] or [0]), max_pair_gaba=irep['gaba_max_pair_nS'],
                                max_cell_excitatory_in=round(max(tot.values()), 2), max_member_ampa_plus_nmda=round(max(strict.values()), 2), member_block=mrep, inh=irep, sel=sel, drive={str(i): round(drive[i], 2) for i in elig})

        if D.get('pair_rule') == 'combined':      # ADDENDUM 10: AMPA + NMDA <= 6.86 on every pair
            al, nmda, out['pair_trim'] = R.trim_combined(c0, al, nmda); print('pair_trim', json.dumps(out['pair_trim']), flush=True)
            assert out['pair_trim']['asbuilt_pairs_over_cap'] == 0, out['pair_trim']
        # program (per-receptor strengths through BatchSetPrePostStrength)
        t2 = time.time(); X.batch(sim, [(p, q, v) for p, q, v, g in al], 'AMPA')
        if nmda: X.batch(sim, nmda, 'NMDA')
        if gaba: X.batch(sim, gaba, 'GABA')
        out['program_s'] = time.time() - t2
        c1 = X.read_conn(sim); wa = {(p, q): v for p, q, v, g in al}
        eff = lambda t, k: (c1[t][k][0] if t == 1 else min(1.0, c1[t][k][0])) * c1[t][k][1]   # AMPA reads back exactly above G; GABA/NMDA are clipped at 1 x G by the setter
        bad_a = [k for k, v in wa.items() if abs(eff(1, k) - v) > 1e-3 * max(1.0, v)]
        bad_n = [(p, q) for p, q, v in nmda if abs(eff(3, (p, q)) - v) > 1e-3 * max(1.0, v)]
        bad_g = [(p, q) for p, q, v in gaba if abs(eff(2, (p, q)) - v) > 1e-3 * max(1.0, v)]
        gset = {(p, q) for p, q, v in gaba}; nset = {(p, q) for p, q, v in nmda}
        bg_a = [k for k in c1[1] if k not in wa and abs(c1[1][k][0] - c0[1][k][0]) > 2e-4]
        bg_o = [k for k in c1[2] if k not in gset and abs(c1[2][k][0] - c0[2][k][0]) > 1e-6] + [k for k in c1[3] if k not in nset and abs(c1[3][k][0] - c0[3][k][0]) > 1e-6]
        out['audit'] = dict(n_ampa=len(wa), n_nmda=len(nmda), n_gaba=len(gaba), ampa_mismatch=len(bad_a), nmda_mismatch=len(bad_n), gaba_mismatch=len(bad_g), bg_changed=len(bg_a) + len(bg_o),
                            gaba_mismatch_examples=[(p, q, round(eff(2, (p, q)), 3), round(dict(((a, b), v) for a, b, v in gaba)[(p, q)], 3)) for p, q in bad_g[:5]])
        rb = []   # full NES read-back of every programmed pair, written before the sim is deleted (days-b's independent audit): [pre, post, receptor, weight, G, nS_effective, nS_intended]
        for (p, q), v in wa.items(): rb.append([p, q, 'AMPA', c1[1][(p, q)][0], c1[1][(p, q)][1], eff(1, (p, q)), v])
        for p, q, v in nmda: rb.append([p, q, 'NMDA', c1[3][(p, q)][0], c1[3][(p, q)][1], eff(3, (p, q)), v])
        for p, q, v in gaba: rb.append([p, q, 'GABA', c1[2][(p, q)][0], c1[2][(p, q)][1], eff(2, (p, q)), v])
        json.dump(dict(tag=tag, model=spec['model'], receptor_rule='AMPA nS = weight x G (reads back exactly above G); NMDA/GABA nS = min(1, weight) x G', columns=['pre', 'post', 'receptor', 'weight', 'G', 'nS_effective', 'nS_intended'], pairs=rb), open(rd + 'readback.json', 'w'), separators=(',', ':'))
        cell_in = {}
        for t_ in (1, 3):
            for (p, q) in c1[t_]:
                cell_in.setdefault(q, [0.0, 0.0]); cell_in[q][0 if t_ == 1 else 1] += eff(t_, (p, q))
        out['cell_excitatory_input_readback'] = {str(q): [round(v[0], 3), round(v[1], 3), round(v[0] + v[1], 3)] for q, v in cell_in.items()}   # [AMPA, NMDA, total] from NES read-back, every cell (W3 audit)
        for m_, r_ in out['flags']['member_block'].items():   # member_block is computed before the pair trim: add the read-back (post-trim) totals next to it
            a_, n_ = cell_in[int(m_)]; t_ = a_ + n_
            r_['pretrim_ampa_plus_nmda'] = r_.get('ampa_plus_nmda'); r_['readback_ampa'] = round(a_, 3); r_['readback_nmda'] = round(n_, 3); r_['readback_ampa_plus_nmda'] = round(t_, 3)
        out['audit']['max_total_interneuron'] = round(max(cell_in[i][0] + cell_in[i][1] for i in ints if i in cell_in), 2); out['audit']['max_total_pyramid'] = round(max(cell_in[i][0] + cell_in[i][1] for i in pyr if i in cell_in), 2)
        pc = {k: eff(1, k) + (eff(3, k) if k in c1[3] else 0.0) for k in c1[1]}; pc.update({k: eff(3, k) for k in c1[3] if k not in c1[1]})
        out['audit']['max_pair_ampa_plus_nmda'] = round(max(pc.values()), 3); out['audit']['n_pairs_combined_over_6p86'] = int(sum(1 for v in pc.values() if v > R.CAP + 1e-3))
        if D.get('pair_rule') == 'combined' and mode == 'counted': assert out['audit']['n_pairs_combined_over_6p86'] == 0, out['audit']
        out['audit']['n_cells_over_49p5'] = int(sum(1 for q, v in cell_in.items() if v[0] + v[1] > R.INCAP + 1e-2))
        out['programmed'] = dict(ampa=[(p, q, round(v, 4)) for p, q, v, g in al], nmda=[(p, q, round(v, 4)) for p, q, v in nmda], gaba=[(p, q, round(v, 4)) for p, q, v in gaba])
        print('audit', json.dumps(out['audit']), flush=True)
        if mode == 'counted': assert not (bad_a or bad_n or bad_g or bg_a or bg_o), out['audit']
        if mode == 'counted' and eq2: assert out['audit']['n_cells_over_49p5'] == 0, ('cells over 49.5', out['audit'])
        sim.SetSTDP(_DoSTDP=False)
        rr = sim.SetSpecificAPTimes(sorted((float(t), int(c)) for e in ev for t, c in e['cues'])); assert rr.get('StatusCode', 1) == 0, rr
        sim.RecordAll(1.0); t3 = time.time(); sim.RunAndWait(Runtime_ms=float(run_ms), Dt_ms=0.1, timeout_s=14400.0); out['run_s'] = time.time() - t3
        out['wall_per_sim_s'] = out['run_s'] / (run_ms / 1000.0)
        sp = sim.GetSpikeTimes()['SpikeTimes']; out['spikes'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}
    finally:
        try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
        except Exception as e: print('DELETE FAILED', sid, e, flush=True)
    out['wall_s'] = time.time() - t_start; assert not SR.SETS, 'SetSTD was sent'
    json.dump(out, open(out_json, 'w'), separators=(',', ':'), default=float)
    print('done', tag, 'wall', round(out['wall_s']), 'run_s', round(out.get('run_s', 0)), 'per_sim_s', round(out.get('wall_per_sim_s', 0), 1), 'spikes', sum(len(v) for v in out['spikes'].values()), flush=True)

if __name__ == '__main__': main()
