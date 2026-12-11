"""Engram membership check on John's STDP recall runs (Dec 6 membership definition).

For a confirm run (raw_<net>_<tr>_Gon.json) and its training run (raw_<net>_<tr>.json):
- E: pyramidal cells that spiked during encoding (training spikes_per_cell), split into
  forced members and recruited non-members, with spike counts relative to the dose.
- For each recall event: cells firing within W ms of cue onset (excluding cue cells).
- Per-cell retrieval probability at each cue size: events where the cell was uncued and fired /
  events where it was uncued.
- Core at a cue size: cells retrieved in >= THR of the events where they were uncued.
- Non-member pyramidal spikes during recall, split into inside E and outside E.
"""
import json, sys, collections, statistics as st

W = 50.0      # ms after cue onset
THR = 0.8     # reliability threshold for the core


def load(p):
    return json.load(open(p))


def analyse(conf_path, train_path):
    c = load(conf_path); tr = load(train_path)
    pyr = set(c['pyr']); mem = set(c['members'])
    dose = tr.get('dose')
    spc = {int(k): v for k, v in tr['spikes_per_cell'].items()}
    E_all = {k for k in spc if k in pyr}
    E_rec = {k: spc[k] for k in E_all if k not in mem}
    print(f"== {c['tag']}  (train {tr['tag']}, dose {dose}, {len(mem)} members, {len(pyr)} pyramidal)")
    print(f"  Encoding: {len(E_all)} pyramidal cells spiked; {len(mem & E_all)} members, {len(E_rec)} recruited non-members")
    if E_rec:
        vals = sorted(E_rec.values(), reverse=True)
        print(f"    recruited non-member spike counts (dose {dose}): {vals[:20]}{' ...' if len(vals) > 20 else ''}")
        print(f"    recruited with >= dose/2 spikes: {sum(v >= dose / 2 for v in vals)}; with >= 10% of dose: {sum(v >= dose / 10 for v in vals)}")
    sp = {int(k): v for k, v in c['spikes'].items()}

    def fired(cell, t):
        return any(t <= x < t + W for x in sp.get(cell, []))

    by_kind = collections.defaultdict(list)
    for ev in c['events']:
        by_kind[ev['kind']].append(ev)
    for kind in ('full', 'p75', 'p50', 'p25', 'p1', 'unrel', 'blank'):
        evs = by_kind.get(kind, [])
        if not evs:
            continue
        uncued_n = collections.Counter(); uncued_hit = collections.Counter()
        frac = []; nonmem_inE = []; nonmem_outE = []; nonmem_cells_outE = collections.Counter()
        for ev in evs:
            t = ev['t']; cue = set(ev['cue'])
            un = mem - cue
            hits = {m for m in un if fired(m, t)}
            for m in un:
                uncued_n[m] += 1
                if m in hits:
                    uncued_hit[m] += 1
            frac.append(len(hits) / len(un) if un else float('nan'))
            nm = {p for p in pyr - mem - cue if fired(p, t)}
            nonmem_inE.append(len(nm & E_all)); nonmem_outE.append(len(nm - E_all))
            for p in nm - E_all:
                nonmem_cells_outE[p] += 1
        prob = {m: uncued_hit[m] / uncued_n[m] for m in uncued_n}
        core = sorted(m for m, pr in prob.items() if pr >= THR)
        never = sorted(m for m, pr in prob.items() if pr == 0)
        mid = len(prob) - len(core) - len(never)
        fr = ', '.join(f"{100 * f:.0f}%" for f in frac)
        print(f"  {kind:5s} x{len(evs)}: uncued members recalled per event: {fr}")
        if kind in ('p75', 'p50', 'p25'):
            print(f"         per-member retrieval prob: core (>= {THR:.0%}) {len(core)}, never {len(never)}, in between {mid}, of {len(prob)} members")
        print(f"         non-member pyramidal cells firing per event: inside E {nonmem_inE}, outside E {nonmem_outE}")
    return


if __name__ == '__main__':
    args = sys.argv[1:]
    for i in range(0, len(args), 2):
        analyse(args[i], args[i + 1])
        print()
