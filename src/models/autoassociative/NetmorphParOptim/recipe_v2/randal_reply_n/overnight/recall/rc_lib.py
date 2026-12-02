#!/usr/bin/env python3
"""W2 general recall library (overnight plan sections 3-5). Network-agnostic: ids come from a network spec, never assumed 0-95.
No NES source change, no STD (Simulation/SetSTD is never sent). Pure functions; the NES calls are in rc_run.py.
Design (JSON): T (nS, equal-input block), a (Pyr->Int AMPA, x G), b (Int->Pyr GABA, x G), n_sel + rank_lo (interneuron subset by member drive),
               gaba (bool), b_nm (optional: every int -> non-member pyramid at b_nm x G), int_floor (bool), r_nmda (default 1.0)."""
import json, zlib, hashlib, numpy as np
CAP = 6.86; INCAP = 49.5; T0 = 20.0; SP = 3000.0

def design_hash(d):
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]

def asbuilt(c0, t, p, q):
    w, g = c0[t][(p, q)]; return min(1.0, w) * g

def member_block(c0, pyr, members, T, r_nmda=1.0):
    """equal-input block E(T) (ADDENDUM 1): every present member->member AMPA pair gets c = min(6.86, c*) with c* water-filled so the member AMPA input = T
    (a pair may exceed its own G: AMPA reads back exactly above G, see ampa_clip_check.py; NMDA = min(r x AMPA, own NMDA G), clipped by the setter).
    49.5 nS cap, STRICTER reading: per member AMPA + NMDA (as programmed; background AMPA and NMDA as built) <= 49.5 (AMPA alone is then also <= 49.5).
    Background non-member AMPA is lowered toward 0.5x as built (the 0.1 G floor) first; then the member block is scaled by one factor s.
    returns plist [(pre, post, nS, G)] (pairs that differ from as built), nmda [(pre, post, nS)], report."""
    M = set(members); P = set(pyr); plist = []; rep = {}; rep_nbg = []
    for j in sorted(M):
        pre = [i for i in sorted(M) if i != j and (i, j) in c0[1] and c0[1][(i, j)][1] > 0]
        bg = [(i, q) for (i, q) in c0[1] if q == j and i in P and i not in M]
        d = len(pre); lo_c, hi_c = 0.0, CAP
        for _ in range(60):
            c_ = (lo_c + hi_c) / 2
            if c_ * d <= T: lo_c = c_
            else: hi_c = c_
        c_star = lo_c if d else 0.0; wi = {i: min(CAP, c_star) for i in pre}
        bg_ab = {k: asbuilt(c0, 1, *k) for k in bg}; bg_tot = sum(bg_ab.values())
        nbg_pairs = [(p, q) for (p, q) in c0[3] if q == j and not (p in M and p != j)]   # NMDA from non-members (and self-excluded); member->j NMDA is the block's
        nmda_bg = sum(asbuilt(c0, 3, *k) for k in nbg_pairs)
        nm_of = lambda s: sum(min(r_nmda * s * wi[i], c0[3][(i, j)][1]) for i in pre if (i, j) in c0[3])
        strict = lambda s, fb: s * sum(wi.values()) + fb * bg_tot + nm_of(s) + fb * nmda_bg
        fbg = 1.0; s = 1.0
        if strict(1.0, 1.0) > INCAP:                                  # no 0.1 G floor (ADDENDUM 3): background AMPA + NMDA scaled uniformly, f >= 0.01 (every contact stays > 0)
            if strict(1.0, 0.01) <= INCAP:
                lo, hi = 0.01, 1.0
                for _ in range(60):
                    m = (lo + hi) / 2
                    if strict(1.0, m) <= INCAP: lo = m
                    else: hi = m
                fbg = lo
            else:
                fbg = 0.01; lo, hi = 0.0, 1.0
                for _ in range(60):
                    m = (lo + hi) / 2
                    if strict(m, 0.01) <= INCAP: lo = m
                    else: hi = m
                s = lo
        for i in pre: plist.append((i, j, round(wi[i] * s, 6), c0[1][(i, j)][1]))
        if fbg < 1.0:
            for (i, q), v in bg_ab.items(): plist.append((i, q, round(v * fbg, 6), c0[1][(i, q)][1]))
        if fbg < 1.0: rep_nbg += [(p, q, fbg * asbuilt(c0, 3, p, q)) for (p, q) in nbg_pairs]
        a_in = s * sum(wi.values()) + fbg * bg_tot
        rep[str(j)] = dict(d=d, c=round(c_star * s, 4), n_pairs_above_G=sum(1 for i in pre if wi[i] * s > c0[1][(i, j)][1] + 1e-9), member_ampa_in=round(s * sum(wi.values()), 2), T_eff=round(s * sum(wi.values()), 2),
                           ampa_total=round(a_in, 2), nmda_total=round(nm_of(s) + nmda_bg, 2), ampa_plus_nmda=round(strict(s, fbg), 2), bg_factor=round(fbg, 4), member_scaled=round(s, 4))
    nm = [(p, q, min(r_nmda * v, c0[3][(p, q)][1])) for p, q, v, g in plist if (p, q) in c0[3] and p in M and q in M and v > 0]
    nm += rep_nbg
    return plist, nm, rep

