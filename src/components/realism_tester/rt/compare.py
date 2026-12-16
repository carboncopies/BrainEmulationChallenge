"""Profiles (profiles/<name>.json) and the comparison of computed metrics with literature entries.

Profile fields
  name, description, species, tissue
  type_map   : {model type name -> profile type name}, e.g. {"excitatory": "pyramidal", "inhibitory": "interneuron"}; unmapped names pass through
  defaults   : {"tolerance_rel": 0.5, "sd_k": 2.0}
  comments   : {metric id or metric family -> text shown next to the check}
  literature : list of entries, each
      metric          metric id in profile type names (see rt/stats.py), e.g. "length.axon.interneuron"
      stat            "mean" | "median" | "max" (which model statistic is compared; default "mean")
      value / sd / range [lo, hi] (lo or hi may be null)  -- leave value and range null for a TODO entry
      unit, reference, source_tissue, evidence (READ / DERIVED / RECALLED / ...), verified (bool), derived_estimate (bool),
      comparable (bool, default true; false = shown as 'info', e.g. a whole-cell axon against a local patch), comment
  parameters : (added 2026-12-15) model parameters the profile declares, reported and never gated. Either a list of entries
      name, value (number or text), unit, range [lo, hi] (allowed range, lo or hi may be null), source, verified (bool), how (how it was checked),
      reason, declared_compensation (bool: a value set to reach a function, with its reason; Randal, Dec 15)
    or a dict {name: value} (no provenance; each entry is then marked 'no source').
Status: pass (inside range, or within sd_k*sd of value, or within tolerance_rel of value), flag (outside), unknown (no literature number),
info (not comparable like for like), n/a (the model has no such metric).
Parameter status: in range / outside (a number with a range), declared (anything else)."""
import json, os, re
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_profile(name_or_path):
    p = name_or_path if os.path.isfile(name_or_path) else os.path.join(HERE, 'profiles', name_or_path + '.json')
    prof = json.load(open(p)); prof['_path'] = os.path.abspath(p)
    prof.setdefault('type_map', {}); prof.setdefault('defaults', {}); prof.setdefault('literature', []); prof.setdefault('comments', {})
    prof['parameters'] = parameters_of(prof.get('parameters'))
    return prof

def verification_counts(prof):
    L = prof.get('literature', []); v = sum(1 for e in L if e.get('verified'))
    return dict(entries=len(L), verified=v, unverified=len(L) - v)

def verification_text(prof):
    c = verification_counts(prof)
    st = 'ALL UNVERIFIED' if c['verified'] == 0 and c['entries'] else ('empty stub' if not c['entries'] else 'partly verified')
    return '%d entries: %d verified, %d unverified (%s); notes: profiles/VERIFICATION_NOTES.md' % (c['entries'], c['verified'], c['unverified'], st)

PARAM_FIELDS = ('name', 'value', 'unit', 'range', 'source', 'verified', 'how', 'reason', 'declared_compensation')

def parameter_status(e):
    v, r = e.get('value'), e.get('range')
    if isinstance(v, (int, float)) and not isinstance(v, bool) and r:
        lo, hi = r; return 'in range' if (lo is None or v >= lo) and (hi is None or v <= hi) else 'outside'
    return 'declared'

def parameters_of(p):
    """(added 2026-12-15) normalise the profile's 'parameters' (list of entries or {name: value}) to a list of entries with every field."""
    if not p: return []
    items = [dict(name=k, value=v) for k, v in p.items()] if isinstance(p, dict) else [dict(e) for e in p]
    out = []
    for e in items:
        d = {k: e.get(k) for k in PARAM_FIELDS}; d['declared_compensation'] = bool(d['declared_compensation'])
        d.update({k: v for k, v in e.items() if k not in PARAM_FIELDS}); d['status'] = parameter_status(d); out.append(d)
    return out

def parameter_counts(prof):
    P = prof.get('parameters') or []
    return dict(parameters=len(P), parameters_verified=sum(1 for e in P if e.get('verified') is True), parameters_unverified=sum(1 for e in P if e.get('verified') is not True),
                parameters_without_source=sum(1 for e in P if not e.get('source')), parameters_compensations=sum(1 for e in P if e.get('declared_compensation')))

def parameter_lines(prof):
    """summary.txt block for the profile's parameters; empty when the profile declares none (output then unchanged)."""
    P = prof.get('parameters') or []
    if not P: return []
    c = parameter_counts(prof); f = lambda x: '-' if x is None or x == '' else str(x)
    out = ['', 'profile parameters (%d: %d verified, %d unverified, %d without source; reported, not gated)' % (c['parameters'], c['parameters_verified'], c['parameters_unverified'], c['parameters_without_source']),
           '%-34s %-28s %-16s %-9s %-10s %s' % ('parameter', 'value', 'range', 'status', 'verified', 'source')]
    for e in P:
        rng = '-' if not e.get('range') else '%s-%s' % tuple('' if x is None else x for x in e['range'])
        val = f(e.get('value')) + (' ' + e['unit'] if e.get('unit') else '')
        out.append('%-34s %-28s %-16s %-9s %-10s %s' % (f(e.get('name'))[:34], val[:28], rng[:16], e['status'], {True: 'verified', False: 'unverified', None: '-'}[e.get('verified') if e.get('verified') in (True, False) else None], f(e.get('source')) if e.get('source') else 'NO SOURCE'))
    comp = [e for e in P if e.get('declared_compensation')]
    if comp:
        out += ['', 'declared compensations (%d; values set to reach a function, with the reason given in the profile)' % len(comp)]
        out += ['  %s = %s%s: %s' % (f(e.get('name')), f(e.get('value')), ' ' + e['unit'] if e.get('unit') else '', f(e.get('reason')) if e.get('reason') else 'NO REASON GIVEN') for e in comp]
    return out

def rename_types(metrics, type_map, model_types):
    """metric ids use model type names; rewrite them into profile type names."""
    tm = {t: type_map.get(t, t) for t in model_types}
    if len(set(tm.values())) < len(tm): raise ValueError('type_map merges several model types into one profile type: %s' % tm)
    out = {}
    for k, v in metrics.items():
        parts = k.split('.'); out['.'.join(tm.get(p, p) for p in parts)] = v
    return out, tm

def status_of(x, e, d):
    if e.get('comparable', True) is False: return 'info'
    rng, val, sd = e.get('range'), e.get('value'), e.get('sd')
    if rng is None and val is None: return 'unknown'
    if x is None: return 'n/a'
    if rng is not None:
        lo, hi = rng; return 'pass' if (lo is None or x >= lo) and (hi is None or x <= hi) else 'flag'
    if sd: return 'pass' if abs(x - val) <= d.get('sd_k', 2.0) * sd else 'flag'
    return 'pass' if val and abs(x / val - 1) <= d.get('tolerance_rel', 0.5) else 'flag'

def compare(metrics, prof):
    d = prof['defaults']; rows = []
    for e in prof['literature']:
        m = metrics.get(e['metric']); st = e.get('stat', 'mean'); x = m.get(st) if m else None
        rows.append(dict(e, model_value=x, model_mean=m.get('mean') if m else None, model_median=m.get('median') if m else None, model_n=m.get('n') if m else None,
                         status=status_of(x, e, d) if m or (e.get('range') is None and e.get('value') is None) else 'n/a'))
    return rows

def comment_for(metric, prof):
    c = prof.get('comments', {}); best = None
    for k, v in c.items():
        if metric == k or metric.startswith(k + '.'):
            if best is None or len(k) > len(best[0]): best = (k, v)
    return best[1] if best else ''
