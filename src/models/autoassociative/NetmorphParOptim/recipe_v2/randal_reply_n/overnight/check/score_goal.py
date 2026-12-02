#!/usr/bin/env python3
"""score_goal.py: W3's independent scorer for "Randal goal hit" (OVERNIGHT_PLAN section 6 + Addenda 3 and 6). Not W2's code (rc_score.py is a cross-check only).

usage:
  score_goal.py --net NAME --on RAW_ON.json [--off RAW_OFF.json] [--out DIR] [--assume Q1,Q2,Q4,Q5]
  score_goal.py --legacy --on rawI_C77.json --off rawI_C77x.json --tag C77     (inhib_c format, for testing the scorer)

Inputs: growth card cards/NAME.json (viz dump = grown connectome, tester results for the arbor), W2 raw files (spikes, events, programmed-weight record, flags).
Items:
  1 arbors   tester on the growth: mean interneuron axon length in [21000, 59000] um AND mean per-interneuron reach_max >= 380 um (ball <= 2 reported, stretch).
  2 p        Pyr->Pyr connection probability recomputed from the connectome dump: [0.02, 0.10] full, (0.10, 0.15] fallback.
  3 recall   complete = >= 75 % of members spike within 30 ms of onset; end = last pyramidal spike <= 50 ms after onset and none at 100-2500 ms.
             75 % cues: >= 5/6 complete-and-end; 50 %: >= 3/6. 25 %, single, unrelated: 0 events with recruitment (>= 1 uncued member spike or >= 3 non-cue pyramidal spikes);
             blank: 0 pyramidal spikes. Strict zero-spike reading (any non-cue pyramidal spike) also reported. 0 pyramidal spikes in the 1 s before every onset is checked.
  4 stop     GABA-off run: >= 80 % of its completing events still active at 100-450 ms. GABA-on run: causal chain (first interneuron spike at or after the first member
             spike and at or before the last pyramidal spike of the event) in >= 80 % of completing events.
  5 caps     independent audit (see audit()): every cell's total excitatory input (AMPA + NMDA, programmed record over the as-built connectome) <= 49.5 nS, for EVERY
             interneuron and EVERY pyramid; every pair of every type <= 6.86 nS; GABA total per cell reported (Q5: not capped); D_synmax / geometry limits from the growth plan;
             SetSTD = 0; W2's NES read-back mismatch counts are quoted from the raw file and are labelled as W2's.
Addendum 6 reporting: d_min, members with d < 6, per-member P(fire), strict all-member completion, "X of K weak members rarely or never fire".
As-built strength of a connection = min(1, weight_sum) x g_peak_sum (viz dump; reproduces W2's 127.4 / 105.4 nS for G128_D017 interneurons 0 / 25).
"""
import argparse, csv, glob, json, math, os, sys
import numpy as np

RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; GR = RN + 'overnight/grow/'; H = RN + 'overnight/check/'
PAIRCAP, CELLCAP, TOL = 6.86, 49.5, 0.05   # TOL: W2's programmed nS are rounded to 1e-4 and read back as float32 weights; totals reach 49.5015. Strict excess is reported too.
TYPE = {1: 'AMPA', 2: 'GABA', 3: 'NMDA'}


# ---------------------------------------------------------------- loading
def load_raw(fn, legacy=False):
    d = json.load(open(fn))
    if legacy:                                   # inhib_c rawI_*: pyramids 0-95, interneurons 96-115, members = 'A'
        d = dict(d); d['members'] = d['A']; d['pyr'] = list(range(96)); d['ints'] = list(range(96, 116))
        d['design'] = dict(gaba=d['params']['gaba']); d['n_setstd'] = 0
    return d


