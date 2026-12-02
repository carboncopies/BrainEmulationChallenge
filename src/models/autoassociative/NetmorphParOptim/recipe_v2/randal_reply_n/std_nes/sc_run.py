#!/usr/bin/env python3
"""Single presynaptic cell test (PREREGISTRATION_std.md test 2). usage: sc_run.py off|on PORT
Model s66666 (grown weights). Pre cell P: the pyramid whose 3rd-strongest AMPA conductance onto a pyramid is largest; its 3 strongest pyramidal targets
are set to AMPA 3.0 nS and NMDA 0 (so the EPSP is AMPA only; other pairs untouched). P is driven by direct stimulation: 10 spikes at 20 Hz from t=100 ms,
then probes 500, 1000, 3000 ms after the last burst spike. Vm of the 3 targets is recorded. on = STD U 0.4, tau_rec 300 ms (AMPA). Sim deleted in finally."""
import sys, os, json, time, numpy as np
sys.path.insert(0, '/home/johnjose/BrainGenix/wt/pythonclient-receptor-strength')   # patched client (Neurotransmitter argument)
import BrainGenix.NES as NES
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/std_nes/'
MODEL = 'v2-hdi-V1n20_s66666_p0d0175_i0d030000'; NP = 96; N = 116; G_SET = 3.0
BURST = [100.0 + 50.0 * i for i in range(10)]; PROBES = [BURST[-1] + d for d in (500.0, 1000.0, 3000.0)]; RUN_MS = 4000.0

def main():
    sw, port = sys.argv[1], int(sys.argv[2]); assert sw in ('off', 'on')
    for name, mod in list(sys.modules.items()):
        if name.endswith('NES.Client.Client') and hasattr(mod, '_KNOWN_ROUTES'): mod._KNOWN_ROUTES.add('Simulation/SetSTD')
    cfg = NES.Client.Configuration(); cfg.Mode = NES.Client.Modes.Remote; cfg.Host = 'localhost'; cfg.Port = port; cfg.UseHTTPS = False
    cfg.AuthenticationMethod = NES.Client.Authentication.Password; cfg.Username = 'Admonishing'; cfg.Password = 'Instruction'
    client = NES.Client.Client(cfg); assert client.IsReady()
    sc = NES.Simulation.Configuration(); sc.Name = 'std-sc-' + sw; sc.Seed = 0
    sim = client.CreateSimulation(sc); sid = sim.ID; assert sid >= 0; out = dict(sw=sw, sim_id=sid, model=MODEL, burst=BURST, probes=PROBES); t0 = time.time()
    try:
        sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=True); sim.SetSTDP(_DoSTDP=False)
        sim.ModelLoad(MODEL)
        conn = sim.GetConnectome(Pause_s=0.1); best = None
        for p in range(NP):
            amp = sorted(((float(conn['ConnectionWeights'][p][i]) * float(conn['ConnectionGPeakSum'][p][i]), int(q), float(conn['ConnectionGPeakSum'][p][i]))
                          for i, q in enumerate(conn['ConnectionTargets'][p]) if int(conn['ConnectionTypes'][p][i]) == 1 and int(q) < NP and int(q) != p), reverse=True)
            if len(amp) >= 3 and amp[2][2] >= G_SET and (best is None or amp[2][2] > best[1][2][2]): best = (p, amp[:3])
        assert best is not None; pre = best[0]; posts = [q for _, q, _ in best[1]]
        out.update(pre=pre, posts=posts, grown=[dict(post=q, cond=c, gpeak=g) for c, q, g in best[1]])
        for q in posts:
            r1 = sim.SetPrePostStrength(pre, q, G_SET, Neurotransmitter='AMPA'); assert r1.get('StatusCode', 1) == 0, r1
            r2 = sim.SetPrePostStrength(pre, q, 0.0, Neurotransmitter='NMDA'); out.setdefault('nmda_zero', []).append(r2.get('StatusCode'))
        conn2 = sim.GetConnectome(Pause_s=0.1)
        out['readback'] = [dict(post=int(q), type=int(conn2['ConnectionTypes'][pre][i]), cond=float(conn2['ConnectionWeights'][pre][i]) * float(conn2['ConnectionGPeakSum'][pre][i]))
                           for i, q in enumerate(conn2['ConnectionTargets'][pre]) if int(q) in posts]
        if sw == 'on':
            resp = sim.RequestHandler.BuildPostQuery([{'Simulation/SetSTD': {'SimulationID': sid, 'DoSTD': True, 'U': 0.4, 'TauRec_ms': 300.0, 'Receptors': ['AMPA']}}], '/NES')[0]
            assert resp.get('StatusCode') == 0 and resp['DoSTD'] is True, resp; out['setstd'] = resp
        r = sim.SetSpecificAPTimes([(t, pre) for t in BURST + PROBES]); assert r.get('StatusCode', 1) == 0, r
        sim.RecordAll(RUN_MS); sim.RunAndWait(Runtime_ms=RUN_MS, Dt_ms=0.1, timeout_s=3600.0)
        sp = sim.GetSpikeTimes()['SpikeTimes']; out['spikes'] = {int(k): [float(x) for x in v['tSpike_ms']] for k, v in sp.items() if v['tSpike_ms']}
        rec = sim.GetRecording()['Recording']; tt = np.array(rec['t_ms'], np.float64)
        vm = {q: np.array(rec['neurons'][str(q)]['Vm_mV'] if str(q) in rec['neurons'] else rec['neurons'][q]['Vm_mV'], np.float64) for q in posts}
        np.savez_compressed(HERE + 'runs/sc_%s_vm.npz' % sw, t=tt, **{'vm%d' % q: v for q, v in vm.items()})
        amps = {}
        for q in posts:
            a = []
            for tk in BURST + PROBES:
                base = vm[q][(tt >= tk - 1.0) & (tt <= tk)].mean(); a.append(float(vm[q][(tt >= tk) & (tt <= tk + 40.0)].max() - base))
            amps[str(q)] = a
        out['epsp_mV'] = amps
    finally:
        try: print('deleted', sid, sim.DeleteResidentByID(), flush=True)
        except Exception as e: print('DELETE FAILED', sid, e, flush=True)
    out['wall_s'] = time.time() - t0
    json.dump(out, open(HERE + 'runs/sc_%s.json' % sw, 'w'), indent=1, default=float); print('done', sw, json.dumps(out.get('epsp_mV')), flush=True)

if __name__ == '__main__': main()