def eligible_ints(c0, pyr, members, ints):
    """interneurons whose non-member AMPA input at the 0.5x floor (0.1 G) is < 49.5 nS, so the per-cell cap can be met by programming. Others (grown with 68-170 nS as built at p 0.86)
    are NOT programmed and are reported as over the cap as built (cap violated by the growth, not by our weights)."""
    P = set(pyr); M = set(members); ok = []; bad = {}
    for j in ints:
        nm = sum(asbuilt(c0, 1, p, q) for (p, q) in c0[1] if q == j and p in P and p not in M)
        if 0.5 * nm < INCAP - 1.0: ok.append(j)
        else: bad[j] = round(nm, 1)
    return ok, bad

def drive_rank(c0, members, ints):
    M = set(members); dr = {i: sum(c0[1][(p, q)][1] for (p, q) in c0[1] if q == i and p in M) for i in ints}
    return sorted(ints, key=lambda i: -dr[i]), dr

def inhibition(c0, pyr, ints, members, sel, a, b, gaba_on, b_nm=None, int_floor=True):
    """Pyr->Int AMPA (members -> selected ints at min(a G, CAP), per-int total excitatory input <= INCAP) and Int->Pyr GABA (selected ints -> every pyramid at min(b G, CAP),
    no per-cell GABA cap under Q5; total reported). Ablation: EVERY GABA pair (incl. Int->Int) programmed to 0.
    returns ampa [(pre,post,nS,G)], gaba [(pre,post,nS)], report."""
    M = set(members); P = set(pyr); ampa = []; rep = {}
    for j in sel:
        nmp = [(p, q) for (p, q) in c0[1] if q == j and p in P and p not in M]
        mp = [(p, min(a * c0[1][(p, q)][1], CAP), c0[1][(p, q)][1]) for (p, q) in c0[1] if q == j and p in M]
        tot = sum(x[1] for x in mp); nm_ab = sum(asbuilt(c0, 1, p, q) for p, q in nmp); nm_used = nm_ab; room = max(INCAP - nm_ab, 0.0)
        if int_floor and tot > room:
            fl = sum(0.5 * asbuilt(c0, 1, p, q) for p, q in nmp); target = max(fl, INCAP - tot); lo, hi = 0.5, 1.0
            for _ in range(60):
                m = (lo + hi) / 2
                if m * nm_ab <= target: lo = m
                else: hi = m
            for p, q in nmp: ampa.append((p, j, round(lo * asbuilt(c0, 1, p, q), 6), c0[1][(p, q)][1]))
            nm_used = lo * nm_ab; room = max(INCAP - nm_used, 0.0)
        f = min(1.0, room / tot) if tot > 0 else 1.0
        for p, cond, g in mp: ampa.append((p, j, round(cond * f, 6), g))
        rep['int%d' % j] = dict(member_in=round(tot * f, 2), nonmember_in=round(nm_used, 2), nonmember_asbuilt=round(nm_ab, 2), scaled=round(f, 4), n_member_pairs=len(mp), total=round(tot * f + nm_used, 2))
    gaba = {}
    S = set(sel)
    if gaba_on:
        for (p, q), (w, g) in c0[2].items():
            if p in S and q in P: gaba[(p, q)] = min(b, 1.0) * g if min(b, 1.0) * g <= CAP else CAP   # weight <= 1 x G (checked on NES: larger b is clipped)
        if b_nm:
            for (p, q), (w, g) in c0[2].items():
                if q in P and q not in M: gaba[(p, q)] = min(min(b_nm, 1.0) * g, CAP)
    else:
        for k in c0[2]: gaba[k] = 0.0          # ablation: all GABA pairs, incl. Int->Int
    gl = [(p, q, v) for (p, q), v in gaba.items()]
    eff = {k: gaba.get(k, asbuilt(c0, 2, *k)) for k in c0[2]} if gaba_on else {k: 0.0 for k in c0[2]}
    gin = {q: 0.0 for q in P}
    for (p, q), v in eff.items():
        if q in P: gin[q] += v
    rep['gaba_total_max_any_pyramid_nS'] = round(max(gin.values()), 2); rep['gaba_total_max_member_nS'] = round(max(gin[m] for m in M), 2)
    rep['gaba_total_median_pyramid_nS'] = round(float(np.median(list(gin.values()))), 2)
    rep['gaba_max_pair_nS'] = round(max([v for k, v in eff.items()] or [0.0]), 3); rep['n_sel'] = len(sel); rep['sel'] = list(sel)
    rep['gaba_b_requested_over_1'] = bool(b > 1.0); rep['gaba_pairs_at_G'] = int(sum(1 for (p, q) in gaba if (p, q) in c0[2] and gaba_on and p in S and abs(gaba[(p, q)] - c0[2][(p, q)][1]) < 1e-9))
    return ampa, gl, rep

