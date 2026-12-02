#!/usr/bin/env python3
"""Calibrate rnt_c (reduced model + AMPA-only STD) against the 10 NES E20 runs of std_nes (s66666, M2025 cues): OFF + U{.2,.4,.6} x tau{200,500,800}.
Also checks sim3(std=None) == rnt.sim2 on the same events. Writes validate.json."""
import sys, json, itertools, numpy as np
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/std_nes/c_cap/'; sys.path.insert(0, HERE)
import rnt_c as R
key = 's66666'; Y = np.load('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/math_tests/p2_E20_s66666.npy')
NES = json.load(open(HERE + '../results.json'))
b0 = R.build_c(key, Y); cl, meta = R.events_key(key, b0['A'], 'M2025-'); cv = R.default_cv()
r_a = R.sim3(b0, cl, cv); r_b, _ = R.rnt.sim2(b0, cl, cv)
out = dict(sim3_equals_sim2=bool(np.array_equal(r_a, r_b)), rows=[])
def nes_key(U, T): return 'E20_OFF_stored' if U is None else 'E20_U%g_T%g' % (U, T)
for st in (1.0, 1.15):
    b = R.build_c(key, Y, stress=st)
    for U, T in [(None, None)] + list(itertools.product((0.2, 0.4, 0.6), (200, 500, 800))):
        s = R.summary(R.score(R.sim3(b, cl, cv, std=None if U is None else (U, float(T))), meta)); nn = NES[nes_key(U, T)]
        row = dict(stress=st, U=U, tau=T, rnt=dict(p75_ce=s['p75_ce'], p50_ce=s['p50_ce'], p25_recruit=s['p25_recruit'], p1_recruit=s['p1_recruit']),
                   nes=dict(p75_ce=nn['p75_ce'], p50_ce=nn['p50_ce'], p25_recruit=nn['p25_recruit'], p1_recruit=nn['p1_recruit']))
        row['agree'] = all(tuple(row['rnt'][k]) == tuple(row['nes'][k]) for k in row['rnt']); out['rows'].append(row)
        print(st, U, T, 'rnt', row['rnt'], '| NES', row['nes'], 'AGREE' if row['agree'] else '', flush=True)
json.dump(out, open(HERE + 'validate.json', 'w'), indent=1, default=list); print('sim3==sim2', out['sim3_equals_sim2'])
