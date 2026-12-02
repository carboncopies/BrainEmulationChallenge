"""Timing-objective extractor. Works on
  * NES raw run JSON (partial_cue run_pl / neuron_reset_ahp / math_tests p2 / std_nes / gaba_vm): keys 'spikes' {cell: [t_ms]}, 'events' [{t, cue, kind}], 'A' (members)
    plus optional Vm npz (gaba_vm vm_*.npz: t, vm[cells, steps]);
  * reduced-model output (rnt.sim raster (S, E, M) + meta, optional Vm).
Everything is per event, measured from the event onset t (first cue spike). Cells: members (pyramids of the assembly), interneurons (IDs 96-115 in NES,
indices npyr.. in rnt). Usage: python timing.py RAW.json [VM.npz]  -> prints per-kind summary JSON."""
import sys, json, numpy as np
WIN = 450.0          # event window (ms)
BURST_ISI = 10.0     # spikes closer than this belong to one burst (CA3 complex-spike ISI ~3-10 ms; see lit_timing.md)
BANDS = dict(theta=(4, 12), gamma=(30, 80), ripple=(140, 220))

def event_metrics(sp_mem, sp_int, cue_idx, t0, sp_non=None, vm_mem=None, vm_t=None):
    """sp_mem: list (per member) of spike-time arrays (absolute ms); sp_int: list per interneuron; cue_idx: member indices that were cued;
    t0: event onset. vm_mem: (members, steps) Vm on time axis vm_t (absolute) or None. Returns dict of timing quantities (NaN = not defined)."""
    nan = float('nan'); w = lambda x: x[(x >= t0) & (x < t0 + WIN)] - t0
    mem = [w(np.asarray(s, float)) for s in sp_mem]; itn = [w(np.asarray(s, float)) for s in sp_int]
    cue = set(cue_idx); nonc = [i for i in range(len(mem)) if i not in cue]
    first_nc = [m[0] for i, m in enumerate(mem) if i in nonc and len(m)]
    r = dict(n_members=len(mem), n_cue=len(cue))
    r['complete'] = bool(nonc) and all(len(mem[i]) and mem[i][0] < 30.0 for i in nonc)
    r['recruit_frac'] = (sum(1 for i in nonc if len(mem[i]) and mem[i][0] < 30.0) / len(nonc)) if nonc else nan
    r['lat_pyr_med'] = float(np.median(first_nc)) if first_nc else nan       # non-cue member first-spike latency
    r['lat_pyr_first'] = float(min(first_nc)) if first_nc else nan
    cnt = [len(mem[i]) for i in nonc if len(mem[i])]
    r['spk_per_member'] = float(np.mean(cnt)) if cnt else 0.0                  # spikes per recruited non-cue member per event
    # bursts: per recruited non-cue member, spikes within BURST_ISI chains starting at its first spike
    bl, isis = [], []
    for i in nonc:
        s = mem[i]
        if not len(s): continue
        k = 1
        while k < len(s) and s[k] - s[k - 1] <= BURST_ISI: isis.append(s[k] - s[k - 1]); k += 1
        bl.append(k)
    r['first_burst_len'] = float(np.mean(bl)) if bl else 0.0
    r['burst_frac'] = float(np.mean([b >= 2 for b in bl])) if bl else 0.0
    r['isi_med'] = float(np.median(isis)) if isis else nan
    r['single_frac'] = float(np.mean([len(mem[i]) == 1 for i in nonc if len(mem[i])])) if cnt else nan
    allm = np.concatenate([m for m in mem]) if mem else np.array([])
    r['last_member'] = float(allm.max()) if len(allm) else nan                # event duration (members)
    r['late_member'] = int((allm >= 15.0).sum())
    alli = np.concatenate(itn) if itn else np.array([])
    r['n_int_fired'] = int(sum(1 for x in itn if len(x)))
    r['int_spikes'] = int(len(alli))
    fi = float(alli.min()) if len(alli) else nan
    r['lat_int_abs'] = fi
    r['lat_int_rel'] = (fi - min(first_nc)) if (first_nc and len(alli)) else nan   # interneuron first spike after first recruited pyramid
    # suppression: time from first interneuron spike to the last member spike (<= 0: members had stopped before GABA arrived)
    r['supp'] = (r['last_member'] - fi) if (len(alli) and len(allm)) else nan
    if sp_non is not None:
        r['nonmember_spikes'] = int(sum(len(w(np.asarray(s, float))) for s in sp_non))
    # rhythmicity: power fraction of the population (members + int) spike count (1 ms bins) in each band, window 0-WIN
    allp = np.concatenate([allm, alli]) if len(alli) else allm
    if len(allp) >= 8:
        x = np.histogram(allp, bins=np.arange(0, WIN + 1, 1.0))[0].astype(float); x -= x.mean()
        P = np.abs(np.fft.rfft(x)) ** 2; fq = np.fft.rfftfreq(len(x), d=1e-3); tot = P[1:].sum()
        for b, (lo, hi) in BANDS.items(): r['pow_' + b] = float(P[(fq >= lo) & (fq < hi)].sum() / tot) if tot > 0 else nan
    else:
        for b in BANDS: r['pow_' + b] = nan
    # recovery (Vm only): time after the last member spike until the median member Vm is back within 1 mV of its pre-event baseline
    r['recovery'] = nan
    if vm_mem is not None and len(allm):
        vt = np.asarray(vm_t, float); pre = (vt >= t0 - 20) & (vt < t0)
        if pre.any():
            base = np.median(vm_mem[:, pre], axis=1); dev = np.median(np.abs(vm_mem - base[:, None]), axis=0)
            after = vt >= t0 + r['last_member'] + 3.0   # skip the spike/reset itself
            ok = np.where(after & (dev <= 1.0))[0]
            if len(ok):
                # first time from which it stays within 1 mV for 20 ms
                for j in ok:
                    seg = (vt >= vt[j]) & (vt < vt[j] + 20.0)
                    if (dev[seg] <= 1.0).all(): r['recovery'] = float(vt[j] - (t0 + r['last_member'])); break
    return r

