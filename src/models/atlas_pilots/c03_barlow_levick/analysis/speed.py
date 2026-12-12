"""C2 speed regimes (report): veto set = dt < 0 with r <= 0.10 * R_pref (R_pref = max r over dt in [+2,+20]).
usage: speed.py score.json [out.json]"""
import json, sys
T = json.load(open(sys.argv[1]))['table']; out = {}
for arm in [a for a in ('V', 'V12', 'Vc', 'V12c', 'Vh', 'E0') if a in T]:
    r = {d: T[arm]['dt=%+d' % d]['mean_count'] for d in range(-20, 21)}
    rate = {d: T[arm]['dt=%+d' % d]['rate'] for d in range(-20, 21)}
    pref = max(r[d] for d in range(2, 21))
    vs = [d for d in range(-20, 0) if r[d] <= 0.1 * pref]
    o = dict(R_pref=round(pref, 3), veto_set=vs)
    if vs:
        fast, slow = max(vs), min(vs)
        contiguous = vs == list(range(slow, fast + 1))
        o.update(fast_edge=fast, slow_edge=slow, contiguous=contiguous, width_ms=fast - slow + 1,
                 high_speed_failure={d: round(r[d], 3) for d in range(fast + 1, 1)},
                 low_speed_failure={d: round(r[d], 3) for d in range(-20, slow)})
    out[arm] = o
s = json.dumps(out, indent=1); print(s)
if len(sys.argv) > 2: open(sys.argv[2], 'w').write(s)