def event_table(d):
    sp = {int(k): np.asarray(v, float) for k, v in d['spikes'].items()}
    P = set(d['pyr']); M = set(d['members']); K = len(M); need = math.ceil(0.75 * K - 1e-9); rows = []
    for e in d['events']:
        t0 = e['t']; cue = set(e['cue'])
        win = lambda a, lo, hi: a[(a >= t0 + lo) & (a < t0 + hi)] - t0
        pyr = {c: win(sp[c], 0, 2500) for c in P if c in sp}; pyr = {c: v for c, v in pyr.items() if len(v)}
        allp = np.sort(np.concatenate(list(pyr.values()))) if pyr else np.array([])
        ints = np.sort(np.concatenate([win(sp[c], 0, 2500) for c in sp if c not in P] or [np.array([])]))
        pre = sum(len(win(sp[c], -1000, 0)) for c in P if c in sp)
        mem_first = [pyr[c][0] for c in M if c in pyr]
        fired30 = {c for c in M if c in pyr and (pyr[c] < 30).any()}
        last = float(allp[-1]) if len(allp) else None
        late = bool((allp >= 100).any()) if len(allp) else False
        active_100_450 = bool(((allp >= 100) & (allp < 450)).any()) if len(allp) else False
        noncue = [c for c in pyr if c not in cue]
        unc_mem = [c for c in M if c in pyr and c not in cue]
        r = dict(kind=e['kind'], label=e.get('label'), t=t0, n_cue=len(cue), complete=len(fired30) >= need, n_fired30=len(fired30), all_members=len(fired30) == K,
                 last_ms=last, late100=late, active_100_450=active_100_450, end=bool(last is not None and last <= 50.0 and not late),
                 recruit=bool(len(unc_mem) > 0 or sum(len(pyr[c]) for c in noncue) >= 3), strict_any_noncue=bool(len(noncue) > 0), any_pyr_spike=bool(len(allp)),
                 pre_spikes=int(pre), int_first=float(ints[0]) if len(ints) else None, first_member=float(min(mem_first)) if mem_first else None)
        r['chain'] = bool(r['complete'] and r['int_first'] is not None and r['first_member'] is not None and r['int_first'] >= r['first_member'] and last is not None and r['int_first'] <= last)
        rows.append(r)
    return rows


def kind_count(rows, kind, key):
    s = [r for r in rows if r['kind'] == kind]
    return sum(1 for r in s if r[key]), len(s)


# ---------------------------------------------------------------- connectome
def load_viz(card):
    v = json.load(open(card['viz']))
    ty = {n['id']: n['soma_type'] for n in v['neurons']}      # 1 pyramidal, 2 interneuron
    asb = {}
    for c in v['connections']:
        asb[(c['pre'], c['post'], c['type'])] = min(1.0, c['weight_sum']) * c['g_peak_sum']
    return ty, asb


def pyr_graph(ty, asb):
    P = sorted(i for i, t in ty.items() if t == 1); ix = {c: i for i, c in enumerate(P)}; n = len(P); A = np.zeros((n, n), bool)
    for (pre, post, t), v in asb.items():
        if t == 1 and pre in ix and post in ix: A[ix[pre], ix[post]] = True
    return P, ix, A


def audit(d, ty, asb):
    """total excitatory input per cell = sum over incoming AMPA and NMDA connections of (programmed nS if the pair was programmed, else as built)."""
    prog = {1: {}, 2: {}, 3: {}}
    for t, key in ((1, 'ampa'), (2, 'gaba'), (3, 'nmda')):
        for rec in d.get('programmed', {}).get(key, []):
            prog[t][(rec[0], rec[1])] = rec[2]
    eff = {}
    for (pre, post, t), v in asb.items(): eff[(pre, post, t)] = v
    for t in prog:
        for (pre, post), v in prog[t].items(): eff[(pre, post, t)] = v
    cells = {}
    for i in ty: cells[i] = dict(id=i, type='pyramidal' if ty[i] == 1 else 'interneuron', ampa_asbuilt=0.0, nmda_asbuilt=0.0, ampa=0.0, nmda=0.0, gaba=0.0, n_prog_in=0)
    for (pre, post, t), v in asb.items():
        if post in cells and t == 1: cells[post]['ampa_asbuilt'] += v
        if post in cells and t == 3: cells[post]['nmda_asbuilt'] += v
    for (pre, post, t), v in eff.items():
        if post not in cells: continue
        if t == 1: cells[post]['ampa'] += v
        elif t == 3: cells[post]['nmda'] += v
        else: cells[post]['gaba'] += v
    for t in prog:
        for (pre, post) in prog[t]:
            if post in cells: cells[post]['n_prog_in'] += 1
    for c in cells.values():
        c['exc_asbuilt'] = c['ampa_asbuilt'] + c['nmda_asbuilt']; c['exc_total'] = c['ampa'] + c['nmda']; c['over_cap'] = c['exc_total'] > CELLCAP + TOL
        c['over_cap_asbuilt'] = c['exc_asbuilt'] > CELLCAP + TOL
    pair_max = {TYPE[t]: max([v for (pre, post, tt), v in eff.items() if tt == t] or [0.0]) for t in (1, 2, 3)}
    prog_pair_max = {TYPE[t]: max(list(prog[t].values()) or [0.0]) for t in (1, 2, 3)}
    return cells, dict(pair_max_effective=pair_max, programmed_pair_max=prog_pair_max, n_programmed={TYPE[t]: len(prog[t]) for t in prog})


