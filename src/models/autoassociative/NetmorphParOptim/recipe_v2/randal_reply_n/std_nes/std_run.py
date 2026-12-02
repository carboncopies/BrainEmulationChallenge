#!/usr/bin/env python3
"""STD runner (PREREGISTRATION_std.md). Wraps the UNCHANGED runners gaba_vm/run_vm.py and math_tests/p2_run.py:
redirects their output folder to std_nes/runs/<tag>/ and, when STD is requested, sends Simulation/SetSTD right after every SetSTDP call
(run_pl calls SetSTDP before ModelLoad and again before SetSpecificAPTimes; run_vm likewise). OFF = no SetSTD request at all.
usage: std_run.py v0  TAG off|u0                PORT     (V0p replay: run_vm.py V0p 1.5 1 none api)
       std_run.py p2  DESIGN off|U TAU          PORT     (DESIGN BASE | CASC | E20; s66666)"""
import sys, os, json, time
H = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE = H + 'std_nes/'
SETS = []   # SetSTD responses

def add_route():
    """the STD server has one extra route; the client's route-set checksum must know it (runtime only, no client file changed)."""
    n = 0
    for name, mod in list(sys.modules.items()):
        if name.endswith('NES.Client.Client') and hasattr(mod, '_KNOWN_ROUTES'): mod._KNOWN_ROUTES.add('Simulation/SetSTD'); n += 1
    assert n >= 1, 'client module not loaded'

def patch_client(cfg):
    """after every SetSTDP call also send SetSTD(cfg); asserts the echoed settings."""
    n = 0
    for name, mod in list(sys.modules.items()):
        if name.endswith('NES.Simulation.Simulation') and hasattr(mod, 'Simulation'):
            cls = mod.Simulation
            if getattr(cls, '_std_patched', False): continue
            orig = cls.SetSTDP
            def SetSTDP(self, _DoSTDP, _orig=orig):
                r = _orig(self, _DoSTDP)
                q = {'SimulationID': self.ID, 'DoSTD': True, 'U': cfg['U'], 'TauRec_ms': cfg['TauRec_ms'], 'Receptors': cfg.get('Receptors', ['AMPA'])}
                resp = self.RequestHandler.BuildPostQuery([{'Simulation/SetSTD': q}], '/NES')[0]
                assert resp.get('StatusCode') == 0 and resp.get('DoSTD') is True and abs(resp['U'] - cfg['U']) < 1e-6 and abs(resp['TauRec_ms'] - cfg['TauRec_ms']) < 1e-3, resp
                SETS.append(dict(t=time.time(), sim=self.ID, resp=resp)); print('SetSTD', resp, flush=True)
                return r
            cls.SetSTDP = SetSTDP; cls._std_patched = True; n += 1
    assert n >= 1, 'no Simulation class found to patch'

def main():
    mode = sys.argv[1]
    if mode == 'v0':
        tag, sw, port = sys.argv[2], sys.argv[3], int(sys.argv[4]); assert sw in ('off', 'u0')
        out = HERE + 'runs/v0_%s/' % tag; os.makedirs(out, exist_ok=True)
        sys.path.insert(0, H + 'gaba_vm'); import run_vm as V
        V.HERE = out; V.H.PORT = port
        import BrainGenix.NES   # same (unpatched PythonClient) module dyn2.connect imports later
        add_route()
        if sw == 'u0': patch_client(dict(U=0.0, TauRec_ms=300.0))
        sys.argv = ['run_vm', 'V0p', '1.5', '1', 'none', 'api']; V.main()
        res = out + 'raw_V0p.json'
    else:
        design, sw = sys.argv[2], sys.argv[3]
        if sw == 'off': port = int(sys.argv[4]); cfg = None; tag = '%s_off' % design
        else: U, tau, port = float(sw), float(sys.argv[4]), int(sys.argv[5]); cfg = dict(U=U, TauRec_ms=tau); tag = '%s_U%g_T%g' % (design, U, tau)
        out = HERE + 'runs/p2_%s/' % tag; os.makedirs(out, exist_ok=True)
        for f in ('p2_CASC_s66666.npy', 'p2_E20_s66666.npy'):
            if not os.path.exists(out + f): os.symlink(H + 'math_tests/' + f, out + f)
        sys.path.insert(0, H + 'math_tests'); import p2_run as P2
        P2.HERE = out
        import run_pl   # loads the NES client module (run_exp -> patched client)
        add_route()
        if cfg: patch_client(cfg)
        sys.argv = ['p2_run', '66666', design, str(port)]; P2.main()
        res = out + 'rawP2_P2_%s_s66666.json' % design
    d = json.load(open(res)); d['std'] = dict(mode=mode, sw=sys.argv[3], setstd=SETS, port=port); json.dump(d, open(res, 'w'), separators=(',', ':'), default=float)
    if (mode == 'v0' and sw == 'u0') or (mode == 'p2' and cfg): assert len(SETS) >= 2, SETS
    print('STD_RUN_DONE', res, 'setstd', len(SETS), flush=True)

if __name__ == '__main__': main()
