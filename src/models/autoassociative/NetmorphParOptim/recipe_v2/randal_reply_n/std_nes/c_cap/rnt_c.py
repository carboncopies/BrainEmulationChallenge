"""rnt_c: faster_path/B_timing/rnt.py (imported, unchanged) + what job c needs:
  * build_c(key, Y, r): rnt.build with the 17x17 member AMPA block replaced by a design Y (NMDA = min(r*Y, file NMDA g_peak), as rnt.build);
  * sim3 = copy of rnt.sim2 where STD can be AMPA-only (std_nmda=False, as the NES nes-std-local patch: Receptors ["AMPA"]); NMDA then uses
    the undepressed spike train. With std=None sim3 == sim2 (checked in validate.py).
  * events_key(key, A, cuekey): run_pl cue sets for any cue key (M2025- = stored NES runs; new keys for screening / NES verification)."""
import sys, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/faster_path/B_timing')
import rnt
from rnt import knorm, DEF, ADP

def build_c(key, Y=None, r=1.0, stress=1.0):
    b = dict(rnt.build(key)); n = b['npyr']
    b['XA'] = b['XA'].copy(); b['XNs'] = b['XNs'].copy()
    if Y is not None:
        Y = np.array(Y, float); np.fill_diagonal(Y, 0); b['XA'][:n, :n] = Y
        b['XNs'][:n, :n] = np.minimum(r * Y, b['CN'][:n, :n])
    if stress != 1.0: b['XA'][:n, :n] *= stress; b['XNs'][:n, :n] *= stress
    return b

def events_key(key, A, cuekey, kinds=('full', 'p75', 'p50', 'p25', 'p1'), A17=None):
    """A = member list used for the cue draw (run_pl.make_events); A17 = simulated cell order (default A)."""
    import run_pl as PL
    ev, _ = PL.make_events(A, cuekey + key); idx = {c: i for i, c in enumerate(A17 or A)}; out, meta = [], []
    for e in ev:
        if e['kind'] not in kinds: continue
        out.append([(t - e['t'] + 5.0, idx[c]) for (t, c) in e['cues']]); meta.append(dict(kind=e['kind'], cue=[idx[c] for c in e['cue']], t=5.0, label=e['label']))
    return out, meta

def random_events(n_per, seed, members=tuple(range(17))):
    """random cue subsets from `members` (indices), sizes as run_pl (ceil 75%, ceil 50%, floor 25%, 1); cue spread 1.5 ms as run_pl.cue_times_lin"""
    rs = np.random.RandomState(seed); out, meta = [], []; k = len(members)
    kinds = (('p75', int(np.ceil(0.75 * k))), ('p50', int(np.ceil(0.5 * k))), ('p25', int(np.floor(0.25 * k))), ('p1', 1))
    for kind, m in kinds:
        for _ in range(n_per):
            c = sorted(int(x) for x in rs.choice(members, m, replace=False)); out.append([(5.0 + (1.5 * i / (m - 1) if m > 1 else 0.), cc) for i, cc in enumerate(c)]); meta.append(dict(kind=kind, cue=c, t=5.0))
    return out, meta

