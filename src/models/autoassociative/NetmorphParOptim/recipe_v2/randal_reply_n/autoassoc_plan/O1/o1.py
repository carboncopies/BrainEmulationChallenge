"""O-1 (plan section 5; sections 1.4 and 2): per-cell E/I table on H′1-3 (weight-1 models from R1), CAP-03 = 2.45 x B-05 mean per network
[John's proposal, not approved], CAP-03b removal lists (3 seeded draws per network), tester on main on grown and balanced versions.
Offline only, no NES. Usage: o1.py  -> O1/o1_results.json, O1/cap03b/<net>_draw<d>.json, O1/tester/<net>_{grown,draw<d>}/

Definitions (plan 1.4 rules):
- E_i  = summed AMPA g_peak (x weight 1) over all excitatory input pairs of pyramid i (Pyr->Pyr; interneurons are GABA only). NMDA reported.
- I_i  = summed GABA g_peak x weight 1 from interneurons (B-05 per cell).
- CAP-03 E_max = 2.45 x B-05 mean of that network (tester on main, R1 score). One network-wide value.
- CAP-03b: for each pyramid with E_i > E_max, its excitatory input pairs in seeded random order
  (RandomState(crc32('cap03b-<net>-draw<d>-cell<i>'))); remove whole pairs (all AMPA and NMDA receptors of the pair) until E_i <= E_max.
- Balanced NES copy (for later loads): W = 0 and STDP = 0 (none) on every receptor of a removed pair (R0: no prune route; W=0 alone revives under STDP).
- Balanced tester copy: the removed pairs' receptors deleted from a file copy (tester-only; io_nes counts W=0 receptors as contacts)."""
import sys, os, json, struct, zlib, shutil, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); AP = os.path.dirname(H); RN = os.path.dirname(AP)
TD = '/home/johnjose/BrainGenix/wt/bec-autoassoc/src/components/realism_tester'; sys.path.insert(0, TD)
from rt import io_nes
from realism_tester import cell_types_from
PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'; STEP1 = os.path.join(RN, 'randal_dec6/STEP1_ASSUMPTIONS_v4.json')
REC = io_nes.REC; RATIO = 2.45; NDRAW = 3
R1RUN = json.load(open(os.path.join(AP, 'R1/runs/r1_20261215-161104_fixed.json'))); R1S = json.load(open(os.path.join(AP, 'R1/runs/score_20261215-161104.json')))
FIELDS = ['SG', 'Sph', 'Cyl', 'Box', 'Comp', 'Rec', 'Neu', 'Reg', 'Circ']

def layout(path):
    b = open(path, 'rb').read(76); h = dict(zip(FIELDS, struct.unpack('<9Q', b[4:76])))
    off = 76 + 16 * h['SG'] + 40 * h['Sph'] + 64 * h['Cyl'] + 56 * h['Box'] + 32 * h['Comp']; return h, off
def recs(path):
    h, off = layout(path); r = np.array(np.memmap(path, dtype=REC, mode='r', offset=off, shape=(h['Rec'],)))
    fl = io_nes._neuron_flats(np.memmap(path, dtype='u1', mode='r'), off + REC.itemsize * h['Rec'], h); c2n = {}
    for i, n in enumerate(fl):
        for k in ('soma', 'dend', 'axon'):
            for cid in n[k]: c2n[int(cid)] = i
    pre = np.array([c2n[int(x)] for x in r['Src']]); post = np.array([c2n[int(x)] for x in r['Dst']]); return r, pre, post, h, off
def nes_balanced_copy(src, dst, pairs):
    """W=0, STDP=0 on every receptor (AMPA and NMDA) of the removed (pre, post) pairs. Returns receptors patched."""
    shutil.copyfile(src, dst); r, pre, post, h, off = recs(dst); mm = np.memmap(dst, dtype=REC, mode='r+', offset=off, shape=(h['Rec'],))
    sel = np.isin(pre * 1000 + post, [a * 1000 + b for a, b in pairs]) & (r['NT'] != 1); mm['W'][sel] = 0.0; mm['STDP'][sel] = 0; mm.flush(); del mm; return int(sel.sum())
def pruned_copy(src, dst, pairs):
    """tester-only: delete the receptors of the removed pairs; header Rec count updated; everything after the receptor block shifted."""
    r, pre, post, h, off = recs(src); sel = np.isin(pre * 1000 + post, [a * 1000 + b for a, b in pairs]) & (r['NT'] != 1)
    raw = open(src, 'rb').read(); end = off + REC.itemsize * h['Rec']; keep = r[~sel].copy(); keep['ID'] = np.arange(len(keep))
    hdr = bytearray(raw[:76]); h2 = dict(h); h2['Rec'] = int(len(keep)); hdr[4:76] = struct.pack('<9Q', *[h2[k] for k in FIELDS])
    open(dst, 'wb').write(bytes(hdr) + raw[76:off] + keep.tobytes() + raw[end:]); return int(sel.sum())
