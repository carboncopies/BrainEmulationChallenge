import json, re, copy
R = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
d = json.load(open(R + 'realism_tester/profiles/ca3_verified.json')); lit = copy.deepcopy(d['literature']); have = {(e['metric'], str(e.get('value')), str(e.get('range'))) for e in lit}
RT = re.compile(r'^(conn_prob|syn_per_pair|proportion|cells_per_volume|length|reach_max|ball_index|syn_dendrite|syn_axon|targets)\.')
def num(x):
    if isinstance(x, (int, float)) and not isinstance(x, bool): return float(x)
    if isinstance(x, str):
        m = re.match(r'\s*([-+]?\d+(?:\.\d+)?)', x); return float(m.group(1)) if m else None
def rng(r):
    if isinstance(r, list) and len(r) == 2 and all(isinstance(v, (int, float)) for v in r): return [float(r[0]), float(r[1])]
    return None
extra = []; added = 0; skipped = 0
for g in 'ABCDE':
    for e in json.load(open(R + 'lit_gaps/entries_%s.json' % g)):
        e = dict(e); e['lit_gaps_group'] = g; e['evidence_level'] = e.get('evidence_level') or e.get('evidence')
        m = e['metric']; v = num(e.get('value')); r = rng(e.get('range'))
        e['value_raw'] = e.get('value')
        if RT.match(m) and (v is not None or r is not None) and not (isinstance(e.get('value'), str) and 'not found' in e['value']):
            if m.startswith('length.axon.pyramidal.') or m.endswith('.in_400um_slice') or '.potential_vs_actual' in m: extra.append(e); continue
            e['value'] = v if r is None else None; e['range'] = r; e.setdefault('sd', None); e.setdefault('stat', 'mean')
            e['comparable'] = bool(e.get('verified')) and not re.search(r'model|assum|CA1 fallback|truncated|incomplete', (e.get('status', '') + ' ' + e.get('source_tissue', '') + ' ' + e.get('prep', '')), re.I)
            key = (m, str(e['value']), str(e['range']))
            if key in have: skipped += 1; continue
            have.add(key); lit.append(e); added += 1
        else: extra.append(e)
out = dict(d); out['literature'] = lit; out['parameters'] = extra
out['description'] = d['description'] + ' | v2 (2026-11-26, lit_gaps): original 46 entries unchanged + %d new rt-compatible entries; %d non-rt entries (neuron/STP/GABA-B/timing/counts) in "parameters" (not read by rt). Group tags in lit_gaps_group.' % (added, len(extra))
out['comments'] = dict(d['comments']); out['comments']['conn_prob'] = (d['comments'].get('conn_prob', '') + ' | v2: see lit_gaps/LIT_GAPS.md: slice values 0.5-9% depend on recording method, axon cutting, temperature; recommended local band 2-10% (inference).').strip(' |')
json.dump(out, open(R + 'lit_gaps/ca3_verified_v2.json', 'w'), indent=1)
print('rt entries', len(lit), 'added', added, 'skipped dup', skipped, 'parameters', len(extra))
