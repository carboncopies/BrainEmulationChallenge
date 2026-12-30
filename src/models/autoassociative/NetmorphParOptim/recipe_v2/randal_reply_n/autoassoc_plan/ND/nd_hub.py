"""ND (PREREG_ND.md §4): hub structure and attractor metrics of a grown network. Pure offline; the same code scores the R1 reference.
Graph: G[pre, post] = Pyr->Pyr AMPAR contacts x 0.98 nS (weight 1), pyramid index order, self-pairs excluded (design_i/dlib.load_counts,
the construction of engram_j G_H*.npy used by O-2).
Metrics:
  load: per-pyramid excitatory input at weight 1 (column sums): median, p99, max, cells > 240 nS (CAP-03 value), Gini; share of all PP input
        received by the top 6 pyramids (5 %), and share of all PP output sent by the top 6 (axon hubs); PP p and synapses per pair.
  spatial: share of PP AMPAR contacts (postsynaptic point) within 100 um (xy) of the soma centroid (uniform patch of r 200: 25 %), and beyond 200 um.
  attractors (elib, cue 0.75, G 13.72 nS, wf 0.1, the O-2 candidates of o2lib for that network index), per base graph (grown, x1.5, x2):
        n_pass (single-memory passes), best single engram, overlap_med = median |E & E_best| / |E| over passing engrams (posthoc_second metric),
        n_attr = number of distinct attractors: passing engrams taken by (size desc, Jaccard desc), counted if Jaccard < 0.5 with every counted one."""
import os, sys, glob, json, numpy as np
RN = os.path.abspath(__file__).split('/randal_reply_n/')[0] + '/randal_reply_n'
sys.path.insert(0, RN + '/autoassoc_plan/o2'); sys.path.insert(0, RN + '/engram_j'); sys.path.insert(0, RN + '/design_i')
import dlib, elib, o2lib
GU = 0.98


def graph_from_dir(d):
    return dlib.load_counts(d.rstrip('/')) * GU


def gini(x):
    x = np.sort(np.asarray(x, float)); n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum())) if x.sum() > 0 else 0.0


def load(G):
    n = len(G); inl = G.sum(0); out = G.sum(1); cnt = np.rint(G / GU); k = 6
    return dict(n_pyr=n, pp_p=float((G > 0).sum() / (n * (n - 1))), pp_spp=float(cnt.sum() / max((G > 0).sum(), 1)),
                in_median=float(np.median(inl)), in_p99=float(np.percentile(inl, 99)), in_max=float(inl.max()), cells_gt_240=int((inl > 240).sum()),
                gini_in=gini(inl), gini_out=gini(out), top6_in_share=float(np.sort(inl)[-k:].sum() / inl.sum()), top6_out_share=float(np.sort(out)[-k:].sum() / out.sum()))


def spatial(d):
    lab, typ, xy = [], [], []
    for l in open(glob.glob(d.rstrip('/') + '/*_net.txt.neurons')[0]):
        if l[0] == '#' or not l.strip(): continue
        p = l.strip().split(','); lab.append(p[1]); typ.append(p[2]); xy.append((float(p[4]), float(p[5])))
    c = np.mean(xy, 0); pyr = {lab[i] for i, t in enumerate(typ) if t == 'pyramidal'}; r = []
    for l in open(glob.glob(d.rstrip('/') + '/*.synapses')[0]):
        if l[0] == '#': continue
        p = l.split(',')
        if p[1] == 'AMPAR' and p[10] in pyr and p[11] in pyr and p[10] != p[11]: r.append(np.hypot(float(p[5]) - c[0], float(p[6]) - c[1]))
    r = np.array(r)
    return dict(n_pp_contacts=int(len(r)), central_share_r100=float((r <= 100).mean()), outside_share_r200=float((r > 200).mean()), r_median=float(np.median(r)))


def attractors(G, idx, Gn=13.72, c=0.75, wf=0.1):
    h = o2lib.NETS[idx]; P = []
    for typ, K0, E0 in o2lib.candidates(G, h):
        E, _ = elib.recruit(G, E0, c, Gn, wf, seed=K0); ev = elib.evaluate(G, [E], 0, c, Gn, wf, R=400)
        if all(elib.checks(ev).values()): P.append((ev['size'], ev['jaccard'], frozenset(ev['engram'])))
    if not P: return dict(n_pass=0, best_single=0, overlap_med=None, n_attr=0)
    P.sort(key=lambda x: (-x[0], -x[1])); best = P[0][2]; reps = []
    for _, _, e in P:
        if all(len(e & r) / len(e | r) < 0.5 for r in reps): reps.append(e)
    ov = [len(e & best) / len(e) for _, _, e in P[1:]]
    return dict(n_pass=len(P), best_single=len(best), overlap_med=float(np.median(ov)) if ov else None, n_attr=len(reps), attr_sizes=[len(r) for r in reps])


def all_metrics(G, idx, d=None, Gn=13.72):
    out = dict(load=load(G), spatial=spatial(d) if d else None, attractors={})
    for b, m in (('grown', 1.0), ('a_m1.5', 1.5), ('a_m2', 2.0)): out['attractors'][b] = attractors(G * m, idx, Gn)
    return out
