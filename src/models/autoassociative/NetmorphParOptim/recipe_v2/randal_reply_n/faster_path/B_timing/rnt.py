"""rnt: reduced TIMING model of one assembly (17 members) WITH the real interneurons (20, IDs 96-115) of the grown model.
Generalised copy of nc_study/rn_nc.py `sim` (itself a copy of loopedwsp_scout/stability/rn.py; originals untouched):
  * per-cell parameter vectors (Vth, AT floor, Rm, Cm, fAHP, sAHP), so pyramids and interneurons can differ (NES patches pyramids only);
  * separate kinetics + onset delay for GABA (decay, delay are tuning knobs), AMPA/NMDA as the build (0.5/3, 2/100 ms, delay 1 ms);
  * true conductances from the saved model file (read-only): member->interneuron AMPA = 0.2 x G (unprogrammed, as run_pl leaves it),
    interneuron->member and interneuron->interneuron GABA = f x 0.2 x G (run_exp.program), member->member AMPA/NMDA = run_pl LH arm (FL.build_F, Hm 3);
  * optional Vm recording of members (for recovery-to-baseline).
Non-member pyramids are not simulated (as in rn; ~silent in stored runs). ADP not modelled (gaba_vm: ADP x0/x3 changed nothing).
Cell dynamics identical to rn.sim when the per-cell vectors equal rn's constants (checked by test_rnt.py)."""
import sys, json, numpy as np
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
for p in ('nc_study', 'gaba_vm', 'nmda_gaba_exp', 'fresh_learn', 'partial_cue', '../gaba_patch'):
    sys.path.insert(0, R + p)
NP, N = 96, 116
MDIR = '/home/johnjose/BrainGenix/wt/linefix-instance/out/Admonishing/Models/'
NMDA_CAP = 0.5612
def knorm(tr, td): tp = tr * td / (td - tr) * np.log(td / tr); return np.exp(-tp / td) - np.exp(-tp / tr)

# defaults = the grown model's neuron records (read from the file, identical for all pyramids / all interneurons except sAHP, ADP)
DEF = dict(Vrest=-70., Vth=-50., ATfloor=-50., Rm=100., Cm=100., refr=2., Vsp=30., EAHP=-90.,
           fahp=(2.5, 30., 3., 5.), sahp=(30., 300., 1., 2.), gaba=(0.5, 10.), gdelay=1.0, edelay=1.0)

_cache = {}
def build(key, f_gaba=1.0, w_pi=0.2, r=1.0):
    """matrices for assembly A17 of `key` (s66666 / s77777). Order: 17 members, then 20 interneurons. Returns dict."""
    ck = (key,)
    if ck not in _cache:
        import fllib as FL, run_exp as X
        from modelfile import neurons, RDT, comp2neuron
        A = json.load(open(R + 'partial_cue/alloc_b.json'))[key]['A17']
        net = FL.Net(key); Xm, info = FL.build_F(net, [A], 3.0)
        XA = Xm[np.ix_(A, A)].copy(); np.fill_diagonal(XA, 0)
        GA = net.G[np.ix_(A, A)].copy(); np.fill_diagonal(GA, 0)
        p = MDIR + X.O.MODELS[key]['model']; h, roff, nl = neurons(p, N); c2n = comp2neuron(nl)
        rec = np.memmap(p, dtype=RDT, mode='r', offset=roff, shape=(h['Rec'],))
        pre = np.array([c2n[int(x)] for x in rec['Src']]); post = np.array([c2n[int(x)] for x in rec['Dst']]); nt = np.array(rec['NT']); G = np.array(rec['G'], float)
        Gt = {t: np.zeros((N, N)) for t in (0, 1, 2)}
        for t in (0, 1, 2):
            m = nt == t; np.add.at(Gt[t], (pre[m], post[m]), G[m])
        ints = list(range(NP, N))
        _cache[ck] = dict(A=A, XA=XA, GA=GA, G_pi=Gt[0][np.ix_(A, ints)], G_ip=Gt[1][np.ix_(ints, A)], G_ii=Gt[1][np.ix_(ints, ints)],
                          GA_file=Gt[0][np.ix_(A, A)], GN_file=Gt[2][np.ix_(A, A)],
                          member_input=Xm[:, A].sum(0), file=p)
    c = _cache[ck]; n, ni = 17, N - NP; M = n + ni
    XA = np.zeros((M, M)); XN = np.zeros((M, M)); XG = np.zeros((M, M))
    XA[:n, :n] = c['XA']; XN[:n, :n] = np.minimum(r * c['XA'], NMDA_CAP * c['GA']); np.fill_diagonal(XN, 0)
    XA[:n, n:] = w_pi * c['G_pi']                      # member -> interneuron AMPA (no NMDA onto interneurons in the file)
    XG[n:, :n] = f_gaba * 0.2 * c['G_ip']; XG[n:, n:] = f_gaba * 0.2 * c['G_ii']; np.fill_diagonal(XG, 0)
    # per-pair conductance caps (NES Neuron.cpp:149: g_pair = min(g_peak_sum, w * g_peak_sum * kernel_sum)); NMDA programmed = min(r * AMPA, NMDA g_peak_sum)
    CA = np.zeros((M, M)); CN = np.zeros((M, M)); CG = np.zeros((M, M))
    CA[:n, :n] = c['GA_file']; CA[:n, n:] = c['G_pi']; CN[:n, :n] = c['GN_file']; CG[n:, :n] = c['G_ip']; CG[n:, n:] = c['G_ii']
    for C_ in (CA, CN, CG): np.fill_diagonal(C_, 0)
    XNs = np.zeros((M, M)); XNs[:n, :n] = np.minimum(r * c['XA'], c['GN_file']); np.fill_diagonal(XNs, 0)
    return dict(XA=XA, XN=XN, XG=XG, CA=CA, CN=CN, CG=CG, XNs=XNs, A=c['A'], npyr=n, nint=ni)

