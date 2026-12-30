"""ND (PREREG_ND.md §2.3): the frozen selection rules. Reads score JSONs of seed 63121 growths and prints a decision JSON.
IP* (Int->Pyr surface D_synmax), among growths with PP 1.0: B-05 mean (tester on w1; offline value if the tester failed) in 84-140 nS
  and A-09 mean in 2-12 -> the one closest to 112 nS (tie: smaller D). None: one fallback growth at the D where the line through the two
  nearest arms (bracketing pair, else the two highest or the two lowest D) reaches 112 nS, rounded to 0.01, clipped to [0.02, 1.0];
  if the fallback is scored and still fails, IP* = the arm closest to 112 nS and B-05 is labelled FAIL.
PP* (Pyr->Pyr), among growths with IP 0.1: A-08 PP mean synapses per pair (offline, = tester metric) in 0.75-2.5 ->
  1.0 if it passes (Randal), else the largest passing D. None: if every value is above 2.5, one fallback at PP 0.03; if that is scored and
  still fails, PP* = the value with spp nearest the band and A-08 PP is labelled FAIL.
Usage: nd_select.py <score.json> [...]  ->  {"ip": .., "pp": .., "fallback": [specs] or [], "labels": [...]}"""
import sys, json
B_LO, B_HI, B_C = 84.0, 140.0, 112.0


def b05(T):
    t = T.get('B05_tester') or []
    v = t[0].get('value') if t else None
    if isinstance(v, dict): v = v.get('mean')
    return float(v) if v is not None else T['offline']['B05_offline']['mean_nS']


def decide(scores):
    G = {n: T for S in scores for n, T in S['growths'].items() if T.get('seed') == 63121 and 'offline' in T}
    lab = []; fb = []
    ipa = sorted({T['ip']: T for T in G.values() if T['pp'] == 1.0}.items())          # one per D (the repeat has the same values or is a duplicate)
    rows = [(d, b05(T), T['offline']['A09']['mean']) for d, T in ipa]
    ok = [r for r in rows if B_LO <= r[1] <= B_HI and 2 <= r[2] <= 12]
    tried_fb_ip = any(d not in (0.1, 0.15, 0.2, 0.3, 0.4) for d, _, _ in rows)
    if ok:
        ip = min(ok, key=lambda r: (abs(r[1] - B_C), r[0]))[0]
    elif not tried_fb_ip and len(rows) >= 2:
        lo = [r for r in rows if r[1] < B_C]; hi = [r for r in rows if r[1] > B_C]
        a, b = (max(lo), min(hi)) if lo and hi else ((rows[-2], rows[-1]) if not hi else (rows[0], rows[1]))
        df = a[0] + (B_C - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) if b[1] != a[1] else a[0]
        ip = None; fb.append(('ip', round(min(1.0, max(0.02, df)), 2)))
    else:
        ip = min(rows, key=lambda r: (abs(r[1] - B_C), r[0]))[0]; lab.append('B-05 FAIL at IP*')
    ppa = sorted({T['pp']: T for T in G.values() if T['ip'] == 0.1}.items())
    prow = [(d, T['offline']['A08']['pp_spp']) for d, T in ppa]
    pok = [r for r in prow if 0.75 <= r[1] <= 2.5]
    if pok:
        pp = 1.0 if any(r[0] == 1.0 for r in pok) else max(pok)[0]
    elif all(r[1] > 2.5 for r in prow) and not any(r[0] == 0.03 for r in prow):
        pp = None; fb.append(('pp', 0.03))
    else:
        pp = min(prow, key=lambda r: min(abs(r[1] - 0.75), abs(r[1] - 2.5)))[0]; lab.append('A-08 PP FAIL at PP*')
    return dict(ip=ip, pp=pp, fallback=fb, labels=lab, ip_rows=rows, pp_rows=prow)


if __name__ == '__main__':
    print(json.dumps(decide([json.load(open(f)) for f in sys.argv[1:]])))
