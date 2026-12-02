#!/usr/bin/env python3
"""NES verification of a tuned timing candidate (PREREGISTRATION_B.md section 5). OWN nesfarm instance only.
usage: run_tune_nes.py CAND_JSON KEY TAG PORT MODELS_DIR
  CAND_JSON: {"Vth":..,"Rm":..,"w_pi":..,"gdelay":..,"sahp_g":..,"fahp_s":..,"gaba_f":..,"gaba_decay":..,"sahp_decay":..}
  KEY s66666|s77777; MODELS_DIR = the instance's out/<user>/Models (the original model is a symlink there; the patched COPY is written there and removed in finally).
Runs the UNCHANGED partial_cue/run_pl.py main (LH arm, r 1, f 1 argv) with: the patched model copy (pyramid neuron fields; GABA receptor Decay/Delay;
Pyr->Int AMPA receptor W), the GABA factor passed to run_exp.program, and Vm recorded for the first VM_MS ms (RecordAll + GetRecording, saved to vm_<TAG>.npz).
Writes runs_nes/raw_<TAG>.json."""
import sys, os, json, shutil, time, numpy as np
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE = R + 'faster_path/B_timing/'
for p in ('gaba_vm', 'partial_cue', 'nmda_gaba_exp', 'fresh_learn', '../gaba_patch'): sys.path.insert(0, R + p)
from modelfile import neurons, NDT, RDT, comp2neuron
NP, N = 96, 116; VM_MS = 6000.0

def patch_copy(src, dst, c):
    shutil.copyfile(src, dst)
    h, roff, nl = neurons(dst, N); mm = np.memmap(dst, dtype='u1', mode='r+')
    want = dict(Vth=c['Vth'], AT_floor=c['Vth'], Rm=c['Rm'], fAHP_g=3.0 * c['fahp_s'], fAHP_gmax=5.0 * c['fahp_s'],
                sAHP_g=c['sahp_g'], sAHP_gmax=2.0 * c['sahp_g'], sAHP_decay=c['sahp_decay'])
    orig = dict(Vth=-50.0, AT_floor=-50.0, Rm=100.0, fAHP_g=3.0, fAHP_gmax=5.0, sAHP_g=1.0, sAHP_gmax=2.0, sAHP_decay=300.0)
    for k, n_ in enumerate(nl[:NP]):
        v = np.ndarray(shape=(1,), dtype=NDT, buffer=mm, offset=n_['off'])
        for f, o in orig.items(): assert abs(float(v[f][0]) - o) < 1e-4, (k, f, float(v[f][0]))
        for f, val in want.items(): v[f] = val
    mm.flush(); del mm
    c2n = comp2neuron(nl); rec = np.memmap(dst, dtype=RDT, mode='r+', offset=roff, shape=(h['Rec'],))
    pre = np.array([c2n[int(x)] for x in rec['Src']]); post = np.array([c2n[int(x)] for x in rec['Dst']]); nt = np.array(rec['NT'])
    mg = nt == 1; assert np.allclose(rec['Decay'][mg], 10.0) and np.allclose(rec['Delay'][mg], 1.0, atol=1e-3)
    rec['Decay'][mg] = np.float32(c['gaba_decay']); rec['Delay'][mg] = np.float32(c['gdelay'])
    mpi = (nt == 0) & (pre < NP) & (post >= NP); assert np.allclose(rec['W'][mpi], 0.2)
    rec['W'][mpi] = np.float32(c['w_pi']); rec.flush(); del rec
    # read back: pyramids patched, interneurons and every other field identical
    h2, roff2, nl2 = neurons(dst, N); _, _, nl0 = neurons(src, N)
    for k in range(N):
        for f in NDT.names:
            if f == 'hdr': continue
            a, b = float(nl2[k]['rec'][f]), float(nl0[k]['rec'][f])
            if k < NP and f in want: assert abs(a - want[f]) < 1e-3, (k, f)
            else: assert a == b or (a != a and b != b), (k, f)
    r2 = np.memmap(dst, dtype=RDT, mode='r', offset=roff2, shape=(h2['Rec'],)); r0 = np.memmap(src, dtype=RDT, mode='r', offset=roff2, shape=(h2['Rec'],))
    for f in RDT.names:
        if f in ('pad',): continue
        same = np.array_equal(r2[f], r0[f])
        if f == 'Decay' or f == 'Delay': assert np.allclose(r2[f][~mg], r0[f][~mg])
        elif f == 'W': assert np.array_equal(r2[f][~mpi], r0[f][~mpi])
        else: assert same, f
    assert os.path.getsize(dst) == os.path.getsize(src)
    return dict(neuron=want, gaba_decay=c['gaba_decay'], gaba_delay=c['gdelay'], n_gaba_receptors=int(mg.sum()), w_pi=c['w_pi'], n_pi_receptors=int(mpi.sum()))

