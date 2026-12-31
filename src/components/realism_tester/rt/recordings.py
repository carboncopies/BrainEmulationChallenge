"""(added 2026-12-31) Spike data of a model: finding it, and reading it into one form (class Recording), whatever file it comes in.
rt/dynamics.py measures from that form only, so a new file format needs a reader here and nothing else.

Recognized by content, not by file name:
  recall        a recall run of John's stdp_enc protocol (raw_<net>_<training>_Gon.json / _Goff.json: spikes, events with their cue, members, pyr, ints).
                The training run it names in train_raw (spikes_per_cell) gives the encoded set, when that file is there too.
  data-science  <x>-spikes.csv (neuron_id,spike_time_ms) with trial_map.json and network_config.json, as the data science stack uses, and trials.json of
                LIFtest.py, which says which cells were cued. Without trials.json nobody knows which cells were cued, so recall isn't measured.
  trials        trials.json + spikes.json, and criteria.json when there is one (spike_analysis/fscore.py scores them)
  spike times   what NES GetSpikeTimes returns, as it is or as {cell id: [ms, ...]}: general activity only
Any of them may be compressed (.zst, .gz). Membrane potentials are not read.

Where NES storage keeps recordings is not decided yet (2026-12-31: a stored kind 'recording' is planned together with the data science stack). Until then
in_storage() looks for <base>/<owner>/Recordings/<id>/metadata.json with the links NES gives every item made by a simulation. Only that function knows the layout."""
import csv, glob, json, os
from . import nes_metadata as NM, textio

class Recording:
    """spikes      {cell id: sorted times in ms}; cell ids are NES neuron IDs, which are the positions of the cells in the model
    principal, inter   sets of cell ids, or None when the files don't say
    events      [{t, kind, cue (set), members (set the event's memory was given), encoded (set that spiked in encoding, or None), pattern}], by time
    other_onsets   onsets of trials that are no recall events (training): their time is not background
    run_ms      length of the run or None; gaba, background_input   True / False / None (not known)"""
    def __init__(self, name, fmt, files, spikes, **kw):
        self.name, self.format, self.files = name, fmt, list(files)
        self.spikes = {int(k): sorted(float(t) for t in v) for k, v in spikes.items()}
        self.principal = self.inter = self.run_ms = self.gaba = self.background_input = self.trials = self.criteria = None
        self.events, self.other_onsets, self.notes = [], [], []
        for k, v in kw.items():
            if not hasattr(self, k): raise TypeError(k)
            setattr(self, k, v)
        self.events = sorted(self.events, key=lambda e: e['t'])

# ---------- recognizing files
def _numeric_keys(d): return bool(d) and all(str(k).isdigit() for k in d)

def kind_of(doc):
    """What a parsed JSON file is, or None when it is nothing we know."""
    if isinstance(doc, list): return 'trial_map' if doc and all(isinstance(t, dict) and {'case', 't_start', 't_end'} <= set(t) for t in doc) else None
    if not isinstance(doc, dict): return None
    if isinstance(doc.get('spikes'), dict): return 'recall' if {'events', 'members', 'pyr', 'ints'} <= set(doc) else 'run'
    if 'spikes_per_cell' in doc and 'members' in doc: return 'training'
    if isinstance(doc.get('SpikeTimes'), dict): return 'nes_spikes'
    if isinstance(doc.get('trials'), list) and doc['trials']:
        t = doc['trials'][0]; return 'trials' if 't_on_ms' in t else 'liftest_trials' if {'phase', 't_ms', 'stimulated'} <= set(t) else None
    if 'criteria' in doc and 'window_ms' in doc: return 'criteria'
    if isinstance(doc.get('neurons'), dict): return 'network_config'
    if _numeric_keys(doc) and all(isinstance(v, list) and all(isinstance(x, (int, float)) for x in v[:3]) for v in doc.values()): return 'spikes'
    return None

def _load(path):
    with textio.open_text(path) as f: return json.load(f)

def _files(path):
    """JSON files and spike CSV files at path (a file, or a folder and up to 3 levels below it), one per logical file."""
    if os.path.isfile(path): return [path]
    out = []
    for depth in range(4):
        for pat in ('*.json', '*spikes*.csv'): out += textio.find(os.path.join(glob.escape(path), *(['*'] * depth), pat))
    return [p for p in sorted(set(out)) if not textio.strip(p).endswith('metadata.json') and not os.path.islink(p)]

