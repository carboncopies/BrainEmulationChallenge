"""(added 2026-12-31) Even-spread reference for the pile-up measures (decision (i), A-04).

Question: is this neurite denser in places than the same arbors would be if their cells were spread evenly?
Reference, one draw: every cell keeps its own arbor (length, shape, depth). The arbor is turned by a random angle around the vertical through its
soma, and the soma is put at a random place, evenly spread, inside the outline of the region the cell belongs to (disc or hexagon; without region
geometry, the convex outline of the somata of its type). The pile-up measures are then taken from the heat map of that draw exactly as from the
model's own, with the same voxels. This is repeated (default 10 draws), so the reference belongs to this model's geometry, cell numbers and arbors.

Why the model's own arbors and not drawn ones: dendrites are not attracted to anything in Netmorph, so a fair reference gives them a ratio of 1.
(Length spread evenly over each cell's reach, as in the ball-index simulation, gave dendrites up to 1.5 on the unevenness; random directions at the
real distances gave 0.6-0.9; own arbors 0.97-1.04.)
What it does not see: an arbor coiled up on itself is coiled in the reference too. That is measured by tortuosity and half_length_radius.

Metrics, for K = axon | dendrite and types of at least 2 cells
  pileup_crowding.<K>.<T>     density of the voxel an average um of this neurite lies in, divided by the same for the even spread (mean over the draws).
                              1 = no pile-up; 3 = the neurite lies in places 3 times as dense as it would when evenly spread. This is the one to gate:
                              the geometry is already in the reference, so a fixed limit works for every model. On 11 networks (2026-12-31): dendrites
                              0.94-1.06, axons without a ball 0.96-1.28, a network with known clumps 1.76-1.93, balled-up axons 2.8-49.
  pileup_cv_even, pileup_top10_even     pileup_cv and pileup_top10 of the even spread: distribution over the draws. Not used for a gate: they are taken
                              over the voxels the neurite occupies, so when ALL of it gathers in one compact ball it looks even inside that ball."""
import numpy as np
from .model import AXON, DEND, UNCL, KIND_NAMES
from .stats import summ, single
from .io_netmorph import in_outline, outer_radius
from .extra import pileup
from . import grids as GR

DRAWS = 10; SEED = 1

def _hull(points):
    """Outline of a set of (x, y) points as a function inside(x, y) with its bounding box, or None when they span no area."""
    try:
        from scipy.spatial import ConvexHull
        h = ConvexHull(points)
    except Exception: return None
    eq = h.equations
    return (lambda x, y: np.all(eq[:, :2] @ np.vstack([x, y]) + eq[:, 2:] <= 1e-9, axis=0)), points.min(0), points.max(0)

def _outlines(m, cells):
    """[(cells, inside(x, y), low corner, high corner)] and a text saying where the outlines come from."""
    reg = m.region or {}; geo = lambda d: d.get('shape') in ('disc', 'hexagon') and d.get('radius')
    def of(d, c): o = np.array(d['center'][:2], float); r = outer_radius(d); return c, (lambda x, y: in_outline(d, x, y)), o - r, o + r
    if geo(reg): return [of(reg, cells)], 'the region'
    cr = m.meta.get('cell_regions'); named = {d['name']: d for d in reg.get('regions', []) if geo(d)}
    if named and cr and len(cr) == m.n_cells and all(cr[c] in named for c in cells):
        names = np.array([cr[c] for c in cells]); return [of(named[n], cells[names == n]) for n in sorted(set(names))], "each cell's own region"
    h = _hull(m.soma[cells][:, :2]); return ([(cells,) + h], 'the outline of the somata (no region geometry known; that is a little small, so crowding comes out up to about 10% too low)') if h else (None, None)

def _place(rng, n, inside, lo, hi):
    out = np.zeros((0, 2))
    while len(out) < n:
        q = rng.uniform(lo, hi, (2 * n + 8, 2)); out = np.vstack([out, q[inside(q[:, 0], q[:, 1])]])
    return out[:n]

def compute(m, measured, voxel=20.0, draws=DRAWS, seed=SEED):
    """measured: metrics of the model itself, in model type names; a reference is made for every neurite with a pileup_cv there."""
    res = {}; notes = []
    if draws <= 0: return res, ['the even-spread reference of the pile-up measures was turned off (--even-draws 0)']
    ct = np.array(m.cell_type); mid, pl, seg = GR.pieces(m.p0, m.p1, voxel / 2); cell = m.seg_cell[seg]; kind = m.seg_kind[seg]
    for t in m.types:
        for k in (AXON, DEND, UNCL):
            key = '%s.%s' % (KIND_NAMES[k], t)
            if 'pileup_cv.' + key not in measured: continue
            s = (kind == k) & (ct[cell] == t); cells, idx = np.unique(cell[s], return_inverse=True)
            if len(cells) < 2: notes.append('no even-spread reference for %s: only one cell has it' % key); continue
            outl, src = _outlines(m, cells)
            if outl is None: notes.append('no even-spread reference for %s: no region geometry, and too few somata for an outline' % key); continue
            rng = np.random.default_rng([seed, k, m.types.index(t)])     # each reference is repeatable on its own
            d = mid[s][:, :2] - m.soma[cells][idx, :2]; iz = np.floor(mid[s][:, 2] / voxel).astype(int); iz -= iz.min(); w = pl[s]; cv, top, dens = [], [], []
            xy = np.floor(mid[s][:, :2] / voxel).astype(int); xy -= xy.min(0); own = pileup(np.bincount((xy[:, 0] * (xy[:, 1].max() + 1) + xy[:, 1]) * (iz.max() + 1) + iz, weights=w))[3]
            for _ in range(draws):
                q = np.zeros((len(cells), 2))
                for c, inside, lo, hi in outl: q[np.searchsorted(cells, c)] = _place(rng, len(c), inside, lo, hi)
                a = rng.uniform(0, 2 * np.pi, len(cells)); ca, sa = np.cos(a)[idx], np.sin(a)[idx]
                ix = np.floor((q[idx, 0] + ca * d[:, 0] - sa * d[:, 1]) / voxel).astype(int); iy = np.floor((q[idx, 1] + sa * d[:, 0] + ca * d[:, 1]) / voxel).astype(int)
                ix -= ix.min(); iy -= iy.min(); ny, nz = iy.max() + 1, iz.max() + 1
                tp, c_, _n, de = pileup(np.bincount((ix * ny + iy) * nz + iz, weights=w)); top.append(tp); cv.append(c_); dens.append(de)
            for nm, v in (('cv', cv), ('top10', top)):
                r = summ(v); r['note'] = 'the same arbors, turned and evenly spread over %s; distribution over %d draws' % (src, draws); res['pileup_%s_even.%s' % (nm, key)] = r
            e = np.array(dens) / voxel ** 3; own /= voxel ** 3
            res['pileup_crowding.' + key] = single(own / e.mean(), 'an average um lies at %.3g km/mm^3; evenly spread at %.3g (%.3g - %.3g over the draws)' % (own, e.mean(), e.min(), e.max()))
    return res, notes
