"""inhib_c reduced model: std_nes/c_cap/rnt_c (imports faster_path/B_timing/rnt, unchanged) + an inhibition design layer.
Design = member block Y (c_cap flat design F(T4,c)) + Pyr->Int AMPA scale a (weight a * G_pi per pair, pair <= 6.86, per-interneuron input <= 49.5)
         + Int->Pyr GABA scale b (b * G_ip per pair, pair <= 6.86, per-member GABA input <= GCAP) on a chosen interneuron subset. STD OFF. NMDA onto Pyr as c_cap (r 1.0).
All of it is per-pair strength through BatchSetPrePostStrength (NES !268): AMPA onto interneurons, GABA from interneurons."""
import sys, json, numpy as np
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, R + 'std_nes/c_cap'); sys.path.insert(0, R + 'faster_path/B_timing')
import design_c as DC, rnt_c as RC, rnt
PAIRCAP = 6.86; INCAP = 49.5
DROP = {66666: (), 77777: (0,)}

def design(seed, T4=11.0, c=2.6):
    S, Z, Xbg = DC.make(seed, 'F', T4, c, DROP[seed]); return S, Z, Xbg

def cap_cols(X, cap):
    """scale columns of X (rows = pre, cols = post) down so every column sum <= cap (never up)."""
    s = X.sum(0); f = np.where(s > cap, cap / np.maximum(s, 1e-12), 1.0); return X * f[None, :]

def inh_mats(b, a, bb, ints, gcap=INCAP, aexp=None):
    """returns Gpi_prog (17 x 20), Gip_prog (20 x 17) in nS for the chosen interneurons (ints: indices 0..19)."""
    n = b['npyr']; Gpi = b['CA'][:n, n:].copy(); Gip = b['CG'][n:, :n].copy()
    m = np.zeros(Gpi.shape[1], bool); m[list(ints)] = True
    Xpi = np.minimum(a * Gpi, PAIRCAP) * m[None, :]; Xpi = cap_cols(Xpi, INCAP)
    Xip = np.minimum(bb * Gip, PAIRCAP) * m[:, None]; Xip = cap_cols(Xip, gcap)
    return Xpi, Xip

def build_i(seed, Z, a=0.2, bb=0.2, ints=range(20), stress=1.15, gcap=INCAP, ablate=False, r=1.0):
    key = 's%d' % seed; b = RC.build_c(key, Z, r=r, stress=stress); n = b['npyr']; b = dict(b)
    Xpi, Xip = inh_mats(b, a, bb, ints, gcap)
    b['XA'] = b['XA'].copy(); b['XG'] = b['XG'].copy()
    b['XA'][:n, n:] = Xpi; b['XG'][n:, :n] = 0.0 if ablate else Xip
    # int->int GABA stays as the f x 0.2 x G_ii build (not changed; zero in the ablation too: all GABA off)
    if ablate: b['XG'][:] = 0.0
    b['_Xpi'] = Xpi; b['_Xip'] = Xip; return b

def run(b, seed, events, T=450.):
    cl, meta = events; ras = RC.sim3(b, cl, RC.default_cv(), T=T); return ras

def first_int(ras, meta, n=17, dt=0.1):
    out = []
    for e, m in enumerate(meta):
        t0 = int(round(m['t'] / dt)); r = ras[t0:, e, n:]; idx = np.where(r.any(1))[0]; out.append(float(idx[0] * dt) if len(idx) else None)
    return out

def stats(ras, meta, members, n=17, dt=0.1):
    rows = RC.score(ras, meta, members=members); fi = first_int(ras, meta)
    for rw, f in zip(rows, fi): rw['int_first_ms'] = f
    return rows

def events_for(seed, kp):
    key = 's%d' % seed; S = DC.setup(seed, DROP[seed]); A17 = S['A']; Am = [A17[j] for j in kp]
    cl1, m1 = RC.random_events(20, 101, members=kp); cl2, m2 = RC.events_key(key, Am, 'M2025b-', A17=A17)
    return cl1 + cl2, m1 + m2