def _stem(path): return os.path.splitext(os.path.basename(textio.strip(path)))[0]

# ---------- one reader per format
def _recall(path, d, trainings):
    r = Recording(d.get('tag') or _stem(path), 'recall', [path], d['spikes'], principal=set(d['pyr']), inter=set(d['ints']), run_ms=d.get('run_ms'),
                  gaba=(d.get('design') or {}).get('gaba'), background_input=None if d.get('n_setstd') is None else d['n_setstd'] > 0)
    want = _stem(d['train_raw']) if d.get('train_raw') else None; hit = trainings.get(want); enc = None
    if hit:
        r.files.append(hit[0]); enc = {int(k) for k, n in hit[1]['spikes_per_cell'].items() if n} & r.principal
    else: r.notes.append('The training run%s was not found, so the cells chosen for the memory are taken as its members, without checking that they spiked in encoding.' % (' (%s)' % want if want else ''))
    r.events = sorted((dict(t=float(e['t']), kind=e['kind'], cue=set(e['cue']), members=set(d['members']), encoded=enc, pattern=None) for e in d['events']), key=lambda e: e['t'])
    return r

def _read_csv(path):
    out = {}
    with textio.open_text(path) as f:
        rows = csv.reader(f); head = next(rows, None)
        if not head or [h.strip() for h in head[:2]] != ['neuron_id', 'spike_time_ms']: return None
        for row in rows:
            if row: out.setdefault(int(float(row[0])), []).append(float(row[1]))
    return out

def _data_science(path, spikes, near):
    tm, cfg, tr = near.get('trial_map'), near.get('network_config'), near.get('liftest_trials')
    r = Recording(_stem(path), 'data-science', [path] + [x[0] for x in (tm, cfg, tr) if x], spikes)
    if tm: r.run_ms = max([t['t_end'] for t in tm[1]] + [s[-1] for s in r.spikes.values() if s])
    if cfg:
        role = {int(k): v.get('role') for k, v in cfg[1]['neurons'].items()}; inter = {k for k, v in role.items() if v == 'interneuron'}; pyr = {k for k, v in role.items() if v == 'principal'}
        if pyr: r.principal, r.inter = pyr, inter
    if not tr:
        if r.principal: r.notes.append('No trials.json: which cells were cued is not known, so recall is not measured.')
        return r
    if r.principal is None: r.notes.append('No network_config.json that says which cells are principal cells and which interneurons, so recall is not measured.'); return r
    pat = tr[1].get('pattern_neurons') or []; T = tr[1]['trials']; members = {}; enc = {}
    for t in T:
        p = t['pattern']; members.setdefault(p, (set(pat[p]) if p < len(pat) else {int(k) for k, v in cfg[1]['neurons'].items() if v.get('pattern') == p}) & r.principal)
        if t['phase'] == 'encode':
            r.other_onsets.append(float(t['t_ms'])); a, b = t['t_ms'], t['t_ms'] + t['window_ms']
            enc.setdefault(p, set()).update(c for c in r.principal if any(a <= x < b for x in r.spikes.get(c, [])))
    r.events = sorted((dict(t=float(t['t_ms']), kind='cue %d of %d' % (len(t['stimulated']), len(members[t['pattern']])), cue=set(t['stimulated']), members=members[t['pattern']],
                            encoded=enc.get(t['pattern']), pattern=t['pattern'] if len(members) > 1 else None) for t in T if t['phase'] == 'retrieve'), key=lambda e: e['t'])
    return r

def _flat(d): return {k: (v.get('tSpike_ms', []) if isinstance(v, dict) else v) for k, v in d.items()}

