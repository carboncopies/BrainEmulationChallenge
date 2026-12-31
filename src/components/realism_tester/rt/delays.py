"""Onset delays of the synapses (added 2026-12-31, Node 20261214232830.2). NES model files of LIFC neurons store OnsetDelay_ms per receptor: the time from
the presynaptic spike to the start of the conductance, i.e. conduction along the axon plus the synaptic delay (NES Docs/LIFC.md). Paired
recordings report the same interval as "latency", so the literature values are compared directly.

One delay per contact (AMPA or GABA record; contacts of a cell on itself left out), in model type names like every other metric:
  onset_delay.<T>.to.<U>          distribution over the contacts, ms
  onset_delay_distinct.<T>.to.<U> number of different values (rounded to 0.001 ms). 1 = every contact has the same delay
  delay_dist_corr.<T>.to.<U>      correlation between delay and distance along the axon; only when the delays differ
  delay_speed.<T>.to.<U>          conduction velocity the delays imply, m/s: 1 / slope of the straight line through delay against distance;
                                  only when distance explains at least half of the variance (corr^2 >= 0.5) and delays grow with it
  delay_no_reason                 share of contacts whose delay the profile gives no reason for; only when the profile has "delays"
Distance: path along the axon from where it leaves the soma to the synapse (NES model files of version 1 grown by Netmorph). Without stored neurite
trees: the straight line from the presynaptic soma to the synapse, which is shorter than the axon, so the speed comes out too low.

Circuits whose delays were set by hand (OnsetDelay_ms) need a reason for each value, in the profile:
  "delays": {"status": "...", "set": [{"pathway": "pyramidal->interneuron", "ms": 1.0, "reason": "..."}, ...]}   (profile type names; several per pathway)
Table (results.json 'tables'.delays): one row per pathway with contacts."""
import numpy as np
from .stats import summ, single

SAME_MS = 0.005      # a delay matches a value in the profile within this
MIN_R2 = 0.5; MAX_VALUES = 8

def _distance(m):
    path = getattr(m, 'syn_pre_path', None)
    if path is not None and np.isfinite(path).any(): return np.asarray(path, float), 'path along the axon'
    return np.linalg.norm(m.syn_xyz - m.soma[m.syn_pre], axis=1), 'straight line from the presynaptic soma'

def _tie(d, x):
    """(correlation, speed in m/s) of delays d (ms) against distances x (um); None where it cannot be told."""
    ok = np.isfinite(x); d, x = d[ok], x[ok]
    if len(d) < 3 or np.ptp(d) < 1e-3 or np.ptp(x) < 1e-3: return None, None
    r = float(np.corrcoef(x, d)[0, 1]); slope = float(np.polyfit(x, d, 1)[0])   # ms per um
    return r, (1e-3 / slope if slope > 0 and r * r >= MIN_R2 else None)          # 1 um/ms = 1e-3 m/s

def compute(m, tmap=None, profile_delays=None, raw=None):
    """(metrics, table rows, notes)"""
    tmap = tmap or {}; P = lambda t: tmap.get(t, t); d = getattr(m, 'syn_delay', None)
    if d is None: return {}, [], ['onset delays are not in this input: they need a NES model file of LIFC neurons (Netmorph output and SC models have none)']
    ct = np.array(m.cell_type); ok = m.syn_pre != m.syn_post; x, kind = _distance(m); res = {}; rows = []; notes = []; without = 0; total = int(ok.sum())
    given = (profile_delays or {}).get('set'); one = set()
    for t in m.types:
        for u in m.types:
            s = ok & (ct[m.syn_pre] == t) & (ct[m.syn_post] == u); n = int(s.sum())
            if not n: continue
            key = '%s.to.%s' % (t, u); v = d[s]; vals, cnt = np.unique(np.round(v, 3), return_counts=True)
            res['onset_delay.' + key] = summ(v); res['onset_delay_distinct.' + key] = single(len(vals)); r, speed = _tie(v, x[s])
            if raw is not None: raw['onset_delay.' + key] = np.asarray(v, float)
            if r is not None: res['delay_dist_corr.' + key] = single(r, kind)
            if speed is not None: res['delay_speed.' + key] = single(speed, kind)
            row = dict(pre=P(t), post=P(u), contacts=n, distinct=len(vals), **{q: res['onset_delay.' + key][q] for q in ('mean', 'median', 'min', 'max', 'p10', 'p90')},
                       values=[[float(a), int(b)] for a, b in zip(vals, cnt)] if len(vals) <= MAX_VALUES else None,
                       distance_median_um=float(np.nanmedian(x[s])) if np.isfinite(x[s]).any() else None, distance_kind=kind, corr=r, speed_mps=speed, reasons=None, no_reason=None)
            if len(vals) == 1: one.add(float(vals[0]))
            if given is not None:
                mine = [e for e in given if e['pathway'] == '%s->%s' % (P(t), P(u)) and str(e.get('reason') or '').strip()]
                hit = np.zeros(n, bool)
                for e in mine: hit |= np.abs(v - e['ms']) <= SAME_MS
                row['reasons'] = [dict(ms=e['ms'], reason=e['reason'], contacts=int((np.abs(v - e['ms']) <= SAME_MS).sum())) for e in mine]
                row['no_reason'] = int((~hit).sum()); without += row['no_reason']
            rows.append(row)
    if given is not None and total: res['delay_no_reason'] = single(without / total, 'contacts whose delay has no reason in the profile')
    if rows and all(r['distinct'] == 1 for r in rows) and len(one) == 1:
        notes.append('every synapse has the same onset delay, %.4g ms: the delays of this model do not depend on how far a synapse is along the axon' % one.pop())
    nm = m.meta.get('netmorph_index')
    if given is None and rows and nm is not None and any(i < 0 for i in nm):
        notes.append('this model has neurons that Netmorph did not grow, so their delays were chosen by whoever built it: the profile should give a reason for each value ("delays" in the profile, see the README)')
    if m.meta.get('nmda_other_delay'): notes.append('%d NMDA receptors have another onset delay than the AMPA receptor at the same synapse; the delays shown are those of AMPA and GABA' % m.meta['nmda_other_delay'])
    return res, sorted(rows, key=lambda r: -r['contacts']), notes
