"""(added 2026-12-31) Dynamic measures from a recording (rt/recordings.py). Report only: none of them has a target yet.
Definitions: the working doc https://claude.ai/artifact/TnhbUfL2cV2U8EgGLjFr8Z, sections 'Dynamic measures' and 'Decisions log' (membership by outcome, Dec 6 2026).

  t0                  cue onset. Recall window: t0 to t0 + 50 ms. Observation window: t0 to t0 + 500 ms. Both end at the next onset if that comes first.
  encoded set E       principal cells that spiked during encoding, forced or recruited. Without the training data: the cells chosen for the memory.
  uncued members      cells of E that were not in the cue
  core                uncued members retrieved in at least 80% of the events in which they were not cued
Not measured: spontaneous retrieval (needs runs with background input and a stated smallest cue)."""
import importlib.util, os, statistics as st

RECALL_MS, OBS_MS, LATE_MS, BURST_MS, CORE = 50.0, 500.0, (100.0, 2500.0), 6.0, 0.8
ORDER = ('full', 'p75', 'p50', 'p25', 'p1', 'unrel', 'blank')
_med = lambda x: st.median(x) if x else None

def _scorer():
    """spike_analysis/fscore.py, used as it is: preregistrations pin its checksum."""
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'spike_analysis', 'fscore.py')
    s = importlib.util.spec_from_file_location('fscore', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def _next_onsets(r):
    on = sorted({e['t'] for e in r.events} | set(r.other_onsets)); return dict(zip(on, on[1:] + [float('inf')]))

def _group(r, evs, nxt):
    """The measures over the events of one kind of cue. Lists have one value per event."""
    within = lambda c, a, b: [x for x in r.spikes.get(c, []) if a <= x < b]
    g = {k: [] for k in ('recall_fraction', 'recalled', 'uncued', 'duration_ms', 'late_spikes', 'spurious')}; lat, sd, per, burst, inh, gain = [], [], [], [], [], []
    tried, hit = {}, {}
    for e in evs:
        t, cue = e['t'], e['cue']; mem = e['encoded'] if e['encoded'] is not None else e['members']; end = min(t + RECALL_MS, nxt[t]); un = mem - cue
        first = {c: s[0] - t for c in un for s in [within(c, t, end)] if s}
        for c in un: tried[c] = tried.get(c, 0) + 1; hit[c] = hit.get(c, 0) + (c in first)
        g['uncued'].append(len(un)); g['recalled'].append(len(first)); g['recall_fraction'].append(len(first) / len(un) if un else None)
        if len(first) >= 2: lat.append(st.median(first.values())); sd.append(st.pstdev(first.values()))
        for c in mem:
            s = within(c, t, end)
            if s: per.append(len(s)); burst.append(any(b - a < BURST_MS for a, b in zip(s, s[1:])))
        obs = [x for c in r.principal for x in within(c, t, min(t + OBS_MS, nxt[t]))]; g['duration_ms'].append(max(obs) - t if obs else 0.0)
        late = min(t + LATE_MS[1], nxt[t], r.run_ms or float('inf')); g['late_spikes'].append(sum(len(within(c, t + LATE_MS[0], late)) for c in r.principal) if late > t + LATE_MS[0] else None)
        g['spurious'].append(sum(bool(within(c, t, end)) for c in r.principal - mem - cue))
        if first:
            f0 = t + min(first.values()); ii = [x for c in r.inter for x in within(c, f0, end)]
            if ii: inh.append(min(ii) - f0)
        if cue and not cue & mem:
            nc = sum(len(within(c, t, end)) for c in cue)
            if nc: gain.append(sum(len(within(c, t, end)) for c in r.principal - cue) / nc)
    prob = {c: hit[c] / n for c, n in tried.items()}; core = sum(p >= CORE for p in prob.values()); never = sum(p == 0 for p in prob.values())
    return dict(events=len(evs), **g, latency_ms=_med(lat), latency_sd_ms=_med(sd), spikes_per_member=_med(per), burst_fraction=sum(burst) / len(burst) if burst else None,
                inhibition_delay_ms=_med(inh), spikes_per_cue_spike=gain or None, core=core, never=never, sometimes=len(prob) - core - never, members_tested=len(prob))

def _activity(r, types):
    """General activity per cell type (types: type name of every cell of the model, or None)."""
    by = {}; whole = types or (r.principal and r.inter)   # else only the cells that fired are known, not how many there are
    if types: [by.setdefault(t, []).append(c) for c, t in enumerate(types)]
    elif whole: by = {'principal cells': sorted(r.principal), 'interneurons': sorted(r.inter)}
    else: by = {'cells in the file': sorted(r.spikes)}
    out = []
    for t, cells in sorted(by.items()):
        S = [r.spikes.get(c, []) for c in cells]; n = sum(map(len, S)); isi = [b - a for s in S for a, b in zip(s, s[1:])]
        out.append(dict(type=t, cells=len(cells) if whole else None, fired=sum(bool(s) for s in S), spikes=n, rate_hz=n / len(cells) / (r.run_ms / 1000) if r.run_ms and whole else None,
                        short_intervals=sum(x < BURST_MS for x in isi) / len(isi) if isi else None))
    return out

def _background(r, nxt):
    if not (r.events and r.run_ms and r.principal): return None
    busy = [(t, min(t + OBS_MS, n, r.run_ms)) for t, n in nxt.items()]; quiet = (r.run_ms - sum(b - a for a, b in busy)) / 1000
    n = sum(1 for c in r.principal for x in r.spikes.get(c, []) if not any(a <= x < b for a, b in busy))
    return dict(spikes=n, seconds=quiet, rate_hz=n / len(r.principal) / quiet if quiet > 0 else None)

def _score(r):
    if r.trials is None: return None
    if r.criteria is None: r.notes.append('No criteria.json beside the trials, so they are not scored.'); return None
    F = _scorer(); rows = F.score_trials([(r.trials, r.spikes)], r.criteria); tab = F.table(rows); res = []
    for c in r.criteria['criteria']:
        ok, v = F.judge(tab, c); res.append(dict(id=c['id'], role=c.get('role', 'gate'), stat=c['stat'], arm=c['arm'], value=v, min=c.get('min'), max=c.get('max'), verdict='PASS' if ok else 'FAIL'))
    return dict(window_ms=r.criteria['window_ms'], min_spikes=r.criteria.get('respond_min_spikes', 1), table=tab, criteria=res)

def _misfit(r, types):
    """Why this recording can't be of a model with these cells, or None."""
    top = max(set(r.spikes) | (r.principal or set()) | (r.inter or set()), default=-1)
    if top >= len(types): return 'it has a cell with ID %d, but the model has %d cells' % (top, len(types))
    if r.principal and r.inter:
        both = {types[c] for c in r.principal} & {types[c] for c in r.inter}
        if both: return 'its principal cells and its interneurons are cells of the same type (%s) in the model' % ', '.join(sorted(both))
    return None

def measure(r, types=None):
    """All measures of one recording, as plain data for results.json and the report."""
    d = dict(name=r.name, format=r.format, files=[os.path.basename(f) for f in r.files], run_ms=r.run_ms, gaba=r.gaba, background_input=r.background_input, notes=r.notes)
    why = _misfit(r, types) if types else None
    if why: return dict(d, misfit='Not measured, as the recording does not fit the model: %s.' % why, activity=[], recall=[], encoding=[], background=None, score=None)
    nxt = _next_onsets(r); groups = {}; enc = []
    for e in r.events: groups.setdefault((e['pattern'], e['kind']), []).append(e)
    for p in sorted({k[0] for k in groups}, key=str):
        e = next(e for e in r.events if e['pattern'] == p)
        enc.append(dict(pattern=p, chosen=len(e['members']), encoded=None if e['encoded'] is None else len(e['encoded']),
                        recruited=None if e['encoded'] is None else len(e['encoded'] - e['members']), missing=None if e['encoded'] is None else len(e['members'] - e['encoded'])))
    rank = lambda k: (str(k[0]), groups[k][0].get('stage', 0), ORDER.index(k[1]) if k[1] in ORDER else -1, -len(groups[k][0]['cue']), k[1])
    recall = [dict(pattern=k[0], cue=k[1], **_group(r, groups[k], nxt)) for k in sorted(groups, key=rank)]
    return dict(d, misfit=None, activity=_activity(r, types), recall=recall, encoding=enc, background=_background(r, nxt), score=_score(r))

# ---------- text
_f = lambda x, d=1: '-' if x is None else '%.*f' % (d, x)
_pc = lambda x: '-' if x is None else '%.0f%%' % (100 * x)

def _each(v, f):
    """The value of every event, or their median and range when there are many."""
    w = [x for x in v if x is not None]
    return ', '.join(map(f, v)) if len(v) <= 12 or not w else 'median %s (%s to %s)' % (f(_med(w)), f(min(w)), f(max(w)))

def text(d):
    """The measures of one recording as lines of text."""
    L = ['recording %s (%s; GABA %s; %s)' % (d['name'], d['format'], {True: 'on', False: 'off', None: 'not stated'}[d['gaba']], ', '.join(d['files']))]
    L += ['  NOTE ' + n for n in d['notes']]
    if d['misfit']: return L + ['  ' + d['misfit']]
    for a in d['activity']: L.append('  activity %s: %d%s cells fired, %d spikes, %s Hz per cell' % (a['type'], a['fired'], '' if a['cells'] is None else ' of %d' % a['cells'], a['spikes'], _f(a['rate_hz'], 3)))
    for e in d['encoding']:
        L.append('  memory%s: %d cells chosen' % ('' if e['pattern'] is None else ' %s' % e['pattern'], e['chosen']) + ('' if e['encoded'] is None else '; %d spiked in encoding (%d recruited, %d chosen cells silent)' % (e['encoded'], e['recruited'], e['missing'])))
    for g in d['recall']:
        L.append('  %s%s x%d: uncued members recalled %s; latency median %s ms, spread (SD) %s ms; spikes per firing member %s, burst %s; duration median %s ms (max %s); first interneuron spike after %s ms; '
                 'late spikes %s; spurious cells %s' % ('' if g['pattern'] is None else 'memory %s, ' % g['pattern'], g['cue'], g['events'], _each(g['recall_fraction'], _pc), _f(g['latency_ms']), _f(g['latency_sd_ms']),
                 _f(g['spikes_per_member']), _pc(g['burst_fraction']), _f(_med(g['duration_ms'])), _f(max(g['duration_ms'])), _f(g['inhibition_delay_ms']),
                 '-' if None in g['late_spikes'] else sum(g['late_spikes']), sum(g['spurious'])) + ('; spikes per cue spike %s' % _each(g['spikes_per_cue_spike'], lambda x: '%.2f' % x) if g['spikes_per_cue_spike'] else ''))
        if g['members_tested']: L.append('      of %d members: core %d, sometimes %d, never %d' % (g['members_tested'], g['core'], g['sometimes'], g['never']))
    b = d['background']
    if b: L.append('  background: %d principal-cell spikes in %.1f s outside events = %s Hz per cell%s' % (b['spikes'], b['seconds'], _f(b['rate_hz'], 3), '; the run had no background input' if d['background_input'] is False else ''))
    if d['score']:
        for c in d['score']['criteria']: L.append('  criterion %s (%s, %s, arm %s): %s' % (c['id'], c['role'], c['stat'], c['arm'], c['verdict']))
    return L