def main():
    cand, key, tag, port, mdir = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5].rstrip('/') + '/'
    os.makedirs(HERE + 'runs_nes', exist_ok=True); out_json = HERE + 'runs_nes/raw_%s.json' % tag; assert not os.path.exists(out_json), out_json
    run_dir = HERE + 'runs_nes/%s/' % tag; os.makedirs(run_dir, exist_ok=True); shutil.copyfile(R + 'partial_cue/alloc_b.json', run_dir + 'alloc_b.json')
    import run_pl as M, run_exp as X
    X.PORT = port; M.HERE = run_dir; seed = int(key[1:])
    orig_prog = X.program; X.program = lambda sim, plist, r, f, groups: orig_prog(sim, plist, r, float(cand['gaba_f']), groups)
    VM = {}
    import BrainGenix.NES as BN
    cls = None
    for name, mod in list(sys.modules.items()):
        if name.endswith('NES.Simulation.Simulation') and hasattr(mod, 'Simulation'): cls = mod.Simulation
    assert cls is not None
    oRec, oRun = cls.RecordAll, cls.RunAndWait
    def RecordAll(self, *a, **k): return oRec(self, VM_MS)
    def RunAndWait(self, *a, **k):
        r = oRun(self, *a, **k)
        try:
            rec = self.GetRecording()['Recording']; tt = np.array(rec['t_ms'], np.float32)
            vm = np.array([rec['neurons'][str(i)]['Vm_mV'] if str(i) in rec['neurons'] else rec['neurons'][i]['Vm_mV'] for i in range(N)], np.float32)
            np.savez_compressed(HERE + 'runs_nes/vm_%s.npz' % tag, t=tt, vm=vm); VM['ok'] = True
        except Exception as e: VM['err'] = repr(e); print('VM FAILED', e, flush=True)
        return r
    cls.RecordAll, cls.RunAndWait = RecordAll, RunAndWait
    orig = M.O.MODELS[key]['model']; copy = 'bt-%s-%d' % (tag, int(time.time())); assert not os.path.exists(mdir + copy)
    src = os.path.realpath(mdir + orig); rep = patch_copy(src, mdir + copy, cand); print('patched', json.dumps(rep), flush=True)
    M.O.MODELS[key]['model'] = copy
    try:
        sys.argv = ['run', str(seed), 'LH', '1', '1']; M.main()
    finally:
        if os.path.exists(mdir + copy): os.remove(mdir + copy); print('removed copy', copy, flush=True)
    d = json.load(open(run_dir + 'rawB_s%d_LH_r1_f1.json' % seed))
    d.update(candidate=cand, patch=rep, model_copy=copy, model_orig=orig, bt_tag=tag, vm=VM, api_port=port)
    json.dump(d, open(out_json, 'w'), separators=(',', ':'), default=float); print('wrote', out_json, flush=True)

if __name__ == '__main__': main()