def compare_w2(d, cells):
    """W2's own per-cell numbers (flags.member_block / inh / ints_not_programmed_over_cap_asbuilt) vs this audit."""
    out = []
    mb = d.get('flags', {}).get('member_block', {})
    for k, v in mb.items():
        c = cells.get(int(k))
        if c is not None and abs(c['exc_total'] - v['ampa_plus_nmda']) > 0.2: out.append(('member %s' % k, round(c['exc_total'], 2), v['ampa_plus_nmda']))
    for k, v in d.get('flags', {}).get('inh', {}).items():
        if isinstance(v, dict) and 'total' in v and k.startswith('int'):
            c = cells.get(int(k[3:]))
            if c is not None and abs(c['exc_total'] - v['total']) > 0.2: out.append((k, round(c['exc_total'], 2), v['total']))
    return out


def growth_limits(net):
    for f in glob.glob(GR + 'plan_*.json'):
        for it in json.load(open(f))['items']:
            if it['name'] == net: return it
    return None


# ---------------------------------------------------------------- scoring
def score(net, on_fn, off_fn, legacy, assume):
    on = load_raw(on_fn, legacy); off = load_raw(off_fn, legacy) if off_fn else None
    S = dict(net=net, tag=on.get('tag'), assumptions=assume, K=len(on['members']), gaba_on_file=on_fn, gaba_off_file=off_fn)
    rows_on = event_table(on); rows_off = event_table(off) if off else None
    card = None if legacy else json.load(open(GR + 'cards/%s.json' % net))
    # ---- item 1
    if card:
        tj = None
        for cand in (GR + 'cards/%s_tester/results.json' % net, GR + 'cards/%s_tester/results.json' % ('V2' if net.startswith('V2T') else net)):
            if os.path.exists(cand): tj = json.load(open(cand)); break
        if tj:
            m = tj['models'][0]['metrics']; L = m['length.axon.interneuron']['mean']; R = m['reach_max.axon.interneuron']['mean']; B = m['ball_index.axon.interneuron']['mean']; src = 'tester'
        else:
            a = card['arbor']; L = a['length.axon.interneuron']; R = a['reach_max.axon.interneuron']; B = a.get('ball_index.axon.interneuron'); src = 'W1 card (no tester dir found)'
        S['item1'] = dict(length=L, reach=R, ball=B, source=src, ok=bool(21000 <= L <= 59000 and R >= 380), ball_le_2=bool(B is not None and B <= 2))
    else:
        S['item1'] = dict(ok=None, note='legacy inhib_c network (E4 arbors), not evaluated')
    # ---- item 2 and d per member
    ty = asb = None; d_member = None
    if card:
        ty, asb = load_viz(card); P, ix, A = pyr_graph(ty, asb); n = len(P); p = float(A.sum() / (n * (n - 1)))
        S['item2'] = dict(p=p, n_pyr=n, verdict='full' if 0.02 <= p <= 0.10 else ('fallback' if 0.10 < p <= 0.15 else 'out'))
        mem = [m for m in on['members']]; Mi = [ix[m] for m in mem]; sub = A[np.ix_(Mi, Mi)]
        d_member = {m: int(sub[:, j].sum()) for j, m in enumerate(mem)}
        dv = np.array(list(d_member.values())); r = math.ceil(0.2 * len(dv))
        S['memory_graph'] = dict(d_min=int(dv.min()), n_members_d_lt6=int((dv < 6).sum()), d_mean=float(dv.mean()), p20_d=int(np.sort(dv)[r - 1]), d_per_member=d_member)
    else:
        S['item2'] = dict(verdict=None, note='legacy network: no connectome dump')
    # ---- item 3
    kinds = ['full', 'p75', 'p50', 'p25', 'p1', 'unrel', 'blank']
    ce = lambda k: (sum(1 for r in rows_on if r['kind'] == k and r['complete'] and r['end']), sum(1 for r in rows_on if r['kind'] == k))
    n75, n50 = ce('p75'), ce('p50')
    rec = {k: kind_count(rows_on, k, 'recruit') for k in ('p25', 'p1', 'unrel')}
    strict = {k: kind_count(rows_on, k, 'strict_any_noncue') for k in ('p25', 'p1', 'unrel')}
    blank = kind_count(rows_on, 'blank', 'any_pyr_spike')
    comp_on = [r for r in rows_on if r['kind'] in ('full', 'p75', 'p50') and r['complete']]
    all_mem = (sum(1 for r in rows_on if r['kind'] in ('full', 'p75', 'p50') and r['all_members']), sum(1 for r in rows_on if r['kind'] in ('full', 'p75', 'p50')))
    pre_total = sum(r['pre_spikes'] for r in rows_on)
    confirm_sized = (n75[1] == 6 and n50[1] == 6)
    S['item3'] = dict(p75_complete_end='%d/%d' % n75, p50_complete_end='%d/%d' % n50, full_complete_end='%d/%d' % ce('full'), recruit={k: '%d/%d' % v for k, v in rec.items()},
                      strict_zero_spike={k: '%d/%d' % v for k, v in strict.items()}, blank_pyr_spikes='%d/%d' % blank, strict_all_member_completion='%d/%d' % all_mem,
                      completing_events=len(comp_on), median_last_spike_ms=float(np.median([r['last_ms'] for r in comp_on])) if comp_on else None,
                      max_last_spike_ms=float(max([r['last_ms'] for r in comp_on])) if comp_on else None, pre_onset_pyr_spikes_total=int(pre_total), confirm_sized=confirm_sized,
                      ok=bool(confirm_sized and n75[0] >= 5 and n50[0] >= 3 and all(v[0] == 0 for v in rec.values()) and blank[0] == 0),
                      ok_strict_zero=bool(confirm_sized and n75[0] >= 5 and n50[0] >= 3 and all(v[0] == 0 for v in strict.values()) and blank[0] == 0))
    # per-member P(fire)
    sp = {int(k): np.asarray(v, float) for k, v in on['spikes'].items()}
    evs = [e for e in on['events'] if e['kind'] in ('full', 'p75', 'p50')]; pm = {}
    for m in on['members']:
        f = lambda e: bool(m in sp and ((sp[m] >= e['t']) & (sp[m] < e['t'] + 30)).any()); unc = [e for e in evs if m not in e['cue']]
        pm[str(m)] = dict(d=(d_member or {}).get(m), p_fire_all=round(sum(f(e) for e in evs) / max(len(evs), 1), 3),
                          p_fire_uncued=round(sum(f(e) for e in unc) / len(unc), 3) if unc else None, n_uncued=len(unc))
    weak = [m for m, v in pm.items() if v['p_fire_uncued'] is not None and v['p_fire_uncued'] < 0.25]
    S['per_member_pfire'] = pm
    S['weak_members_statement'] = 'completion = >= 75 %% of members; %d of %d members fire within 30 ms in < 25 %% of events where they are not cued (ids %s)' % (len(weak), len(pm), ','.join(weak))
    # ---- item 4
    chain = (sum(1 for r in comp_on if r['chain']), len(comp_on))
    still_on = (sum(1 for r in comp_on if r['late100']), len(comp_on))
    it4 = dict(gaba_on_chain='%d/%d' % chain, gaba_on_completing_still_active_100plus='%d/%d' % still_on,
               first_interneuron_spike_median_ms=float(np.median([r['int_first'] for r in comp_on if r['int_first'] is not None] or [np.nan])))
    if rows_off is not None:
        comp_off = [r for r in rows_off if r['kind'] in ('full', 'p75', 'p50') and r['complete']]
        act = (sum(1 for r in comp_off if r['active_100_450']), len(comp_off))
        it4['gaba_off_completing_events'] = len(comp_off); it4['gaba_off_still_active_100_450'] = '%d/%d' % act
        it4['gaba_off_p75_p50_complete'] = '%d/%d, %d/%d' % (sum(1 for r in rows_off if r['kind'] == 'p75' and r['complete']), sum(1 for r in rows_off if r['kind'] == 'p75'),
                                                            sum(1 for r in rows_off if r['kind'] == 'p50' and r['complete']), sum(1 for r in rows_off if r['kind'] == 'p50'))
        off_ok = bool(act[1] > 0 and act[0] >= 0.8 * act[1])
    else:
        off_ok = None
    on_ok = bool(chain[1] > 0 and chain[0] >= 0.8 * chain[1])
    it4['ok'] = None if off_ok is None else bool(off_ok and on_ok); it4['gaba_off_ok'] = off_ok; it4['gaba_on_chain_ok'] = on_ok
    S['item4'] = it4
    # ---- item 5
    it5 = dict(setstd_count=on.get('n_setstd'))
    if card:
        cells, summ = audit(on, ty, asb); over = [c for c in cells.values() if c['over_cap']]; over_ab = [c for c in cells.values() if c['over_cap_asbuilt']]
        it5.update(summ); it5['n_cells'] = len(cells)
        it5['cells_over_49_5_programmed'] = [(c['id'], c['type'], round(c['exc_total'], 2)) for c in over]
        it5['cells_over_49_5_asbuilt_only'] = [(c['id'], c['type'], round(c['exc_asbuilt'], 2)) for c in over_ab]
        it5['max_excess_over_49_5_nS'] = round(max(c['exc_total'] for c in cells.values()) - CELLCAP, 4); it5['n_cells_strictly_over_49_5'] = sum(1 for c in cells.values() if c['exc_total'] > CELLCAP + 1e-9); it5['tolerance_nS'] = TOL
        it5['n_over_by_type'] = {t: sum(1 for c in over if c['type'] == t) for t in ('pyramidal', 'interneuron')}
        it5['max_exc_total'] = {t: round(max([c['exc_total'] for c in cells.values() if c['type'] == t] or [0]), 2) for t in ('pyramidal', 'interneuron')}
        it5['gaba_total_per_pyramid_median_max'] = [round(float(np.median([c['gaba'] for c in cells.values() if c['type'] == 'pyramidal'])), 1), round(max(c['gaba'] for c in cells.values() if c['type'] == 'pyramidal'), 1)]
        it5['mismatch_vs_w2_record'] = compare_w2(on, cells)
        it5['w2_nes_readback'] = on.get('audit')          # W2's number, not independent
        lim = growth_limits(net) or growth_limits('V2' if net.startswith('V2T') else net)
        if lim:
            s = lim['setting']; ds = lim.get('dsyn', {})
            it5['growth_limits'] = dict(radius=s.get('shape.radius'), thickness=s.get('shape.thickness'), pyramidal=s.get('pyramidal'), D_PP=ds.get('D_synmax.pyramidal.pyramidal'),
                                        D_PI=ds.get('D_synmax.pyramidal.interneuron'), D_IP=ds.get('D_synmax.interneuron.pyramidal'), D_II=ds.get('D_synmax.interneuron.interneuron'),
                                        ok=bool((s.get('shape.radius', 0) <= 200) and (s.get('shape.thickness', 0) <= 50) and (s.get('pyramidal', 0) <= 1000) and ds.get('D_synmax.pyramidal.pyramidal', 0) <= 1.5 and
                                                all(ds.get(k, 0) <= 0.15 for k in ('D_synmax.pyramidal.interneuron', 'D_synmax.interneuron.pyramidal', 'D_synmax.interneuron.interneuron'))))
        else: it5['growth_limits'] = dict(ok=None, note='plan item not found')
        pair_ok = all(v <= PAIRCAP + TOL for v in summ['programmed_pair_max'].values())
        mm = (on.get('audit') or {})
        rb_ok = bool(mm and all(mm.get(k, 1) == 0 for k in ('ampa_mismatch', 'nmda_mismatch', 'gaba_mismatch')))
        it5['ok'] = bool(len(over) == 0 and pair_ok and on.get('n_setstd') == 0 and rb_ok and (it5['growth_limits'].get('ok') in (True, None)))
        it5['parts'] = dict(cells_ok=len(over) == 0, pairs_ok=pair_ok, setstd_zero=on.get('n_setstd') == 0, readback_zero_mismatch_w2=rb_ok)
        S['_cells'] = cells
    else:                                                # legacy: only what the raw flags hold
        fl = on['flags']; inh = fl.get('inh', {})
        ints_tot = {k: round(v['member_in_nS'] + v['nonmember_in_nS'], 2) for k, v in inh.items() if isinstance(v, dict) and 'member_in_nS' in v}
        it5.update(note='legacy raw: caps from W2-style flags, no connectome dump, so not a full per-cell audit', max_pair_pyr=fl.get('max_pair_pyr'), max_pair_gaba=fl.get('max_pair_gaba'),
                   max_member_input_pyr=fl.get('max_member_input_pyr'), members_over_cap=fl.get('members_over_cap'), interneuron_excitatory_totals=ints_tot,
                   n_ints_over=[k for k, v in ints_tot.items() if v > CELLCAP + TOL], program_mismatch=dict(ampa=on['program'].get('ampa_mismatch'), gaba=on['program'].get('gaba_mismatch')))
        it5['ok'] = bool((fl.get('max_pair_pyr') or 0) <= PAIRCAP + TOL and (fl.get('max_pair_gaba') or 0) <= PAIRCAP + TOL and (fl.get('max_member_input_pyr') or 0) <= CELLCAP + TOL and not it5['n_ints_over']
                         and not on['program'].get('ampa_mismatch') and not on['program'].get('gaba_mismatch'))
    S['item5'] = it5
    # ---- verdict
    i1 = S['item1']['ok']; i2 = S['item2'].get('verdict')
    parts = dict(item1=i1, item2=i2, item3=S['item3']['ok'], item4=S['item4']['ok'], item5=S['item5']['ok'])
    if None in (i1, i2) or S['item4']['ok'] is None: S['verdict'] = 'NOT EVALUABLE FOR A HIT (legacy network or missing GABA-off file); items %s' % parts
    elif i1 and S['item3']['ok'] and S['item4']['ok'] and S['item5']['ok'] and i2 in ('full', 'fallback'):
        S['verdict'] = 'FULL HIT' if i2 == 'full' else 'FALLBACK HIT'
    else:
        S['verdict'] = 'MISS (%s)' % ', '.join('%s %s' % (k, v) for k, v in parts.items())
    S['_rows_on'] = rows_on; S['_rows_off'] = rows_off
    return S