def cellvec(npyr, nint, pyr=None, inter=None):
    """per-cell parameter vectors; pyr / inter: dicts overriding DEF for that class (NES patches pyramids via model-file copy)."""
    M = npyr + nint; out = {}
    for k in ('Vth', 'ATfloor', 'Rm', 'Cm', 'refr'):
        v = np.full(M, DEF[k], float)
        if pyr and k in pyr: v[:npyr] = pyr[k]
        if inter and k in inter: v[npyr:] = inter[k]
        out[k] = v
    fp = (pyr or {}).get('fahp', DEF['fahp']); fi = (inter or {}).get('fahp', DEF['fahp'])
    sp = (pyr or {}).get('sahp', DEF['sahp'])
    out['fahp_g'] = np.r_[np.full(npyr, fp[2]), np.full(nint, fi[2])]; out['fahp_gmax'] = np.r_[np.full(npyr, fp[3]), np.full(nint, fi[3])]
    out['fahp_tau'] = (fp[0], fp[1]); assert fi[:2] == fp[:2] or inter is None or 'fahp' not in inter, 'fAHP kinetics shared'
    out['sahp_g'] = np.r_[np.full(npyr, sp[2]), np.zeros(nint)]; out['sahp_gmax'] = np.r_[np.full(npyr, sp[3]), np.zeros(nint)]; out['sahp_tau'] = (sp[0], sp[1])
    return out