def cue_lin(t, cells):
    cells = sorted(cells); m = len(cells)
    return [(t + (1.5 * i / (m - 1) if m > 1 else 0.0), c) for i, c in enumerate(cells)]

def make_events(members, pyr, key, protocol):
    """tuning: 4 x 75 %, 4 x 50 %, 4 x 25 %, 2 unrelated, 2 blank. confirm: 1 full, 6 x 75, 6 x 50, 6 x 25, 4 single, 4 unrelated, 2 blank. 3 s spacing.
    sizes: ceil(.75 K), ceil(.5 K), floor(.25 K); unrelated = ceil(.5 K) random non-member pyramids."""
    rs = np.random.RandomState(zlib.crc32(('rc-' + key).encode()) & 0x7fffffff); A = sorted(members); K = len(A); M = set(A)
    outside = [c for c in pyr if c not in M]; nu = int(np.ceil(0.5 * K))
    plan = dict(tuning=[('full', 0), ('p75', 4), ('p50', 4), ('p25', 4), ('p1', 0), ('unrel', 2), ('blank', 2)],
                confirm=[('full', 1), ('p75', 6), ('p50', 6), ('p25', 6), ('p1', 4), ('unrel', 4), ('blank', 2)],
                leak=[('p25', 12), ('p50', 6), ('p75', 2), ('blank', 1)])[protocol]
    size = dict(full=K, p75=int(np.ceil(0.75 * K)), p50=int(np.ceil(0.5 * K)), p25=int(np.floor(0.25 * K)), p1=1)
    ev = []
    for kind, n in plan:
        for _ in range(n):
            if kind == 'blank': cue = []
            elif kind == 'unrel': cue = sorted(int(x) for x in rs.choice(outside, size=nu, replace=False))
            elif kind == 'full': cue = list(A)
            else: cue = sorted(int(x) for x in rs.choice(A, size=size[kind], replace=False))
            ev.append(dict(kind=kind, cue=cue))
    order = list(rs.permutation(len(ev))); ev = [ev[i] for i in order]
    for i, e in enumerate(ev): e['t'] = T0 + i * SP; e['cues'] = cue_lin(e['t'], e['cue']); e['label'] = '%s %d' % (e['kind'], i)
    return ev, T0 + len(ev) * SP