def write(S, out):
    os.makedirs(out, exist_ok=True)
    cells = S.pop('_cells', None); rows_on = S.pop('_rows_on'); rows_off = S.pop('_rows_off')
    json.dump(S, open(os.path.join(out, 'score.json'), 'w'), indent=1, default=str)
    json.dump(dict(on=rows_on, off=rows_off), open(os.path.join(out, 'events.json'), 'w'), indent=1, default=str)
    if cells:
        with open(os.path.join(out, 'audit_cells.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['id', 'type', 'ampa_asbuilt', 'nmda_asbuilt', 'exc_asbuilt', 'ampa_final', 'nmda_final', 'exc_total', 'gaba_total', 'n_programmed_in', 'over_49_5'])
            for c in sorted(cells.values(), key=lambda c: (c['type'], c['id'])):
                w.writerow([c['id'], c['type'], round(c['ampa_asbuilt'], 3), round(c['nmda_asbuilt'], 3), round(c['exc_asbuilt'], 3), round(c['ampa'], 3), round(c['nmda'], 3),
                            round(c['exc_total'], 3), round(c['gaba'], 3), c['n_prog_in'], int(c['over_cap'])])
    L = ['# score_goal: %s (%s)' % (S['net'], S.get('tag')), '', 'Assumptions named: %s' % S['assumptions'], '', '**Verdict: %s**' % S['verdict'], '']
    for k in ('item1', 'item2', 'item3', 'item4'):
        L.append('- %s: %s' % (k, json.dumps(S[k], default=str)))
    i5 = dict(S['item5']); i5.pop('w2_nes_readback', None)
    L.append('- item5: %s' % json.dumps(i5, default=str)); L.append('- W2 NES read-back (W2, not independent): %s' % json.dumps(S['item5'].get('w2_nes_readback')))
    L += ['', S['weak_members_statement'], '']
    if 'memory_graph' in S:
        mg = dict(S['memory_graph']); mg.pop('d_per_member'); L.append('- memory graph (independent, from the connectome dump): %s' % json.dumps(mg))
    open(os.path.join(out, 'report.md'), 'w').write('\n'.join(L) + '\n')
    return L


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--net', default='legacy'); ap.add_argument('--on', required=True); ap.add_argument('--off'); ap.add_argument('--out')
    ap.add_argument('--legacy', action='store_true'); ap.add_argument('--tag'); ap.add_argument('--assume', default='Q1,Q2,Q4,Q5')
    a = ap.parse_args()
    S = score(a.net, a.on, a.off, a.legacy, a.assume)
    if a.tag: S['tag'] = a.tag
    out = a.out or os.path.join(H, 'scores_goal', a.tag or os.path.basename(a.on).replace('.json', ''))
    L = write(S, out); print('\n'.join(L)); print('written', out)
