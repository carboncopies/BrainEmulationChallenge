"""Measures added 2026-12-11 (Randal's realism-tester work, Phases 1 and 2). Computed after rt/stats.py, in model type names; the caller
renames them to profile type names like every other metric. Each measure says what it means here, so the report can show it next to the result.

Metrics (distributions are summarised like rt/stats.py: n, mean, median, sd, min, max, p10, p90)
  cells_per_volume.<T>             with several regions: cells of type T per mm^3 of the region(s) where those cells sit (replaces the
                                   whole-model value for that type)
  targets_frac.<T>.to.<U>          per cell of T: distinct U cells contacted / U cells available (self excluded). "Spans the patch" as contacts.
  conn_dist_ratio.<T>.to.<U>       median soma-soma distance of connected T->U pairs / median distance of all T->U pairs (single value).
                                   About 1: contacts do not depend on distance; well below 1: contacts only nearby (local or balled arbors).
                                   The full curve (connection probability per distance bin) is in tables.conn_vs_distance.
  tip_path.<K>.<T>                 path length along the tree from the neurite's root node to each tip, um (Netmorph output, and NES models of version 1 grown by Netmorph)
  tortuosity.<K>.<T>               per tip: path length / straight-line distance from the soma (1 = straight; large = coiled)
  half_length_radius.<K>.<T>       per cell: distance from its own soma within which half of its K length lies, um (per-cell radial profile;
                                   small next to reach_max means the arbor is concentrated near its soma). Mean length per 25 um shell is in
                                   tables.own_radial.
  pileup_top10.<K>.<T>             share of the K length of type T in the densest 10 % of the voxels that type's K neurite occupies at all
                                   (its own footprint in the heat map, so a type confined to its region is not counted as piled up).
                                   Even spread over the footprint gives a low value; pile-ups anywhere push it toward 1 (A-04).
  pileup_cv.<K>.<T>                coefficient of variation of that length density across the footprint voxels
  pileup_clusters.<K>.<T>          number of separate dense clusters: connected groups (26-neighbour) of at least 3 voxels whose density is
                                   above 5x the type's mean density over its footprint; pileup_cluster_share = share of the length inside them
  pileup_crowding, pileup_cv_even, pileup_top10_even: comparison with the same arbors evenly spread, see rt/evenspread.py
  ball_index (replaced)            with several distinct regions, the centre/rim ball index of a type is taken around its own (home) region
  pathway.off_share                share of all contacts on pathways the profile does not list as expected (profile "pathways": {"expected"})
  g_in.<T>.from.<U>, g_exc.<T>, g_inh.<T>
                                   per cell: summed conductance x weight of incoming contacts (from U / excitatory / inhibitory), from
                                   the NES model file (NES input only; Netmorph output has no conductances). Basis for B-05 (Dec 11).
Tables (results.json 'tables'): pathways (contacts, share, connection probability, synapses per pair, expected), conn_vs_distance, own_radial."""
import numpy as np
from .model import AXON, DEND, UNCL, KIND_NAMES
from .stats import summ, single, contact_matrix
from . import grids as GR

MIN_CLUSTER_VOXELS = 3; CLUSTER_FACTOR = 5.0; DIST_BIN = 50.0; SHELL = 25.0

def _home_regions(m):
    reg = m.region or {}; cr = m.meta.get('cell_regions')
    if reg.get('shape') != 'regions' or not cr or len(cr) != m.n_cells: return None
    discs = {d['name']: d for d in reg.get('regions', []) if d.get('shape') in ('disc', 'hexagon')}
    ct = np.array(m.cell_type); out = {}
    for t in m.types:
        names, counts = np.unique(np.array(cr)[ct == t], return_counts=True)
        out[t] = dict(all=[discs[n] for n in names if n in discs], home=discs.get(names[np.argmax(counts)]))
    return out

def _distinct(reg):
    return reg and reg.get('shape') == 'regions' and len({(d.get('shape'), tuple(d['center']), d.get('radius'), d.get('thickness')) for d in reg.get('regions', [])}) > 1

def pileup(g):
    """(share of length in the densest 10 % of the occupied voxels, coefficient of variation over them, number of occupied voxels, density of the
    voxel an average um of neurite lies in = sum(v^2) / sum(v))"""
    v = np.asarray(g, float).ravel(); v = v[v > 0]
    k = max(1, int(np.ceil(0.1 * len(v)))); top = np.partition(v, len(v) - k)[-k:]
    return float(top.sum() / v.sum()), float(v.std() / v.mean()), len(v), float((v ** 2).sum() / v.sum())