# ---------------- EQ2 family (OVERNIGHT_PLAN ADDENDUM 3) ----------------
def eq2_tables(c0, pyr, ints, members, Mn, b, gaba_on, zero_ints=(), sel=None, r_nmda=1.0):
    """EQ2: (1) every interneuron's total excitatory input (AMPA + NMDA, programmed + as built) <= 49.5: non-member AMPA and all NMDA inputs scaled by one factor f (no 0.1 G floor, f >= 0.01 so
    every contact stays > 0); (2) member->int AMPA = min(G, 6.86, Mn/d_int) (equal member drive Mn; the delay knob); (4) GABA: every interneuron -> every pyramid at min(b, 1) x G
    (zero_ints: GABA of those interneurons set to 0 [tuning step only]; sel: if given only those interneurons get b x G, others stay as built); ablation: every GABA pair 0.
    Also: every NON-member pyramid whose AMPA + NMDA input as built exceeds 49.5 is scaled uniformly (AMPA and NMDA) to 49.5.
    returns ampa [(pre,post,nS,G)], nmda [(pre,post,nS)], gaba [(pre,post,nS)], report."""
    M = set(members); P = set(pyr); ampa = []; nmda = []; rep = dict(ints={}, pyr_scaled={})
    for j in ints:
        mpre = [p for p in sorted(M) if (p, j) in c0[1] and c0[1][(p, j)][1] > 0]; d = len(mpre)
        mi = {p: min(c0[1][(p, j)][1], CAP, Mn / d) for p in mpre} if d else {}
        a_nm = [(p, q) for (p, q) in c0[1] if q == j and p in P and p not in M]; n_all = [(p, q) for (p, q) in c0[3] if q == j and p in P]
        base = sum(asbuilt(c0, 1, *k) for k in a_nm) + sum(asbuilt(c0, 3, *k) for k in n_all); msum = sum(mi.values())
        if msum > INCAP - 0.01 * base: mi = {p: v * (INCAP - 0.01 * base) / msum for p, v in mi.items()}; msum = sum(mi.values())
        f = min(1.0, (INCAP - msum) / base) if base > 0 else 1.0; f = max(f, 0.01)
        for p, v in mi.items(): ampa.append((p, j, round(v, 6), c0[1][(p, j)][1]))
        if f < 1.0:
            for (p, q) in a_nm: ampa.append((p, q, round(f * asbuilt(c0, 1, p, q), 6), c0[1][(p, q)][1]))
            for (p, q) in n_all: nmda.append((p, q, f * asbuilt(c0, 3, p, q)))
        a_tot = msum + f * sum(asbuilt(c0, 1, *k) for k in a_nm); n_tot = f * sum(asbuilt(c0, 3, *k) for k in n_all)
        rep['ints'][str(j)] = dict(d_member=d, member_drive=round(msum, 2), f=round(f, 4), ampa=round(a_tot, 2), nmda=round(n_tot, 2), total=round(a_tot + n_tot, 2), asbuilt_total=round(base + sum(asbuilt(c0, 1, p, j) for p in M if (p, j) in c0[1]), 1))
    for q in sorted(P - M):
        a_in = [(p, qq) for (p, qq) in c0[1] if qq == q]; n_in = [(p, qq) for (p, qq) in c0[3] if qq == q]
        tot = sum(asbuilt(c0, 1, *k) for k in a_in) + sum(asbuilt(c0, 3, *k) for k in n_in)
        if tot > INCAP:
            f = INCAP / tot; rep['pyr_scaled'][str(q)] = [round(tot, 1), round(f, 4)]
            for k in a_in: ampa.append((k[0], k[1], round(f * asbuilt(c0, 1, *k), 6), c0[1][k][1]))
            for k in n_in: nmda.append((k[0], k[1], f * asbuilt(c0, 3, *k)))
    S = set(sel) if sel is not None else None; Z = set(zero_ints); gaba = {}
    if not gaba_on:
        for k in c0[2]: gaba[k] = 0.0
    else:
        for (p, q), (w, g) in c0[2].items():
            if p in ints and q in P:
                if p in Z: gaba[(p, q)] = 0.0
                elif S is None or p in S: gaba[(p, q)] = min(min(b, 1.0) * g, CAP)
    eff = {k: gaba.get(k, asbuilt(c0, 2, *k)) for k in c0[2]} if gaba_on else {k: 0.0 for k in c0[2]}
    gin = {q: 0.0 for q in P}
    for (p, q), v in eff.items():
        if q in P: gin[q] += v
    rep['gaba_total_median_pyramid_nS'] = round(float(np.median(list(gin.values()))), 2); rep['gaba_total_min_member_nS'] = round(min(gin[m] for m in M), 2)
    rep['gaba_total_median_member_nS'] = round(float(np.median([gin[m] for m in M])), 2); rep['gaba_max_pair_nS'] = round(max(list(eff.values()) or [0.0]), 3); rep['zero_ints'] = sorted(Z); rep['sel'] = None if S is None else sorted(S)
    return ampa, nmda, [(p, q, v) for (p, q), v in gaba.items()], rep


def trim_combined(c0, al, nmda, cap=None):
    """ADDENDUM 10 strict pair rule: AMPA + NMDA combined on every pair <= cap (6.86). Trim the programmed AMPA to cap - NMDA (NMDA = programmed, else as built);
    if a pair has no programmed AMPA but programmed NMDA, trim NMDA to cap - as-built AMPA. Returns new al, new nmda, report; as-built-only pairs over the cap are reported (not changed)."""
    cap = CAP if cap is None else cap
    A = {(p, q): v for p, q, v, g in al}; Nm = {(p, q): v for p, q, v in nmda}
    keys = set(A) | set(Nm); n_trim_a = 0; n_trim_n = 0; max_cut = 0.0; untouched = []
    for k in keys:
        a = A.get(k, asbuilt(c0, 1, *k) if k in c0[1] else 0.0); n = Nm.get(k, asbuilt(c0, 3, *k) if k in c0[3] else 0.0)
        if a + n > cap + 1e-6:
            if k in A: max_cut = max(max_cut, a - (cap - n)); A[k] = max(cap - n, 0.0); n_trim_a += 1
            else: max_cut = max(max_cut, n - (cap - a)); Nm[k] = max(cap - a, 0.0); n_trim_n += 1
    for k in set(c0[1]) & set(c0[3]):
        if k not in keys and asbuilt(c0, 1, *k) + asbuilt(c0, 3, *k) > cap + 1e-6: untouched.append(k)
    al2 = [(p, q, A[(p, q)], g) for p, q, v, g in al]; nm2 = [(p, q, Nm[(p, q)]) for p, q, v in nmda]
    return al2, nm2, dict(n_trim_ampa=n_trim_a, n_trim_nmda=n_trim_n, max_cut_nS=round(max_cut, 3), asbuilt_pairs_over_cap=len(untouched))
