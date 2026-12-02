#!/usr/bin/env python3
"""stdp_lif offline step (no NES): choose two disjoint 8-cell patterns per grown E4 model and predict, with the
threshold (cascade) model, what LIFtest-style STDP learning could give.
Pattern sets: PA = allocated dense (local search maximising the weakest member's in-pattern ceiling input),
              PR = random disjoint (fixed seed; LIFtest's 'arbitrary pattern').
Learned matrices (Pyr->Pyr weights; conductance = w * G, G = grown g_peak_sum, unprogrammed pairs w0 = 0.2):
  FWD  = LIFtest single simultaneous volley: only lower-index -> higher-index pattern pairs reach w = 1 (NES updates
         neurons in index order, STDP only at post spikes using the pre cell's LAST spike), reverse pairs stay 0.2
  BOTH = both directions at w = 1 (doublet protocol)
Cascade: cell fires when summed input from fired cells >= T. T = 16.5 (design) and 13.8 (lowest observed single-volley
threshold, stdp_k). Writes offline_patterns.json."""
import sys, json, itertools, zlib, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/ripple_overlap_j'); sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe')
import ovlib as O
OUT = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_lif/offline_patterns.json'
NP = 96; K = 8; CAP = 6.86; ICAP = 49.5

def dense_pattern(G, avail, rs, restarts=200):
    best = None; avail = list(avail)
    S = G + G.T  # symmetric strength for seeding
    for r in range(restarts):
        P = list(rs.choice(avail, K, replace=False))
        for it in range(200):
            inp = G[np.ix_(P, P)].sum(0); w = int(np.argmin(inp)); cur = inp.min()
            improved = False
            for c in rs.permutation([a for a in avail if a not in P])[:60]:
                Q = P.copy(); Q[w] = c; v = G[np.ix_(Q, Q)].sum(0)
                if v.min() > cur + 1e-9 or (abs(v.min() - cur) < 1e-9 and v.sum() > inp.sum() + 1e-9): P = Q; improved = True; break
            if not improved: break
        sc = (G[np.ix_(P, P)].sum(0).min(), G[np.ix_(P, P)].sum())
        if best is None or sc > best[0]: best = (sc, sorted(int(x) for x in P))
    return best[1]

def learned(G, pats, mode):
    W = 0.2 * (G > 0).astype(float)
    for P in pats:
        for a in P:
            for b in P:
                if a != b and G[a, b] > 0 and (mode == 'BOTH' or a < b): W[a, b] = 1.0
    return W * G

def cascade(F, cue, T):
    f = np.zeros(NP, bool); f[list(cue)] = True
    for _ in range(30):
        new = (f.astype(float) @ F >= T - 1e-9) & ~f
        if not new.any(): break
        f |= new
    return f

def evaluate(F, pats, T):
    res = {}
    for pi, P in enumerate(pats):
        Ps = set(P)
        for name, m in (('p75', 6), ('p50', 4), ('p25', 2), ('p12', 1)):
            comp = rec = spur = 0; subs = list(itertools.combinations(P, m))
            for s in subs:
                f = cascade(F, s, T); mem = sum(f[c] for c in P if c not in s)
                comp += (mem == K - m); rec += (mem > 0); spur += sum(f[c] for c in range(NP) if c not in Ps) > 0
            res['P%d_%s' % (pi, name)] = dict(n=len(subs), complete=comp, recruit=rec, spurious=spur)
    return res

def main():
    out = {}
    for key in O.MODELS:
        D, G = O.load(key); rs = np.random.RandomState(zlib.crc32(('stdp_lif-' + key).encode()) & 0x7fffffff)
        A = dense_pattern(G, range(NP), rs); B = dense_pattern(G, [c for c in range(NP) if c not in A], rs)
        rr = np.random.RandomState(zlib.crc32(('stdp_lif-rand-' + key).encode()) & 0x7fffffff); perm = rr.permutation(NP)
        sets = dict(PA=[A, B], PR=[sorted(int(x) for x in perm[:K]), sorted(int(x) for x in perm[K:2 * K])])
        o = dict()
        for sn, pats in sets.items():
            o[sn] = dict(patterns=pats, pairs_present=[int((G[np.ix_(P, P)] > 0).sum()) for P in pats],
                         min_member_ceiling_input=[round(float(G[np.ix_(P, P)].sum(0).min()), 2) for P in pats],
                         mean_member_ceiling_input=[round(float(G[np.ix_(P, P)].sum(0).mean()), 2) for P in pats])
            for mode in ('FWD', 'BOTH'):
                F = learned(G, pats, mode)
                pair_over = int(sum(1 for P in pats for a in P for b in P if a != b and F[a, b] > CAP + 1e-9))
                tot = F.sum(0)
                o[sn][mode] = dict(pairs_over_6p86=pair_over, members_over_49p5=int(sum(tot[c] > ICAP for P in pats for c in P)),
                                   max_member_input=round(float(max(tot[c] for P in pats for c in P)), 1),
                                   T16p5=evaluate(F, pats, 16.5), T13p8=evaluate(F, pats, 13.8))
        out[key] = o
        def s(mode, T, sn, kind):
            r = o[sn][mode][T]; return '%d/%d' % (sum(r['P%d_%s' % (i, kind)]['complete'] for i in (0, 1)), sum(r['P%d_%s' % (i, kind)]['n'] for i in (0, 1)))
        print(key, 'PA', sets['PA'], 'pairs', o['PA']['pairs_present'], 'minin', o['PA']['min_member_ceiling_input'], '| PR pairs', o['PR']['pairs_present'], 'minin', o['PR']['min_member_ceiling_input'])
        for sn in ('PA', 'PR'):
            for mode in ('FWD', 'BOTH'):
                print('   %s %s  T16.5 75/50/25: %s %s %s | T13.8: %s %s %s | pairs>6.86 %d members>49.5 %d' % (sn, mode,
                      s(mode, 'T16p5', sn, 'p75'), s(mode, 'T16p5', sn, 'p50'), s(mode, 'T16p5', sn, 'p25'),
                      s(mode, 'T13p8', sn, 'p75'), s(mode, 'T13p8', sn, 'p50'), s(mode, 'T13p8', sn, 'p25'),
                      o[sn][mode]['pairs_over_6p86'], o[sn][mode]['members_over_49p5']))
    json.dump(out, open(OUT, 'w'), indent=1, default=int)

if __name__ == '__main__': main()