def sim3(b, cues_list, cv, gaba=(0.5, 10.), edelay=1.0, gdelay=1.0, T=450., dt=0.1, reset='TOVM', Vreset=-55., adp=True, std=None, std_nmda=False):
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
    kAd, kAr, kNd, kNr = z(n), z(n), z(n), z(n); kGd, kGr = z(M - n), z(M - n)
    fAd, fAr, sSd, sSr, aDd, aDr = z(), z(), z(), z(), z(), z()
    XA_p, CA_p, XN_p, CN_p = XA[:n], CA[:n], XN[:n, :n], CN[:n, :n]; XG_p, CG_p = XG[n:], CG[n:]
    V = np.full((E, M), Vrest); h = np.ones((E, M)); fl = np.tile(cv['ATfloor'], (E, 1)).astype(float); tl = np.full((E, M), -1e9); done = np.ones((E, M), bool); vr = np.tile(Vth, (E, 1)).astype(float)
    ndE, ndG = int(round(edelay / dt)), int(round(gdelay / dt)); L = max(ndE, ndG) + 2
    bufA = np.zeros((L, E, n)); bufN = np.zeros((L, E, n)); bufG = np.zeros((L, E, M - n)); raster = np.zeros((S, E, M), np.uint8)
    if std: U_, trec_ = std; x = np.ones((E, n)); drec = dt / trec_
    cue_at = {}
    for e, cl in enumerate(cues_list):
        for (t, m) in cl: cue_at.setdefault(int(round(t / dt)), []).append((e, m))
    act = 0
    for k in range(S):
        t = k * dt
        if k >= ndE:
            sa = bufA[(k - ndE) % L]; sn = bufN[(k - ndE) % L]
            if sa.any() or sn.any(): kAd += sa; kAr += sa; kNd += sn; kNr += sn; act = 0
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
        if spk.any():
            vr = np.where(spk, (np.minimum(V, Vth) if reset == 'TOVM' else Vreset), vr)
            tl = np.where(spk, t, tl); V = np.where(spk, Vsp, V); done = np.where(spk, False, done); h = np.where(spk, h - 0.2, h); fl = np.where(spk, fl + 1., fl)
            fAd += spk; fAr += spk; sSd += spk; sSr += spk; aDd += spk; aDr += spk; raster[k] = spk
            sp = spk[:, :n].astype(float)
            if std:
                rel_ = np.where(spk[:, :n], x, 0.); bufA[k % L] = rel_; bufN[k % L] = rel_ if std_nmda else sp
                x = np.where(spk[:, :n], x * (1. - U_), x)
            else: bufA[k % L] = sp; bufN[k % L] = sp
            bufG[k % L] = spk[:, n:]
            act = 0
        else:
            bufA[k % L] = 0; bufN[k % L] = 0; bufG[k % L] = 0
    return raster

WC = 30.0
def score(raster, meta, dt=0.1, n=17, members=None):
    """per event: complete (all uncued members spike within 30 ms of cue onset), end (no member spike >= 100 ms after onset), recruit (any uncued member within 30 ms),
    any_uncued (any uncued member spike at all in the window). Same windows as analyze_nr (members only; non-members are not simulated)."""
    rows = []
    for e, m in enumerate(meta):
        mem = list(range(n)) if members is None else list(members); nonm = [j for j in range(n) if j not in mem]
        r = raster[:, e, :n]; t0 = int(round(m['t'] / dt)); w = int(round(WC / dt)); cue = set(m['cue'])
        unc = [j for j in mem if j not in cue]
        fired_w = r[t0:t0 + w].any(0)
        comp = all(fired_w[j] for j in unc); rec = any(fired_w[j] for j in unc)
        late = r[t0 + int(round(100 / dt)):].any()
        spikes = np.where(r[t0:].any(1))[0]
        rows.append(dict(kind=m['kind'], complete=bool(comp), end=not bool(late), ce=bool(comp and not late), recruit=bool(rec), any_uncued=bool(r[t0:, unc].any()),
                         last_ms=float(spikes[-1] * dt) if len(spikes) else 0.0, per_member=float(r[t0:, mem].sum() / len(mem)),
                         dropped_spiked=bool(r[t0:, nonm].any()) if nonm else False))
    return rows

def summary(rows):
    def c(kind, key): x = [r for r in rows if r['kind'] == kind]; return (sum(r[key] for r in x), len(x))
    return dict(p75_ce=c('p75', 'ce'), p50_ce=c('p50', 'ce'), p75_comp=c('p75', 'complete'), p50_comp=c('p50', 'complete'), p25_recruit=c('p25', 'recruit'), p1_recruit=c('p1', 'recruit'),
                p25_any=c('p25', 'any_uncued'), p1_any=c('p1', 'any_uncued'), full_ce=c('full', 'ce'))

def default_cv(): return rnt.cellvec(17, 20)