def sim(XA, XN, XG, cues_list, cv, gaba=(0.5, 10.), edelay=1.0, gdelay=1.0, T=450., dt=0.05, reset='TOVM', Vreset=-55., record_v=0, std=None):
    """cues_list: per event [(t_ms, cell_index)]. cv: cellvec(). record_v: record Vm of the first record_v cells (every step).
    Returns raster (S, E, M) uint8 and Vm (S, E, record_v) float32 or None.  std=(U, tau_rec): optional Tsodyks-Markram depression on
    pyramid AMPA+NMDA outputs (reduced model only; NES build has none)."""
    M = XA.shape[0]; E = len(cues_list); S = int(round(T / dt)); gL = 1000. / cv['Rm']; Cm = cv['Cm']; Vth = cv['Vth']; ATf = cv['ATfloor']
    Vrest, EAHP, Vsp = DEF['Vrest'], DEF['EAHP'], DEF['Vsp']
    nfA, nfN, nfG = knorm(.5, 3.), knorm(2., 100.), knorm(gaba[0], gaba[1])
    fr_, fd_ = cv['fahp_tau']; sr_, sd_ = cv['sahp_tau']; nff, nfs = knorm(fr_, fd_), knorm(sr_, sd_)
    fg, fgm, sg, sgm = cv['fahp_g'][None], cv['fahp_gmax'][None], cv['sahp_g'][None], cv['sahp_gmax'][None]
    dA = (np.exp(-dt / 3.), np.exp(-dt / .5)); dN = (np.exp(-dt / 100.), np.exp(-dt / 2.)); dG = (np.exp(-dt / gaba[1]), np.exp(-dt / gaba[0]))
    dFd, dFr, dSd, dSr = np.exp(-dt / fd_), np.exp(-dt / fr_), np.exp(-dt / sd_), np.exp(-dt / sr_)
    z = lambda: np.zeros((E, M)); sAd, sAr, sNd, sNr, sGd, sGr, fAd, fAr, sSd, sSr = [z() for _ in range(10)]
    V = np.full((E, M), Vrest); h = np.ones((E, M)); fl = np.tile(ATf, (E, 1)).astype(float); tl = np.full((E, M), -1e9); done = np.ones((E, M), bool); vr = np.tile(Vth, (E, 1)).astype(float)
    ndE, ndG = int(round(edelay / dt)), int(round(gdelay / dt)); L = max(ndE, ndG) + 2
    bufE = np.zeros((L, E, M)); bufS = np.zeros((L, E, M)); raster = np.zeros((S, E, M), np.uint8)
    vm = np.zeros((S, E, record_v), np.float32) if record_v else None
    npyr = int((cv['sahp_g'] > 0).sum()) if std else 0
    if std: U_, trec_ = std; x = np.ones((E, M)); drec = dt / trec_
    cue_at = {}
    for e, cl in enumerate(cues_list):
        for (t, m) in cl: cue_at.setdefault(int(round(t / dt)), []).append((e, m))
    decay_m = np.exp(-dt * 0)  # placeholder (kept for readability)
    for k in range(S):
        t = k * dt
        if k >= ndE:
            sd = bufE[(k - ndE) % L]
            if sd.any(): ia = sd @ XA; inn = sd @ XN; sAd += ia; sAr += ia; sNd += inn; sNr += inn
        if k >= ndG:
            sg_ = bufS[(k - ndG) % L]
            if sg_.any(): ig = sg_ @ XG; sGd += ig; sGr += ig
        if std: x += (1. - x) * drec
        sAd *= dA[0]; sAr *= dA[1]; sNd *= dN[0]; sNr *= dN[1]; sGd *= dG[0]; sGr *= dG[1]; fAd *= dFd; fAr *= dFr; sSd *= dSd; sSr *= dSr
        gA = (sAd - sAr) / nfA; gN = (sNd - sNr) / nfN; gI = (sGd - sGr) / nfG
        gf = np.minimum(fg * (fAd - fAr) / nff, fgm); gs = np.minimum(sg * (sSd - sSr) / nfs, sgm)
        B = 1. / (1. + 0.33 * np.exp(-0.062 * V)); gNB = gN * B
        gt = gL + gf + gs + gA + gNB + gI
        Vinf = (gL * Vrest + (gf + gs) * EAHP + gI * (-70.)) / gt
        V = Vinf + (V - Vinf) * np.exp(-dt * gt / Cm)
        h += (1 - h) * dt / 50.; fl = ATf + (fl - ATf) * np.exp(-dt / 500.)
        thr = np.maximum(Vth + 10. * (1 - h), fl)
        ok = t >= tl + cv['refr']
        rel = ok & ~done; V = np.where(rel, vr, V); done = done | rel
        spk = ok & (V >= thr)
        if k in cue_at:
            for (e, m) in cue_at[k]: spk[e, m] = True
        if record_v: vm[k] = V[:, :record_v]
        if spk.any():
            vr = np.where(spk, (np.minimum(V, Vth) if reset == 'TOVM' else Vreset), vr)
            tl = np.where(spk, t, tl); V = np.where(spk, Vsp, V); done = np.where(spk, False, done); h = np.where(spk, h - 0.2, h); fl = np.where(spk, fl + 1., fl)
            fAd += spk; fAr += spk; sSd += spk; sSr += spk; raster[k] = spk
            if std:
                out = np.where(spk, x, 0.); out[:, npyr:] = spk[:, npyr:]; bufE[k % L] = out
                x = np.where(spk & (np.arange(M) < npyr)[None], x * (1. - U_), x)
            else: bufE[k % L] = spk
            bufS[k % L] = spk
            if record_v: vm[k] = np.where(spk[:, :record_v], Vsp, vm[k])
        else:
            bufE[k % L] = 0; bufS[k % L] = 0
    return raster, vm