def tester(model, out, ctdir, name):
    os.makedirs(out, exist_ok=True)
    cmd = [PY, os.path.join(TD, 'realism_tester.py'), '--model', model, '--profile', 'ca3_verified', '--step1', STEP1, '--out', out, '--format', 'nes', '--cell-types', ctdir, '--name', name]
    p = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, REALISM_TESTER_DIR=TD)); open(os.path.join(out, 'tester.log'), 'w').write(p.stdout + p.stderr)
    res = json.load(open(os.path.join(out, 'results.json'))) if p.returncode == 0 else None
    if res is None: return dict(rc=p.returncode)
    m = res['models'][0]; met = m['metrics']; g = lambda k: (met.get(k) or {}).get('mean')
    return dict(rc=0, gates={s['id'] + ':' + str(s.get('metric')): dict(status=s['status'], value=s.get('value')) for s in m['step1'] if s['status'] in ('PASS', 'FAIL', 'REPORT')},
                pp_p=g('conn_prob.pyramidal.to.pyramidal'), pp_spp=g('syn_per_pair.pyramidal.to.pyramidal'), pi_p=g('conn_prob.pyramidal.to.interneuron'), ip_p=g('conn_prob.interneuron.to.pyramidal'))

OUT = dict(ratio=RATIO, ndraw=NDRAW, source_run='R1/runs/r1_20261215-161104_fixed.json', nets={})
os.makedirs(os.path.join(H, 'cap03b'), exist_ok=True); TMP = os.path.join(H, 'tmp'); os.makedirs(TMP, exist_ok=True)
for seed, X in sorted(R1RUN['seeds'].items()):
    nm = X['name']; path = X['model_w1']; nd = X['netmorph_dir']
    m = io_nes.load(path); ct = np.array(cell_types_from(nd, m.meta['cell_labels'])); r, pre, post, h, off = recs(path)
    P = np.where(ct == 'pyramidal')[0]; isP = ct == 'pyramidal'; isI = ct == 'interneuron'
    G = r['G'].astype(float); W = r['W'].astype(float); NT = r['NT']
    amp = (NT == 0) & isP[pre] & isP[post] & (pre != post); nmd = (NT == 2) & isP[pre] & isP[post] & (pre != post); gab = (NT == 1) & isI[pre] & isP[post]
    E = {int(i): 0.0 for i in P}; EN = dict(E); I = dict(E); NIN = {int(i): 0 for i in P}; pairG = {}; pairN = {}; pairS = {}
    for a, b, g in zip(pre[amp], post[amp], G[amp]): E[int(b)] += g; pairG[(int(a), int(b))] = pairG.get((int(a), int(b)), 0.0) + g; pairS[(int(a), int(b))] = pairS.get((int(a), int(b)), 0) + 1
    for a, b, g in zip(pre[nmd], post[nmd], G[nmd]): EN[int(b)] += g; pairN[(int(a), int(b))] = pairN.get((int(a), int(b)), 0.0) + g
    for a, b, g, w in zip(pre[gab], post[gab], G[gab], W[gab]): I[int(b)] += g * w
    for (a, b) in pairG: NIN[b] += 1
    b05 = [x for x in R1S['seeds'][nm]['gates_w1'] if x['id'] == 'B-05'][0]['value']; Emax = RATIO * b05
    assert abs(np.mean(list(I.values())) - b05) < 1e-3 * b05, ('B-05 mismatch', np.mean(list(I.values())), b05)
    Ev = np.array([E[i] for i in map(int, P)]); Iv = np.array([I[i] for i in map(int, P)]); ratio = Ev / np.maximum(Iv, 1e-9); Etot = Ev.sum()
    table = [dict(cell=int(i), label=m.meta['cell_labels'][int(i)] if m.meta.get('cell_labels') else None, E_ampa_nS=round(E[int(i)], 3), E_nmda_nS=round(EN[int(i)], 3), I_gaba_nS=round(I[int(i)], 3),
                  E_over_I=round(E[int(i)] / I[int(i)], 4) if I[int(i)] > 0 else None, n_exc_pairs=NIN[int(i)], over_Emax=E[int(i)] > Emax, Emax_i_nS=round(RATIO * I[int(i)], 3)) for i in P]
    over = [int(i) for i in P if E[int(i)] > Emax]
    percell_excess = float(np.maximum(Ev - RATIO * Iv, 0).sum())
    N = OUT['nets'][nm] = dict(seed=int(seed), model_w1=path, netmorph_dir=nd, n_pyr=int(len(P)), B05_mean_nS=b05, Emax_nS=round(Emax, 3),
                               E_stats=dict(median=float(np.median(Ev)), mean=float(Ev.mean()), p95=float(np.percentile(Ev, 95)), p99=float(np.percentile(Ev, 99)), max=float(Ev.max()), total=float(Etot)),
                               E_over_I=dict(median=float(np.median(ratio)), p90=float(np.percentile(ratio, 90)), max=float(ratio.max()), n_gt_2p45=int((ratio > RATIO).sum())),
                               cells_over_Emax=over, excess_over_Emax_nS=float(sum(E[i] - Emax for i in over)), excess_share=float(sum(E[i] - Emax for i in over) / Etot),
                               per_cell_alternative=dict(rule='E_max,i = 2.45 x I_i (report column, not the rule)', n_cells_over=int((Ev > RATIO * Iv).sum()), excess_nS=percell_excess, excess_share=percell_excess / Etot),
                               table=table, draws={})
    N['tester_grown'] = tester(path, os.path.join(H, 'tester', nm + '_grown'), nd, nm + '_grown')
    for d in range(1, NDRAW + 1):
        removed = []; after = {}
        for c in over:
            ins = sorted(a for (a, b) in pairG if b == c); rs = np.random.RandomState(zlib.crc32(('cap03b-%s-draw%d-cell%d' % (nm, d, c)).encode()) & 0x7fffffff)
            order = [ins[k] for k in rs.permutation(len(ins))]; e = E[c]
            for a in order:
                if e <= Emax: break
                removed.append(dict(pre=a, post=c, n_syn_ampa=pairS[(a, c)], ampa_nS=round(pairG[(a, c)], 4), nmda_nS=round(pairN.get((a, c), 0.0), 4))); e -= pairG[(a, c)]
            after[c] = round(e, 3)
        rm = sum(x['ampa_nS'] for x in removed); pairs = [(x['pre'], x['post']) for x in removed]
        L = dict(net=nm, draw=d, seed_rule="RandomState(crc32('cap03b-%s-draw%d-cell<i>'))" % (nm, d), Emax_nS=round(Emax, 3), model_src=os.path.basename(path), removed=removed,
                 E_after=after, n_pairs=len(removed), n_syn_ampa=int(sum(x['n_syn_ampa'] for x in removed)), ampa_removed_nS=round(rm, 3), share_of_total_E=rm / Etot,
                 nes_patch="W=0 and STDP=0 on every AMPA and NMDA receptor of each (pre, post) pair; apply to a copy of model_src before each load (o1.nes_balanced_copy)")
        json.dump(L, open(os.path.join(H, 'cap03b', '%s_draw%d.json' % (nm, d)), 'w'), indent=1)
        tp = os.path.join(TMP, '%s_draw%d_pruned' % (nm, d)); npr = pruned_copy(path, tp, pairs)
        chk = io_nes.load(tp, cell_types=list(ct)); E2 = np.zeros(len(ct)); sel = (np.asarray(chk.syn_sign) > 0) & isP[chk.syn_pre] & isP[chk.syn_post] & (chk.syn_pre != chk.syn_post)
        np.add.at(E2, chk.syn_post[sel], np.asarray(chk.syn_g)[sel] / 0.2)    # tester copy keeps W 0.2 on AMPA; /0.2 gives weight-1 g
        tres = tester(tp, os.path.join(H, 'tester', '%s_draw%d' % (nm, d)), nd, '%s_draw%d' % (nm, d))
        N['draws'][d] = dict(n_pairs=len(removed), n_syn_ampa=L['n_syn_ampa'], ampa_removed_nS=L['ampa_removed_nS'], share_of_total_E=L['share_of_total_E'], receptors_pruned_tester_copy=npr,
                             check_max_E_after_tester_copy=float(E2[P].max()), E_after_max=max(after.values()) if after else None, tester=tres)
        os.remove(tp)
        print(nm, 'draw', d, 'pairs', len(removed), 'AMPA nS', round(rm, 1), 'max E after', N['draws'][d]['check_max_E_after_tester_copy'], 'tester rc', tres.get('rc'), flush=True)
    # one NES-patch test copy (draw 1), verified then removed: balanced copies are made before each load from the lists
    L1 = json.load(open(os.path.join(H, 'cap03b', '%s_draw1.json' % nm))); tp = os.path.join(TMP, nm + '_nescopy_test')
    n = nes_balanced_copy(path, tp, [(x['pre'], x['post']) for x in L1['removed']]); r2, p2, q2, _, _ = recs(tp); key = set((x['pre'], x['post']) for x in L1['removed'])
    selp = np.array([(int(a), int(b)) in key for a, b in zip(p2, q2)]) & (r2['NT'] != 1)
    N['nes_patch_check'] = dict(receptors_patched=n, all_W0=bool((r2['W'][selp] == 0).all()), all_STDP0=bool((r2['STDP'][selp] == 0).all()), others_unchanged=bool((r2[~selp] == r[~selp]).all()))
    os.remove(tp)
    print(nm, 'B05', round(b05, 2), 'Emax', round(Emax, 1), 'over', over, 'excess share', round(N['excess_share'], 4), 'nes patch', N['nes_patch_check'], flush=True)
json.dump(OUT, open(os.path.join(H, 'o1_results.json'), 'w'), indent=1, default=float); print('OUT', os.path.join(H, 'o1_results.json'))
