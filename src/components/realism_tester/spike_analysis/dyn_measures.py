"""Dynamic measures on a John recall run (raw_*_Gon / _Goff json). Report only, no targets.

Per cue kind: recall fraction of uncued members, first-spike latency and spread of retrieved cells,
spikes per firing member and burst fraction (>= 2 spikes < 6 ms apart), event duration (onset to last
pyramidal spike within 500 ms), first interneuron spike relative to first retrieved-member spike,
pyramidal spikes 100-2500 ms after onset, and background pyramidal rate between events.
"""
import json, sys, statistics as st

W = 50.0; WMAX = 500.0


def med(x):
    return f"{st.median(x):.1f}" if x else "-"


def run(path):
    d = json.load(open(path))
    pyr = set(d['pyr']); ints = set(d['ints']); mem = set(d['members'])
    sp = {int(k): sorted(v) for k, v in d['spikes'].items()}
    gaba = d['design'].get('gaba')
    print(f"== {d['tag']} (GABA {gaba})")
    onsets = sorted(ev['t'] for ev in d['events'])
    kinds = {}
    for ev in d['events']:
        kinds.setdefault(ev['kind'], []).append(ev)
    for kind in ('full', 'p75', 'p50', 'p25', 'p1', 'unrel', 'blank'):
        evs = kinds.get(kind)
        if not evs:
            continue
        rec = []; lat_med = []; lat_sd = []; spc = []; burst = []; dur = []; inh = []; late = []; gain = []
        for ev in evs:
            t = ev['t']; cue = set(ev['cue'])
            first = {}
            for m in mem - cue:
                s = [x for x in sp.get(m, []) if t <= x < t + W]
                if s:
                    first[m] = s[0] - t
            un = mem - cue
            rec.append(len(first) / len(un) if un else 1.0)
            if len(first) >= 2:
                lat_med.append(st.median(first.values())); lat_sd.append(st.pstdev(first.values()))
            for m in mem:
                s = [x for x in sp.get(m, []) if t <= x < t + W]
                if s:
                    spc.append(len(s))
                    burst.append(any(b - a < 6.0 for a, b in zip(s, s[1:])))
            last = [x for p in pyr for x in sp.get(p, []) if t <= x < t + WMAX]
            dur.append(max(last) - t if last else 0.0)
            late.append(sum(1 for p in pyr for x in sp.get(p, []) if t + 100 <= x < t + 2500))
            if first:
                f0 = t + min(first.values())
                ii = [x for i in ints for x in sp.get(i, []) if f0 <= x < t + W]
                if ii:
                    inh.append(min(ii) - f0)
            if kind == 'unrel':
                ncue = sum(1 for c in cue for x in sp.get(c, []) if t <= x < t + W)
                nother = sum(1 for p in pyr - cue for x in sp.get(p, []) if t <= x < t + W)
                gain.append(nother / ncue if ncue else 0.0)
        bf = f"{100 * sum(burst) / len(burst):.0f}%" if burst else "-"
        print(f"  {kind:5s} x{len(evs)}: recall {', '.join(f'{100*r:.0f}%' for r in rec)}; latency med {med(lat_med)} ms, spread (SD) {med(lat_sd)} ms; "
              f"spikes/firing member med {med(spc)}, burst {bf}; duration med {med(dur)} ms (max {max(dur):.0f}); "
              f"first int spike after first retrieved {med(inh)} ms; pyr spikes 100-2500 ms {sum(late)}"
              + (f"; unrelated gain {', '.join(f'{g:.2f}' for g in gain)}" if gain else ""))
    # background: pyramidal spikes outside [onset, onset+500 ms], before the run end
    busy = sum(WMAX for _ in onsets); total = d['run_ms'] - busy
    n_bg = sum(1 for p in pyr for x in sp.get(p, []) if not any(o <= x < o + WMAX for o in onsets))
    print(f"  background: {n_bg} pyramidal spikes in {total/1000:.1f} s outside events = {n_bg / len(pyr) / (total/1000):.3f} Hz per cell")


for p in sys.argv[1:]:
    run(p)