def events_for(key, A, kinds=('full', 'p75', 'p50', 'p25', 'p1')):
    """the run_pl cue sets (same RNG key as the NES runs) for the member events; unrelated cues hit non-members only -> not simulated."""
    import run_pl as PL
    ev, _ = PL.make_events(A, key); idx = {c: i for i, c in enumerate(A)}; out, meta = [], []
    for e in ev:
        if e['kind'] not in kinds: continue
        out.append([(t - e['t'] + 5.0, idx[c]) for (t, c) in e['cues']]); meta.append(dict(kind=e['kind'], cue=[idx[c] for c in e['cue']], t=5.0, label=e['label']))
    return out, meta

ADP = (20., 200., 0.3, 2.0, -20.)   # rise, decay, g_peak, saturation multiplier, E_ADP (pyramids; interneurons ADP_g 0) - model file
def sim2(b, cues_list, cv, gaba=(0.5, 10.), edelay=1.0, gdelay=1.0, T=450., dt=0.1, reset='TOVM', Vreset=-55., record_v=0, adp=True, std=None):
    """NES-faithful variant (LIFCNeuron.cpp / Neuron.cpp of nes-linefix):
    * per-pair conductance cap: g_ij = min(C_ij, X_ij * k_j(t)) with k_j the presynaptic peak-normalised kernel sum (NMDA: min(C, B(V_i) X k_j));
    * ADP on pyramids (ADPCLIP: min(g_peak k, g_peak * satmult)), E_ADP -20 mV;
    * adaptive-threshold floor relaxes toward Vth (line 338), starts at cv['ATfloor'].
    b: dict from build(). std=(U, tau_rec): optional depression of pyramid AMPA/NMDA output (reduced model only).
    Returns raster (S, E, M) uint8, Vm (S, E, record_v) or None."""
    XA, XN, XG, CA, CN, CG = b['XA'], b['XNs'], b['XG'], b['CA'], b['CN'], b['CG']; n = b['npyr']; M = XA.shape[0]
    E = len(cues_list); S = int(round(T / dt)); gL = 1000. / cv['Rm']; Cm = cv['Cm']; Vth = cv['Vth']
    Vrest, EAHP, Vsp = DEF['Vrest'], DEF['EAHP'], DEF['Vsp']
    nfA, nfN, nfG = knorm(.5, 3.), knorm(2., 100.), knorm(gaba[0], gaba[1])
    fr_, fd_ = cv['fahp_tau']; sr_, sd_ = cv['sahp_tau']; nff, nfs = knorm(fr_, fd_), knorm(sr_, sd_); nfD = knorm(ADP[0], ADP[1])
    fg, fgm, sg, sgm = cv['fahp_g'][None], cv['fahp_gmax'][None], cv['sahp_g'][None], cv['sahp_gmax'][None]
    dg = np.r_[np.full(n, ADP[2] if adp else 0.), np.zeros(M - n)][None]; dgm = dg * ADP[3]
    ex = lambda tau: np.exp(-dt / tau)
    dA, dN, dG = (ex(3.), ex(.5)), (ex(100.), ex(2.)), (ex(gaba[1]), ex(gaba[0]))
    dF, dS, dD = (ex(fd_), ex(fr_)), (ex(sd_), ex(sr_)), (ex(ADP[1]), ex(ADP[0]))
    z = lambda m=M: np.zeros((E, m))
    kAd, kAr, kNd, kNr = z(n), z(n), z(n), z(n); kGd, kGr = z(M - n), z(M - n)     # presynaptic kernels: AMPA/NMDA from members, GABA from interneurons
    fAd, fAr, sSd, sSr, aDd, aDr = z(), z(), z(), z(), z(), z()
    XA_p, CA_p, XN_p, CN_p = XA[:n], CA[:n], XN[:n, :n], CN[:n, :n]; XG_p, CG_p = XG[n:], CG[n:]
    V = np.full((E, M), Vrest); h = np.ones((E, M)); fl = np.tile(cv['ATfloor'], (E, 1)).astype(float); tl = np.full((E, M), -1e9); done = np.ones((E, M), bool); vr = np.tile(Vth, (E, 1)).astype(float)
    ndE, ndG = int(round(edelay / dt)), int(round(gdelay / dt)); L = max(ndE, ndG) + 2
    bufE = np.zeros((L, E, n)); bufG = np.zeros((L, E, M - n)); raster = np.zeros((S, E, M), np.uint8)
    vm = np.zeros((S, E, record_v), np.float32) if record_v else None
    if std: U_, trec_ = std; x = np.ones((E, n)); drec = dt / trec_
    cue_at = {}
    for e, cl in enumerate(cues_list):
        for (t, m) in cl: cue_at.setdefault(int(round(t / dt)), []).append((e, m))
    act = 0   # steps since last activity in any trace (skip synaptic sums when all traces are ~0)
    for k in range(S):
        t = k * dt
        if k >= ndE:
            sd = bufE[(k - ndE) % L]
            if sd.any(): kAd += sd; kAr += sd; kNd += sd; kNr += sd; act = 0
        if k >= ndG:
            sg_ = bufG[(k - ndG) % L]
            if sg_.any(): kGd += sg_; kGr += sg_; act = 0
        if std: x += (1. - x) * drec
        kAd *= dA[0]; kAr *= dA[1]; kNd *= dN[0]; kNr *= dN[1]; kGd *= dG[0]; kGr *= dG[1]
        fAd *= dF[0]; fAr *= dF[1]; sSd *= dS[0]; sSr *= dS[1]; aDd *= dD[0]; aDr *= dD[1]
        B = 1. / (1. + 0.33 * np.exp(-0.062 * V))
        if act < int(1500 / dt):
            kA = (kAd - kAr) / nfA; kN = (kNd - kNr) / nfN; kG = (kGd - kGr) / nfG
            gA = np.minimum(CA_p[None], XA_p[None] * kA[:, :, None]).sum(1)
            gNB = np.zeros((E, M)); gNB[:, :n] = np.minimum(CN_p[None], B[:, None, :n] * XN_p[None] * kN[:, :, None]).sum(1)
            gI = np.minimum(CG_p[None], XG_p[None] * kG[:, :, None]).sum(1)
            act += 1
        else:
            gA = gNB = gI = 0.
        gf = np.minimum(fg * (fAd - fAr) / nff, fgm); gs = np.minimum(sg * (sSd - sSr) / nfs, sgm); gd = np.minimum(dg * (aDd - aDr) / nfD, dgm)
        gt = gL + gf + gs + gd + gA + gNB + gI
        Vinf = (gL * Vrest + (gf + gs) * EAHP + gd * ADP[4] + gI * (-70.)) / gt
        V = Vinf + (V - Vinf) * np.exp(-dt * gt / Cm)
        h += (1 - h) * dt / 50.; fl = fl - dt * (fl - Vth) / 500.
        thr = np.maximum(Vth + 10. * (1 - h), fl)
        ok = t >= tl + cv['refr']
        rel = ok & ~done; V = np.where(rel, vr, V); done = done | rel
        spk = ok & (V >= thr)
        if k in cue_at:
            for (e, m) in cue_at[k]: spk[e, m] = True
        if record_v: vm[k] = V[:, :record_v]
        if spk.any():
            vr = np.where(spk, (np.minimum(V, Vth) if reset == 'TOVM' else Vreset), vr)
            tl = np.where(spk, t, tl); V = np.where(spk, Vsp, V); done = np.where(spk, False, done); h = np.where(spk, h - 0.2, h); fl = np.where(spk, fl + 1., fl)
            fAd += spk; fAr += spk; sSd += spk; sSr += spk; aDd += spk; aDr += spk; raster[k] = spk
            sp = spk[:, :n].astype(float)
            if std: bufE[k % L] = np.where(spk[:, :n], x, 0.); x = np.where(spk[:, :n], x * (1. - U_), x)
            else: bufE[k % L] = sp
            bufG[k % L] = spk[:, n:]
            if record_v: vm[k] = np.where(spk[:, :record_v], Vsp, vm[k])
            act = 0
        else:
            bufE[k % L] = 0; bufG[k % L] = 0
    return raster, vm
