"""Scan 2: veto curve of one subunit vs G_I and E_GABA (noise on, jitter 1 ms, 30 reps per dt)."""
import numpy as np, sys
sys.path.insert(0, '.'); sys.path.insert(0, '..'); import standin as S
from protocol import noise_trains, NOISE, WIN
GE, GIN, dI = 30.0, 30.0, 6.0
dts = np.arange(-20, 21); reps = 30
rs = np.random.RandomState(1)
dtv = np.repeat(dts, reps); n = len(dtv)
tA = (40 + rs.normal(0, 1, n)); tB = 40 + dtv + rs.normal(0, 1, n)
inb, _ = S.simulate([S.rec(tB[:, None], GIN, 1.0, 'AMPA')], 120)
INB = S.to_array(inb)
NZ = [noise_trains(rs, n, 120, NOISE['rate_hz']) for _ in range(4)]
def run(GI, EG, dI=dI, noise=True):
    S.GABA['E'] = EG
    ins = [S.rec(tA[:, None], GE, 1.0, 'AMPA')]
    if GI > 0: ins.append(S.rec(INB, GI, dI, 'GABA'))
    if noise: ins += [S.rec(z, NOISE['g_nS'], 1.0, 'AMPA') for z in NZ]
    spk, _ = S.simulate(ins, 110)
    c = np.array([sum(WIN[0] <= x < WIN[1] for x in s) for s in spk])
    r = np.array([c[dtv == d].mean() for d in dts]); rate = np.array([(c[dtv == d] > 0).mean() for d in dts])
    return r, rate
which = sys.argv[1] if len(sys.argv) > 1 else 'grid'
if which == 'grid':
    for EG in (-70, -75, -80):
        for GI in (0, 5, 10, 20, 40, 80):
            r, rate = run(GI, EG)
            band = (dts >= -10) & (dts <= -7)
            print('EG %d GI %3d  pref %.2f  band r max %.2f rate max %.2f  r(-8) %.2f  | null curve %s' % (
                EG, GI, r[dts >= 2].max(), r[band].max(), rate[band].max(), r[dts == -8][0],
                ' '.join('%.1f' % x for x in r[dts <= 0])), flush=True)