def from_nes(raw, vm=None, n_pyr=96, n_cells=116):
    """raw: NES raw dict (run_pl family). vm: dict(t, vm) or None. Returns list of (event dict, metrics)."""
    A = raw['A']; sp = {int(k): np.asarray(v, float) for k, v in raw['spikes'].items()}; e0 = np.array([])
    ints = list(range(n_pyr, n_cells)); nonm = [c for c in range(n_pyr) if c not in set(A)]
    out = []
    for e in raw['events']:
        t = float(min(tc for tc, c in e['cues'])) if e.get('cues') else float(e['t'])
        idx = [A.index(c) for c in e['cue'] if c in A]
        vm_m = vt = None
        if vm is not None:
            vt = vm['t']
            if t + WIN <= vt[-1]: vm_m = vm['vm'][A]
        m = event_metrics([sp.get(c, e0) for c in A], [sp.get(c, e0) for c in ints], idx, t, sp_non=[sp.get(c, e0) for c in nonm if c not in set(e['cue'])], vm_mem=vm_m, vm_t=vt)   # cued non-members (unrel cues) excluded
        out.append((dict(kind=e['kind'], t=t, label=e.get('label')), m))
    return out

def from_rnt(raster, meta, npyr=17, dt=0.05, vm=None):
    """raster (S, E, M) from rnt.sim; meta from rnt.events_for; vm (S, E, npyr) or None."""
    tt = np.arange(raster.shape[0]) * dt; out = []
    for e, ev in enumerate(meta):
        R = raster[:, e, :]; sp = [tt[R[:, c] > 0] for c in range(R.shape[1])]
        m = event_metrics(sp[:npyr], sp[npyr:], ev['cue'], ev['t'], vm_mem=(vm[:, e, :].T if vm is not None else None), vm_t=tt)
        out.append((ev, m))
    return out

def summarize(rows, kinds=None):
    """per event kind: median of each numeric metric (NaN-aware) and n."""
    res = {}
    for ev, m in rows:
        if kinds and ev['kind'] not in kinds: continue
        res.setdefault(ev['kind'], []).append(m)
    out = {}
    for k, ms in res.items():
        d = dict(n=len(ms))
        for key in ms[0]:
            v = np.array([float(x[key]) for x in ms], float)
            d[key] = None if np.all(np.isnan(v)) else round(float(np.nanmedian(v)), 3)
        out[k] = d
    return out

if __name__ == '__main__':
    raw = json.load(open(sys.argv[1])); vm = None
    if len(sys.argv) > 2: z = np.load(sys.argv[2]); vm = dict(t=z['t'], vm=z['vm'])
    print(json.dumps(summarize(from_nes(raw, vm)), indent=1))
