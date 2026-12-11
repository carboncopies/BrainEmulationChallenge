"""(added 2026-12-07) Evaluate a model against a versioned STEP1_ASSUMPTIONS file (Randal decision (j): the tester reads the step-1 file;
it never sets a target). Every target, threshold, tolerance and statistic comes from the file; nothing here has a default value.

An entry is evaluated when it carries a 'tester' list. Each item:
  key           short label (e.g. 'PP'), optional
  metric        tester metric id in profile type names (rt/stats.py), e.g. 'length.axon.interneuron'
  stat          'mean' | 'median' | 'frac_ge'  (frac_ge: fraction of cells / pairs / contacts with value >= threshold)
  range         [lo, hi] (either may be null)      -- for mean / median
  tolerance_rel declared relative tolerance applied to the range edges: lo*(1-tol) .. hi*(1+tol)   (optional)
  threshold, min_fraction                         -- for frac_ge: pass if fraction(value >= threshold) >= min_fraction
  report        list of extra statistics to show: 'mean','median','sd','p10','p90','min','max','n', or {'frac_ge': x}
  reference     optional reference value(s) shown beside a report-only measure (text or number); never used to judge
The entry's 'role' decides the outcome: 'gate' -> PASS / FAIL; anything else -> REPORT (no verdict).
A gate entry without a 'tester' list is listed as NOT EVALUATED with its 'tester_note' (e.g. an OPEN tolerance, or a functional gate)."""
import json, os, numpy as np

def load(path):
    d = json.load(open(path)); d['_path'] = os.path.abspath(path); return d

def _frac_ge(raw, metric, thr):
    v = raw.get(metric)
    if v is None or len(v) == 0: return None
    return float((np.asarray(v) >= thr).mean())

def _one(item, metrics, raw, role):
    m = metrics.get(item['metric']); st = item['stat']; out = dict(item)
    rep = {}
    for r in item.get('report', []):
        if isinstance(r, dict) and 'frac_ge' in r: rep['frac_ge_%g' % r['frac_ge']] = _frac_ge(raw, item['metric'], r['frac_ge'])
        elif m is not None: rep[r] = m.get(r)
    out['reported'] = rep
    if m is None: out.update(value=None, status='n/a', band=None); return out
    if st == 'frac_ge':
        x = _frac_ge(raw, item['metric'], item['threshold']); out['value'] = x; out['band'] = ['>= %g of items at >= %g' % (item['min_fraction'], item['threshold'])]
        ok = None if x is None else x >= item['min_fraction']
    else:
        x = m.get(st); out['value'] = x
        lo, hi = (item.get('range') or [None, None]); tol = item.get('tolerance_rel') or 0.0
        elo = None if lo is None else lo * (1 - tol); ehi = None if hi is None else hi * (1 + tol); out['band'] = [elo, ehi]
        ok = None if (x is None or (lo is None and hi is None)) else ((elo is None or x >= elo) and (ehi is None or x <= ehi))
    if role != 'gate': out['status'] = 'REPORT'
    else: out['status'] = 'n/a' if ok is None else ('PASS' if ok else 'FAIL')
    return out

def evaluate(doc, metrics, raw):
    rows = []
    for e in doc['entries']:
        role = e.get('role', '')
        if e.get('tester'):
            for item in e['tester']:
                r = _one(item, metrics, raw, 'gate' if role.startswith('gate') else role)
                r.update(id=e['id'], title=e['title'], role=role, entry_status=e.get('status')); rows.append(r)
        elif role.startswith('gate'):
            rows.append(dict(id=e['id'], title=e['title'], role=role, entry_status=e.get('status'), status='NOT EVALUATED',
                             note=e.get('tester_note', 'no tester measure declared in the step-1 file')))
    return rows

def header(doc):
    return '%s %s (%s), %s' % (doc.get('name'), doc.get('version'), doc.get('date'), doc['_path'])

def text(name, doc, rows):
    f = lambda x: '-' if x is None else (('%.4g' % x) if isinstance(x, (int, float)) else str(x))
    out = ['== %s against %s' % (name, header(doc)), '%-8s %-5s %-44s %-8s %10s  %-22s %-13s %s' % ('id', 'key', 'metric', 'stat', 'value', 'band', 'status', 'reported')]
    for r in rows:
        if r['status'] == 'NOT EVALUATED':
            out.append('%-8s %-5s %-44s %-8s %10s  %-22s %-13s %s' % (r['id'], '', r['title'][:44], '', '', '', 'NOT EVALUATED', r.get('note', '')[:120])); continue
        b = r.get('band'); bs = '-' if not b else (b[0] if isinstance(b[0], str) else '%s..%s' % (f(b[0]), f(b[1])))
        rep = ', '.join('%s %s' % (k, f(v)) for k, v in r.get('reported', {}).items())
        out.append('%-8s %-5s %-44s %-8s %10s  %-22s %-13s %s' % (r['id'], r.get('key', ''), r['metric'][:44], r['stat'], f(r.get('value')), bs[:22], r['status'], rep))
    return '\n'.join(out) + '\n'
