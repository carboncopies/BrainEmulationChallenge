#!/usr/bin/env python3
"""events.json -> tables.txt + scoring.json/scoring.txt (P0-P11 as preregistered). Rates on non-contaminated events; contaminated counted separately."""
import json, collections, numpy as np
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/nmda_gaba_exp/'
GV = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/gaba_vm/'
R = json.load(open(HERE + 'events.json'))
out = []; S = {}
def P(*a): out.append(' '.join(str(x) for x in a))
def sel(**kw): return [r for r in R if all((r[k] in v) if isinstance(v, (list, tuple, set)) else r[k] == v for k, v in kw.items())]
def ok(rs): return [r for r in rs if not r['contaminated']]
def frac(rs, key): rs = ok(rs); return (sum(bool(r[key]) for r in rs), len(rs))
CS = [0.0, 0.15, 1.5, 3.0]; RS = [0.0, 0.56, 1.0]; FS = [0.0, 1.0, 2.0, 5.0]
FL = lambda r, f: ('' if f < 5 else ' [x5 non-bio]') + (' [r1.0 upper bound]' if r == 1.0 else '')

# ---------- A ----------
P('== A: single recall / partial cues (counts = events meeting criterion / non-contaminated events; cont = contaminated) ==')
P('%-5s %-5s %-3s | %-14s %-10s %-10s %-9s | %-12s %-12s | %-12s | %-8s %s' % ('c', 'r', 'f', 'full complete', 'full late>0', 'full nonmem', 'runaway', '3cell silent', '3cell compl', '2cell compl', 'cont', 'seeds'))
A = {}
for c in CS:
    for r in RS:
        for f in FS:
            rs = sel(part='A', c=c, r=r, f=f)
            if not rs: continue
            fu = [x for x in rs if x['kind'] == 'full']; p3 = [x for x in rs if x['kind'] == 'p3']; p2 = [x for x in rs if x['kind'] == 'p2']
            d = dict(full_complete=frac(fu, 'complete30'), full_late=(sum(x['late_member'] > 0 for x in ok(fu)), len(ok(fu))),
                     full_nonmem=(sum(x['nonmember_pyr'] > 2 for x in ok(fu)), len(ok(fu))), runaway=(sum(x['runaway'] for x in ok(rs)), len(ok(rs))),
                     p3_silent=(sum(x['nc_fired30'] == 0 for x in ok(p3)), len(ok(p3))), p3_complete=frac(p3, 'complete30'), p2_complete=frac(p2, 'complete30'),
                     cont=sum(x['contaminated'] for x in rs), seeds=sorted(set(x['seed'] for x in rs)),
                     full_late_spikes=int(sum(x['late_member'] + x['nonmember_pyr'] for x in ok(fu))), p3_complete10=frac(p3, 'complete10'),
                     p3_any_nc=(sum(x['nc_fired30'] > 0 for x in ok(p3)), len(ok(p3))), full_lat=float(np.mean([max(l for l in x['lat'] if l is not None) for x in ok(fu) if x['complete30']])) if any(x['complete30'] for x in ok(fu)) else None)
            A[(c, r, f)] = d
            P('%-5g %-5g %-3g | %-14s %-10s %-10s %-9s | %-12s %-12s | %-12s | %-8s %s%s' % (c, r, f, '%d/%d' % d['full_complete'], '%d/%d' % d['full_late'], '%d/%d' % d['full_nonmem'], '%d/%d' % d['runaway'],
              '%d/%d' % d['p3_silent'], '%d/%d' % d['p3_complete'], '%d/%d' % d['p2_complete'], d['cont'], len(d['seeds']), FL(r, f)))
S['A'] = {'%g_%g_%g' % k: v for k, v in A.items()}

