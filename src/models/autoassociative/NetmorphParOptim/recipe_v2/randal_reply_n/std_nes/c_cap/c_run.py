#!/usr/bin/env python3
"""Job c NES runner (PREREGISTRATION_cap.md). usage: c_run.py SEED FAM T4 C U TAU SCALE PORT   (FAM F | P; C '-' for P; SCALE 1 | 0.95 | 1.05)
Unchanged partial_cue/run_pl.py path (as math_tests/p2_run.py) with:
  * arm_matrix: LH arm Xm (built on A17) with the 17x17 block replaced by the design (design_c.make) and the non-member -> member background
    scaled where the cap needs it (design_c.background); SCALE multiplies both (clipped at the box: <= min(G, 6.86), background <= G);
  * members = A17 minus dropped cells (alloc copy in the run folder, key 'A17' holds the member list run_pl reads);
  * NEW cue key 'M2025b-' (never used before), 9,000 ms spacing;
  * STD via std_nes/std_run.py helpers (route registration + SetSTD after every SetSTDP; AMPA only).
Writes runs/<tag>/rawC_<tag>.json. The simulation is deleted in run_pl's finally."""
import sys, os, json, shutil, numpy as np
H = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; HERE = H + 'std_nes/c_cap/'
sys.path.insert(0, HERE); sys.path.insert(0, H + 'std_nes')
import design_c as DC, std_run as SR
CUEKEY = 'M2025b-'; SPACING = 9000.0; DROP = {66666: (), 77777: (0,)}

def main():
    seed, fam, T4, c, U, tau, scale, port = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]), sys.argv[4], float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]), int(sys.argv[8])
    c = None if c == '-' else float(c); key = 's%d' % seed
    S, Z, Xbg = DC.make(seed, fam, T4, c, DROP[seed]); A17 = S['A']; kp = S['keep']; members = [A17[j] for j in kp]
    G17 = S['G']; Gbg = S['net'].G[np.ix_(S['non'], A17)]
    if scale != 1.0:
        Z = np.minimum(Z * scale, np.minimum(G17, 6.86)); Xbg = np.minimum(Xbg * scale, Gbg)
    tag = '%s_T%g_c%s_U%g_T%g_x%g_s%d' % (fam, T4, '-' if c is None else '%g' % c, U, tau, scale, seed)
    NMOUT = float(os.environ.get('C_NMOUT', '0'))   # DEVIATIONS C4 (exploratory): member -> non-member pyramid AMPA at NMOUT * G (0 = as built)
    if NMOUT: tag += '_m%g' % NMOUT
    run_dir = HERE + 'runs/%s/' % tag; os.makedirs(run_dir, exist_ok=True); out_json = run_dir + 'rawC_%s.json' % tag
    assert not os.path.exists(out_json), out_json
    al = json.load(open(H + 'partial_cue/alloc_b.json')); al[key] = dict(al[key]); al[key]['A17'] = members; json.dump(al, open(run_dir + 'alloc_b.json', 'w'))
    import run_pl as M
    SR.add_route(); SR.patch_client(dict(U=U, TauRec_ms=tau))
    M.X.PORT = port; M.HERE = run_dir; M.SP = SPACING
    orig_make = M.make_events; M.make_events = lambda A, k: orig_make(A, CUEKEY + k)
    import fllib as FL
    def arm_matrix(net, A, a):
        assert list(A) == members
        Xm, info = FL.build_F(net, [A17], 3.0); X = Xm.copy()
        X[np.ix_(A17, A17)] = Z; X[np.ix_(S['non'], A17)] = Xbg
        if NMOUT: X[np.ix_(A17, S['non'])] = np.minimum(X[np.ix_(A17, S['non'])], NMOUT * net.G[np.ix_(A17, S['non'])])
        ins = X.sum(0)
        info = dict(info); info.update(design=tag, rho=float(np.max(np.abs(np.linalg.eigvals(Z[np.ix_(kp, kp)])))), member_input={str(m): float(ins[m]) for m in members},
                                       max_member_input=float(max(ins[m] for m in members)), dropped=[A17[d] for d in S['drop']], scale=scale)
        arm_matrix.info = info; return X, info
    M.arm_matrix = arm_matrix
    sys.argv = ['run', str(seed), 'LH', '1', '1']; M.main()
    d = json.load(open(run_dir + 'rawB_s%d_LH_r1_f1.json' % seed)); assert abs(d['events'][1]['t'] - d['events'][0]['t'] - SPACING) < 1e-6
    d.update(design='LH', wdesign=tag, spacing_ms=SPACING, neuron_arm='N0', cue_key=CUEKEY + key, members=members, dropped=arm_matrix.info['dropped'], scale=scale,
             eigen=dict(eig_rho=arm_matrix.info['rho']), nmout=NMOUT, design_info={k: v for k, v in arm_matrix.info.items() if k != 'hubs'}, std=dict(U=U, tau=tau, setstd=SR.SETS), api_port=port)
    assert len(SR.SETS) >= 2
    json.dump(d, open(out_json, 'w'), separators=(',', ':'), default=float); print('wrote', out_json, 'max_member_input', d['flags']['max_member_input'], 'over', d['flags']['members_over_3T'], flush=True)

if __name__ == '__main__': main()