def compute(m, G, expected_pathways=None, tmap=None, raw=None):
    tmap = tmap or {}; P = lambda t: tmap.get(t, t)
    keep = (lambda k, v: raw.__setitem__(k, np.asarray(v, float))) if raw is not None else (lambda k, v: None)
    T = m.types; ct = np.array(m.cell_type); of = {t: np.where(ct == t)[0] for t in T}; N = m.n_cells
    res = {}; tables = {}; notes = []
    # per-type volume when the model has several regions
    hr = _home_regions(m)
    if hr:
        from .io_netmorph import union_volume
        for t in T:
            if hr[t]['all']:
                v = union_volume(hr[t]['all']); res['cells_per_volume.%s' % t] = single(len(of[t]) / (v * 1e-9), 'region(s) %s of these cells' % ' '.join(d['name'] for d in hr[t]['all']))
    # pathways
    C = contact_matrix(m); Cn = C.copy(); np.fill_diagonal(Cn, 0); B = Cn > 0; tot = max(int(Cn.sum()), 1); rows = []; off = 0
    exp = set(expected_pathways or [])
    for t in T:
        for u in T:
            sub = Cn[np.ix_(of[t], of[u])]; n = int(sub.sum()); poss = len(of[t]) * len(of[u]) - (len(of[t]) if t == u else 0)
            e = ('%s->%s' % (P(t), P(u))) in exp if exp else None
            if e is False: off += n
            rows.append(dict(pre=P(t), post=P(u), contacts=n, share=n / tot, conn_prob=float((sub > 0).sum()) / poss if poss else 0.0,
                             syn_per_pair_median=float(np.median(sub[sub > 0])) if (sub > 0).any() else None, expected=e))
    tables['pathways'] = sorted(rows, key=lambda r: -r['contacts'])
    if exp: res['pathway.off_share'] = single(off / tot, 'contacts on pathways not listed as expected in the profile: %s' % ', '.join(sorted(exp)))
    # targets as a fraction of the cells available, and connection probability against soma distance
    D = np.linalg.norm(m.soma[:, None, :] - m.soma[None, :, :], axis=2); cvd = {}
    for t in T:
        for u in T:
            a, b = of[t], of[u]
            if not len(a) or not len(b): continue
            avail = len(b) - (1 if t == u else 0)
            if avail > 0:
                f = B[np.ix_(a, b)].sum(1) / avail; res['targets_frac.%s.to.%s' % (t, u)] = summ(f); keep('targets_frac.%s.to.%s' % (t, u), f)
            mask = np.ones((len(a), len(b)), bool)
            if t == u: np.fill_diagonal(mask, False)
            d = D[np.ix_(a, b)][mask]; c = B[np.ix_(a, b)][mask]
            if not len(d): continue
            edges = np.arange(0, d.max() + DIST_BIN, DIST_BIN); na = np.histogram(d, edges)[0]; nc = np.histogram(d[c], edges)[0]
            cvd['%s->%s' % (P(t), P(u))] = dict(edges_um=edges.tolist(), pairs=na.tolist(), connected=nc.tolist(),
                                                p=[float(x / y) if y else None for x, y in zip(nc, na)])
            if c.any(): res['conn_dist_ratio.%s.to.%s' % (t, u)] = single(float(np.median(d[c]) / np.median(d)), 'median distance connected / all pairs')
    tables['conn_vs_distance'] = cvd
    # neurite tips: path length and tortuosity
    tp = getattr(m, 'tips', None)
    if tp is not None and len(tp['cell']):
        ok = tp['euclid'] > 1.0
        for k in (AXON, DEND):
            for t in T:
                s = (tp['kind'] == k) & np.isin(tp['cell'], of[t])
                if not s.any(): continue
                res['tip_path.%s.%s' % (KIND_NAMES[k], t)] = summ(tp['path'][s])
                res['tortuosity.%s.%s' % (KIND_NAMES[k], t)] = summ(tp['path'][s & ok] / tp['euclid'][s & ok])
    else: notes.append('tip path length and tortuosity need the neurite trees: use Netmorph output, or an NES model file of version 1 whose neurons were grown by Netmorph')
    # per-cell radial profile around each cell's own soma
    L = m.seg_len(); mid = (m.p0 + m.p1) / 2; r = np.linalg.norm(mid - m.soma[m.seg_cell], axis=1); orad = {}
    for k in (AXON, DEND):
        for t in T:
            s = (m.seg_kind == k) & np.isin(m.seg_cell, of[t])
            if not s.any(): continue
            hl = []
            for c in of[t]:
                q = s & (m.seg_cell == c)
                if not q.any(): continue
                o = np.argsort(r[q]); cum = np.cumsum(L[q][o]); hl.append(r[q][o][np.searchsorted(cum, cum[-1] / 2)])
            res['half_length_radius.%s.%s' % (KIND_NAMES[k], t)] = summ(hl)
            edges = np.arange(0, r[s].max() + SHELL, SHELL)
            orad['%s.%s' % (KIND_NAMES[k], P(t))] = dict(edges_um=edges.tolist(), mean_length_per_cell_um=(np.histogram(r[s], edges, weights=L[s])[0] / max(len(of[t]), 1)).tolist())
    tables['own_radial'] = orad
    # pile-up measures from the heat map (A-04)
    if G:
        try: from scipy import ndimage
        except Exception: ndimage = None; notes.append('scipy not available: pile-up clusters not counted')
        for k in (AXON, DEND, UNCL):
            for t in T:
                g = G.get('%s_length.%s' % (KIND_NAMES[k], t))
                if g is None or g.sum() <= 0: continue
                dom = g > 0; v = g[dom].astype(float); top10, cv, nd, _dens = pileup(g)
                key = '%s.%s' % (KIND_NAMES[k], t)
                res['pileup_top10.' + key] = single(top10, 'share of length in the densest 10%% of the %d voxels this neurite occupies' % nd)
                res['pileup_cv.' + key] = single(cv)
                if ndimage is not None:
                    hot = (g > CLUSTER_FACTOR * v.mean()) & dom
                    lab, n = ndimage.label(hot, structure=np.ones((3, 3, 3)))
                    sizes = np.bincount(lab.ravel())[1:]; big = np.where(sizes >= MIN_CLUSTER_VOXELS)[0] + 1
                    res['pileup_clusters.' + key] = single(len(big), 'groups of >= %d voxels above %gx the mean density' % (MIN_CLUSTER_VOXELS, CLUSTER_FACTOR))
                    res['pileup_cluster_share.' + key] = single(float(g[np.isin(lab, big)].sum() / g.sum()))
    # ball index around each type's own region when regions differ
    if hr and _distinct(m.region):
        mid2, pl, seg = GR.pieces(m.p0, m.p1, 10.0)
        for k in (AXON, DEND):
            for t in T:
                h = hr[t]['home']
                if h is None: continue
                s = (m.seg_kind[seg] == k) & np.isin(m.seg_cell[seg], of[t]); c = np.array(h['center']); R = h['radius']; hz = h['thickness'] / 2
                rr = np.hypot(mid2[:, 0] - c[0], mid2[:, 1] - c[1]); dz = np.abs(mid2[:, 2] - c[2]); ss = s & (dz <= hz)
                di = pl[ss & (rr < R / 3)].sum() / (np.pi * (R / 3) ** 2); dr = pl[ss & (rr >= 2 * R / 3) & (rr < R)].sum() / (np.pi * (R ** 2 - (2 * R / 3) ** 2))
                if di == 0 and dr == 0: continue
                res['ball_index.%s.%s' % (KIND_NAMES[k], t)] = single(float(di / dr) if dr > 0 else 1e9, 'around its own region %s (R=%.0f um); %s' % (h['name'], R, 'rim empty, shown as 1e9' if dr == 0 else 'slab within the region thickness'))
        notes.append('several distinct regions: each type\'s ball index is taken around its own region; the ".all" values use one centre and say little')
    # conductance per cell (NES input)
    sg = getattr(m, 'syn_g', None)
    if sg is not None:
        okc = m.syn_pre != m.syn_post
        for t in T:
            post = np.isin(m.syn_post, of[t]) & okc; idx = {c: i for i, c in enumerate(of[t])}
            def per_cell(sel):
                out = np.zeros(len(of[t])); np.add.at(out, [idx[c] for c in m.syn_post[sel]], sg[sel]); return out
            for nm, sel in (('g_exc', post & (m.syn_sign > 0)), ('g_inh', post & (m.syn_sign < 0))):
                v = per_cell(sel); res['%s.%s' % (nm, t)] = summ(v); keep('%s.%s' % (nm, t), v)
            for u in T:
                v = per_cell(post & np.isin(m.syn_pre, of[u])); res['g_in.%s.from.%s' % (t, u)] = summ(v); keep('g_in.%s.from.%s' % (t, u), v)
        notes.append('g_in / g_exc / g_inh: conductance x weight of each contact in the NES model file, summed per cell, in nS and positive for inhibitory contacts too. '
                     'The network viewer shows the same per contact, not per cell')
    return res, tables, notes