# ---------- B ----------
P('\n== B: overlap (F2) cross-trigger; full cues; full_cross = >=1 other memory with all exclusive non-cue cells firing ==')
P('%-5s %-5s %-3s | %-12s %-14s %-14s %-14s %-12s | %-14s' % ('c', 'r', 'f', 'own compl', 'full cross 10', 'full cross 30', 'full cross 450', 'any cross 30', '3cell silent'))
B = {}
for c in (0.0, 1.5):
    for r in RS:
        for f in (0.0, 1.0):
            rs = sel(part='B', c=c, r=r, f=f)
            if not rs: continue
            fu = ok([x for x in rs if x['kind'] == 'full']); p3 = ok([x for x in rs if x['kind'] == 'p3'])
            d = dict(own=(sum(x['complete30'] for x in fu), len(fu)), fx10=(sum(x['full_cross10'] > 0 for x in fu), len(fu)), fx30=(sum(x['full_cross30'] > 0 for x in fu), len(fu)),
                     fx450=(sum(x['full_cross450'] > 0 for x in fu), len(fu)), ax30=(sum(x['any_cross30'] for x in fu), len(fu)), p3_silent=(sum(x['nc_fired30'] == 0 for x in p3), len(p3)),
                     p3_complete=(sum(x['complete30'] for x in p3), len(p3)), cont=sum(x['contaminated'] for x in rs), runaway=sum(x['runaway'] for x in rs), seeds=sorted(set(x['seed'] for x in rs)))
            B[(c, r, f)] = d
            P('%-5g %-5g %-3g | %-12s %-14s %-14s %-14s %-12s | %-14s cont %d runaway %d seeds %d%s' % (c, r, f, '%d/%d' % d['own'], '%d/%d' % d['fx10'], '%d/%d' % d['fx30'], '%d/%d' % d['fx450'], '%d/%d' % d['ax30'], '%d/%d' % d['p3_silent'], d['cont'], d['runaway'], len(d['seeds']), FL(r, f)))
S['B'] = {'%g_%g_%g' % k: v for k, v in B.items()}

# ---------- C ----------
P('\n== C: discard (valid pairs) per delta, pacing window W, trains (mean completions of 5 per interval), runaway pair events at d5 ==')
C = {}
for c in (0.0, 1.5):
    for r in RS:
        for f in FS:
            rs = sel(part='C', c=c, r=r, f=f)
            if not rs: continue
            pr = [x for x in rs if x['kind'] == 'pair']; tr = [x for x in rs if x['kind'] == 'train']
            disc = {}; W = 0.0
            for dl in (5.0, 10.0, 20.0, 50.0, 100.0):
                v = [x for x in pr if x['delta'] == dl and x['valid']]; n = sum(x['discard'] for x in v); disc[dl] = (n, len(v), sum(1 for x in pr if x['delta'] == dl))
                if v and n / len(v) >= 0.5: W = dl
            trn = {I: (float(np.mean([x['n_train_complete'] for x in ok(tr) if x['interval'] == I])) if ok([x for x in tr if x['interval'] == I]) else None, len(ok([x for x in tr if x['interval'] == I]))) for I in (10.0, 20.0, 50.0, 100.0)}
            trI = {I: sorted(set(round(v, 1) for x in ok(tr) if x['interval'] == I for v in x['train_intervals'])) for I in (10.0, 20.0, 50.0, 100.0)}
            ru5 = (sum(x['runaway'] for x in pr if x['delta'] == 5.0), sum(1 for x in pr if x['delta'] == 5.0))
            solo = [x for x in rs if x['kind'] == 'solo']
            d = dict(discard=disc, W=W, trains=trn, train_intervals=trI, runaway_d5=ru5, runaway_all=sum(x['runaway'] for x in rs), cont=sum(x['contaminated'] for x in rs), n=len(rs),
                     solo_complete=(sum(x['complete30'] for x in ok(solo)), len(ok(solo))), prefire=sum(x['second_prefire'] > 0 for x in pr), seeds=sorted(set(x['seed'] for x in rs)),
                     second_lat_shift={dl: float(np.nanmean([np.mean([a for a in x['second_lat'] if a is not None]) for x in pr if x['delta'] == dl and x['valid'] and x['second_complete30']])) if any(x['delta'] == dl and x['valid'] and x['second_complete30'] for x in pr) else None for dl in (5.0, 10.0, 20.0, 50.0, 100.0)})
            C[(c, r, f)] = d
            P('c %-4g r %-4g f %-2g | discard d5/10/20/50/100 %s | W %g | trains I10/20/50/100 %s | runaway d5 %d/%d all %d | cont %d/%d | solo %d/%d | seeds %d%s' % (
                c, r, f, ' '.join('%d/%d' % (a, b) for a, b, _ in disc.values()), W, ' '.join('%s' % ('-' if m is None else '%.1f' % m) for m, n in trn.values()), ru5[0], ru5[1], d['runaway_all'], d['cont'], d['n'],
                d['solo_complete'][0], d['solo_complete'][1], len(d['seeds']), FL(r, f)))
S['C'] = {'%g_%g_%g' % k: v for k, v in C.items()}