def read(path):
    """(recordings, notes) from a file or a folder. notes names files that look like spike data but can't be read."""
    docs, csvs, notes, out = {}, [], [], []
    for p in _files(path):
        try:
            if textio.strip(p).endswith('.csv'):
                s = _read_csv(p)
                if s is not None: csvs.append((p, s))
                continue
            d = _load(p); k = kind_of(d)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e: notes.append('%s could not be read: %s: %s' % (os.path.basename(p), type(e).__name__, e)); continue
        if k: docs.setdefault(k, []).append((p, d))
    folder = lambda p: os.path.dirname(os.path.abspath(p))
    def near(p):   # the companion files in the same folder
        return {k: next((x for x in v if folder(x[0]) == folder(p)), None) for k, v in docs.items()}
    trainings = {_stem(p): (p, d) for p, d in docs.get('training', [])}; used = set()
    jobs = [(p, lambda p=p, d=d: _recall(p, d, trainings)) for p, d in docs.get('recall', [])] + [(p, lambda p=p, s=s: _data_science(p, s, near(p))) for p, s in csvs]
    for p, d in docs.get('trials', []):
        same = [x for x in docs.get('spikes', []) + docs.get('nes_spikes', []) if folder(x[0]) == folder(p)]
        hit = next((x for x in same if _stem(x[0]) == _stem(p).replace('trials', 'spikes')), None)
        if not hit: notes.append('%s has no spikes file beside it' % os.path.basename(p)); continue
        used.add(hit[0]); crit = near(p).get('criteria')
        jobs.append((p, lambda p=p, d=d, hit=hit, crit=crit: Recording(os.path.basename(folder(p)) if _stem(p) == 'trials' else _stem(p), 'trials', [p, hit[0]] + ([crit[0]] if crit else []),
                                                                     _flat(hit[1].get('SpikeTimes', hit[1])), trials=d['trials'], criteria=crit[1] if crit else None)))
    jobs += [(p, lambda p=p, d=d: Recording(_stem(p), 'spike times', [p], _flat(d.get('SpikeTimes', d)))) for k in ('spikes', 'nes_spikes') for p, d in docs.get(k, []) if p not in used]
    jobs += [(p, lambda p=p, d=d: Recording(d.get('name') or _stem(p), 'spike times', [p], _flat(d['spikes']), run_ms=d.get('run_ms') or d.get('sim_time_ms'))) for p, d in docs.get('run', [])]
    for p, job in jobs:
        try: out.append(job())
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as e: notes.append('%s could not be read: %s: %s' % (os.path.basename(p), type(e).__name__, e))
    return sorted(out, key=lambda r: r.name), notes

# ---------- finding the recordings of a stored item
def in_storage(path):
    """[(folder, note or None)] of the recordings whose metadata links them to the stored model or Netmorph output at path, and a list of notes on those left out.

    A model: recordings of simulations that loaded it (links.loaded_from, same content), or of the simulation it was saved from.
    A Netmorph output: recordings of simulations grown from it (links.netmorph_output)."""
    item = os.path.abspath(textio.strip(path)); kind = os.path.basename(os.path.dirname(item)); owner_dir = os.path.dirname(os.path.dirname(item)); name = os.path.basename(item)
    if kind not in ('Models', 'NetmorphOutput'): return [], []
    owner = os.path.basename(owner_dir); doc = NM.read_metadata(path) or {}; found, notes = [], []
    sha = next((f.get('sha256') for f in (doc.get('nes') or {}).get('files') or [] if isinstance(f, dict)), None); sim = (doc.get('links') or {}).get('simulation')
    for f in sorted(glob.glob(os.path.join(glob.escape(os.path.dirname(owner_dir)), '*', 'Recordings', '*'))):
        if os.path.islink(f) or not os.path.isdir(f): continue
        links = (NM.read_metadata(f) or {}).get('links') or {}; lf = links.get('loaded_from') or {}
        if kind == 'NetmorphOutput':
            if links.get('netmorph_output') == name: found.append((f, 'Made with a network grown from this Netmorph output; its weights may have been changed since.'))
        elif lf.get('kind') == 'Model' and lf.get('id') == name and lf.get('owner', owner) == owner:
            if sha and lf.get('sha256') and sha != lf['sha256']: notes.append('Recording %s was made with an earlier version of this model and is left out.' % os.path.basename(f))
            else: found.append((f, None if sha and lf.get('sha256') else 'Whether the model has changed since this recording is not known.'))
        elif sim and links.get('simulation') == sim: found.append((f, 'Made in the simulation this model was saved from; weights may have changed between the two.'))
    return found, notes
