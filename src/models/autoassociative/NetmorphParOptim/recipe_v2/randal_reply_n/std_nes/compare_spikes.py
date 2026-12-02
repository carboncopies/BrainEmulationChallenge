#!/usr/bin/env python3
"""compare_spikes.py REF NEW : exact spike comparison (per cell, same count and times). prints JSON."""
import sys, json
def sp(fn): return {int(k): sorted(v) for k, v in json.load(open(fn))['spikes'].items()}
a, b = sp(sys.argv[1]), sp(sys.argv[2])
na, nb = sum(map(len, a.values())), sum(map(len, b.values()))
match = 0; maxdt = 0.0; cells_diff = sorted(set(a) ^ set(b))
for c in set(a) & set(b):
    if len(a[c]) == len(b[c]):
        match += len(a[c]); maxdt = max([maxdt] + [abs(x - y) for x, y in zip(a[c], b[c])])
    else: cells_diff.append(c)
print(json.dumps(dict(ref=sys.argv[1].split('randal_reply_n/')[-1], new=sys.argv[2].split('randal_reply_n/')[-1], n_ref=na, n_new=nb, matched_count=match, cells_with_diff=sorted(cells_diff), max_abs_dt_ms=maxdt, identical=(a == b))))