# ---------- scoring ----------
P('\n== Scoring (preregistered P0-P11) ==')
sc = {}
def res(name, passed, txt): sc[name] = dict(passed=passed, detail=txt); P('%-4s %-5s %s' % (name, {True: 'PASS', False: 'FAIL', None: 'N/A'}[passed], txt))
# P0
try:
    det = []; passed = True
    for c, ref in ((1.5, 'raw_B_x1_c1.5.json'), (0.0, 'raw_A_x1_c0.json')):
        a = json.load(open(HERE + 'raw_A_s33333_c%g_r0_f1.json' % c))['spikes']; b = json.load(open(GV + ref))['spikes']
        ga = {int(k): [x for x in v if 20 <= x < 520] for k, v in a.items()}; gb = {int(k): [x for x in v if 20 <= x < 520] for k, v in b.items()}
        ga = {k: v for k, v in ga.items() if v}; gb = {k: v for k, v in gb.items() if v}
        same = sorted(ga) == sorted(gb) and all(len(ga[k]) == len(gb[k]) for k in ga)
        md = max((abs(x - y) for k in ga if k in gb and len(ga[k]) == len(gb[k]) for x, y in zip(ga[k], gb[k])), default=None)
        det.append('c%g same cells/counts %s max diff %s ms (%d spikes)' % (c, same, md, sum(len(v) for v in ga.values()))); passed &= bool(same and md is not None and md <= 0.01)
    res('P0', passed, '; '.join(det))
except Exception as e: res('P0', None, 'missing: %s' % e)
def g(D, k): return D.get(k)
# P1
bad = [];
for (c, r, f), d in A.items():
    if c <= 1.5:
        n, m = d['full_complete']
        if m and ((f < 5 and n < m) or (f == 5 and n < 0.9 * m)): bad.append('c%g r%g f%g %d/%d' % (c, r, f, n, m))
res('P1', not bad if A else None, 'violations: %s' % (bad or 'none'))
# P2
bad = []; hit = False
for (c, r, f), d in A.items():
    if c <= 1.5 and f == 1:
        rs = ok([x for x in sel(part='A', c=c, r=r, f=f) if x['kind'] == 'full']); n = sum(x['late_member'] == 0 and x['nonmember_pyr'] <= 2 for x in rs)
        if rs and n < 0.95 * len(rs): bad.append('c%g r%g %d/%d' % (c, r, n, len(rs)))
    if c == 1.5 and f == 0 and r == 1.0: hit = d['full_late'][0] > 0
res('P2', (not bad) and hit if A else None, 'f1 no-reverb violations: %s; f0 r1.0 c1.5 any late>0: %s' % (bad or 'none', hit))
# P3
det = []; passed = True
for r in (0.56, 1.0):
    off = A.get((3.0, r, 0.0)); on = A.get((3.0, r, 1.0))
    if not off or not on: passed = None; continue
    seeds_ru = sorted(set(x['seed'] for x in sel(part='A', c=3.0, r=r, f=0.0, kind='full') if x['runaway'] and not x['contaminated'])); red = 1 - on['full_late_spikes'] / max(1, off['full_late_spikes'])
    det.append('r%g runaway seeds %s, late+nonmem off %d on %d (reduction %.0f%%)' % (r, seeds_ru, off['full_late_spikes'], on['full_late_spikes'], 100 * red)); passed = passed and len(seeds_ru) == 3 and red >= 0.9
res('P3', passed, '; '.join(det))
# P4
det = []; passed = True
for c in (0.0, 0.15, 1.5):
    for f in FS:
        d = A.get((c, 0.0, f))
        if d: n, m = d['p3_silent']; need = 1.0 if c < 1 else 0.95; det.append('r0 c%g f%g %d/%d' % (c, f, n, m)) if n < need * m else None; passed &= n >= need * m
        d = A.get((c, 0.56, f))
        if d: n, m = d['p3_silent']; det.append('r0.56 c%g f%g %d/%d' % (c, f, n, m)) if n < 0.9 * m else None; passed &= n >= 0.9 * m
seed_hit = sorted(set(x['seed'] for x in sel(part='A', c=1.5, r=1.0, kind='p3') if x['complete30'] and not x['contaminated']))
pool = ok(sel(part='A', c=[0.0, 0.15, 1.5], r=1.0, kind='p3')); pc = sum(x['complete30'] for x in pool)
passed = passed and bool(seed_hit) and pc < 0.5 * max(1, len(pool))
res('P4', passed, 'silence shortfalls: %s; r1.0 c1.5 seeds with 3-cell completion %s; r1.0 c<=1.5 pooled 3-cell completion %d/%d' % (det or 'none', seed_hit, pc, len(pool)))
# P5
bad = ['c%g r%g f%g %d/%d' % (c, r, f, *d['p2_complete']) for (c, r, f), d in A.items() if c <= 1.5 and d['p2_complete'][0] > 0]
bad3 = ['c3 r%g f%g %d/%d' % (r, f, *d['p2_complete']) for (c, r, f), d in A.items() if c == 3.0 and d['p2_complete'][0] > 0.1 * d['p2_complete'][1]]
res('P5', not bad and not bad3 if A else None, 'c<=1.5 2-cell completions: %s; c3 >10%%: %s' % (bad or 'none', bad3 or 'none'))
# P6
det = []; passed = True; tested = 0
for c in CS:
    for r in RS:
        off = A.get((c, r, 0.0)); o1 = A.get((c, r, 1.0)); o5 = A.get((c, r, 5.0))
        if off and off['p3_complete'][0] >= 4 and o1 and o5:
            tested += 1; a, b, e = off['p3_complete'][0], o1['p3_complete'][0], o5['p3_complete'][0]; det.append('c%g r%g off %d x1 %d x5 %d' % (c, r, a, b, e)); passed &= (b < a and e <= a / 2)
res('P6', passed if tested else None, ('; '.join(det)) if tested else 'no (c, r) cell with >= 4 completed 3-cell events at f0: not testable')
# P7
try:
    def rate(r, f, c=0.0): n, m = B[(c, r, f)]['fx10']; return n / m, n, m
    r0, r56, r1 = rate(0.0, 1.0), rate(0.56, 1.0), rate(1.0, 1.0); off0 = rate(0.0, 0.0)
    passed = (r1[0] >= r0[0] + 0.05) and (r56[0] >= r0[0]) and abs(off0[0] - r0[0]) < 0.10
    res('P7', passed, 'c0 GABA on full-cross10: r0 %d/%d, r0.56 %d/%d, r1.0 %d/%d; r0 GABA off %d/%d' % (r0[1], r0[2], r56[1], r56[2], r1[1], r1[2], off0[1], off0[2]))
except Exception as e: res('P7', None, 'missing %s' % e)
# P8
det = []; passed = True; any_ = False
for r in RS:
    for f in FS:
        d = C.get((0.0, r, f))
        if not d: passed = None if passed is not False else False; continue
        any_ = True; q = {dl: (a / b if b else None) for dl, (a, b, _) in d['discard'].items()}
        if f == 1: good = all(q[x] is not None and q[x] >= 0.25 for x in (5.0, 10.0)) and all(q[x] is None or q[x] <= 0.10 for x in (20.0, 50.0, 100.0))
        elif f == 0: good = all(q[x] in (None, 0.0) for x in q)
        else: good = all(q[x] is not None and q[x] >= 0.75 for x in (5.0, 10.0))
        if not good: det.append('r%g f%g %s' % (r, f, ' '.join('%d/%d' % (a, b) for a, b, _ in d['discard'].values())))
        passed = passed and good
res('P8', passed if any_ else None, 'violations: %s' % (det or 'none'))
# P9
det = []; passed = True
for r in (0.0, 0.56):
    d = C.get((1.5, r, 1.0))
    if d:
        bad = [dl for dl, (a, b, _) in d['discard'].items() if b and a / b >= 0.25]
        if bad: det.append('r%g f1 discard>=25%% at %s' % (r, bad)); passed = False
d1 = C.get((1.5, 1.0, 1.0)); d5 = C.get((1.5, 1.0, 5.0))
if d1 and d5:
    det.append('r1.0 f1 runaway d5 %d/%d; f5 %d/%d' % (*d1['runaway_d5'], *d5['runaway_d5'])); passed = passed and d1['runaway_d5'][0] >= 0.25 * d1['runaway_d5'][1] and d5['runaway_d5'][0] == 0
res('P9', passed if C else None, '; '.join(det))
# P10
bigW = ['c%g r%g f%g W%g' % (c, r, f, d['W']) for (c, r, f), d in C.items() if d['W'] > 20]
t100 = ['r%g f%g %.2f' % (r, f, d['trains'][100.0][0]) for (c, r, f), d in C.items() if c == 0 and r <= 0.56 and d['trains'][100.0][0] is not None and d['trains'][100.0][0] < 4.5]
res('P10', (not bigW and not t100) if C else None, 'W>20: %s; I100 trains <90%%: %s' % (bigW or 'none', t100 or 'none'))
# P11
a1 = C.get((0.0, 0.56, 1.0)); a0 = C.get((0.0, 0.56, 0.0))
if a1 and a0: res('P11', a1['trains'][10.0][0] <= 3 and a0['trains'][10.0][0] >= 4, 'c0 r0.56 I10 mean completions: f1 %.2f, f0 %.2f' % (a1['trains'][10.0][0], a0['trains'][10.0][0]))
else: res('P11', None, 'missing')
S['scoring'] = sc
open(HERE + 'tables.txt', 'w').write('\n'.join(out) + '\n')
json.dump(S, open(HERE + 'scoring.json', 'w'), default=lambda o: list(o) if isinstance(o, (set, tuple)) else float(o), indent=1)
print('\n'.join(out))
