"""Adapter: Netmorph text output folder, plain or with files compressed one by one to <name>.zst / .gz (*_net.txt.neurons, .rootnodes, .continuationnodes, .bifurcationnodes, .growthcones, .synapses, *.nibr.clp).
Read-only. Same node logic as recipe_v2/randal_reply_n/morph_e4.py: a segment = node -> parent node (the soma -> root-node stub is not counted).
Synaptic contacts: one per AMPAR line (excitatory presynaptic cell) or GABAR line (inhibitory); NMDAR lines duplicate an AMPAR contact and are skipped."""
import glob, os, re, numpy as np
from .textio import find, open_text, strip
from .model import Model, AXON, DEND, UNCL

def is_netmorph_dir(path): return os.path.isdir(path) and bool(find(os.path.join(path, '*_net.txt.neurons')))

def _one(path, ext):
    g = find(os.path.join(path, '*_net.txt.' + ext))
    return g[0] if g else None

def _disc(kv, r, src):
    shape = kv.get(r + '.shape', '')
    c = [float(kv.get(r + '.center' + a, 0.0)) for a in 'XYZ']
    if shape == 'disc':
        rad = float(kv[r + '.shape.radius']); th = float(kv[r + '.shape.thickness'])
        return dict(name=r, shape='disc', center=c, radius=rad, thickness=th, volume_um3=float(np.pi * rad ** 2 * th), source=src)
    if shape == 'hexagon':   # (added 2026-12-31) Netmorph's radius is center to corner; here 'radius' is that of the disc with the same area
        cr = float(kv[r + '.shape.radius']); th = float(kv[r + '.shape.thickness']); area = 1.5 * 3 ** 0.5 * cr ** 2
        return dict(name=r, shape='hexagon', center=c, radius=float((area / np.pi) ** 0.5), corner_radius=cr, thickness=th, volume_um3=float(area * th), source=src,
                    note='radius = disc of the same area; corner_radius = center to corner, as in the Netmorph file')
    return dict(name=r, shape=shape or 'unknown', center=c, source=src, note='shape not converted to a volume')

def key(d): return (d.get('shape', 'disc'), tuple(d['center']), d['radius'], d['thickness'])

def outer_radius(d): return d.get('corner_radius') or d['radius']

def in_outline(d, x, y):
    """True where (x, y) lies inside the outline of a disc or hexagon region (hexagon: corners at +y and -y, as Netmorph places it)."""
    x = np.abs(np.asarray(x, float) - d['center'][0]); y = np.abs(np.asarray(y, float) - d['center'][1])
    if d.get('shape') == 'hexagon':
        half = 0.5 * 3 ** 0.5 * d['corner_radius']; return (x <= half) & (0.5 * x + 0.5 * 3 ** 0.5 * y <= half)
    return x ** 2 + y ** 2 <= d['radius'] ** 2

def union_volume(discs, step=None):
    """Volume of the union of z-aligned discs and hexagons, um^3: exact when they don't overlap or are identical, else counted on a grid."""
    if len(discs) == 1: return discs[0]['volume_um3']
    keys = {key(d) for d in discs}
    if len(keys) == 1: return discs[0]['volume_um3']
    def apart(a, b):
        dz = abs(a['center'][2] - b['center'][2]) >= (a['thickness'] + b['thickness']) / 2
        dr = np.hypot(a['center'][0] - b['center'][0], a['center'][1] - b['center'][1]) >= outer_radius(a) + outer_radius(b)
        return dz or dr
    if all(apart(a, b) for i, a in enumerate(discs) for b in discs[i + 1:]): return float(sum(d['volume_um3'] for d in discs))
    lo = np.array([min(d['center'][k] - (outer_radius(d) if k < 2 else d['thickness'] / 2) for d in discs) for k in range(3)])
    hi = np.array([max(d['center'][k] + (outer_radius(d) if k < 2 else d['thickness'] / 2) for d in discs) for k in range(3)])
    step = step or float(max(1.0, (hi - lo).max() / 200)); ax = [np.arange(lo[k] + step / 2, hi[k], step) for k in range(3)]
    X, Y = np.meshgrid(ax[0], ax[1], indexing='ij'); inside = np.zeros((len(ax[0]), len(ax[1]), len(ax[2])), bool)
    for d in discs:
        xy = in_outline(d, X, Y); z = np.abs(ax[2] - d['center'][2]) <= d['thickness'] / 2
        inside |= xy[:, :, None] & z[None, None, :]
    return float(inside.sum() * step ** 3)

def read_region(path):
    """Region geometry from the Netmorph command file (*.nibr.clp); the 'disc' and 'hexagon' shapes are converted to a volume.
    Netmorph lists regions separated by spaces (regions=PN KC MBON APL); commas are accepted too. With several regions the result has
    shape 'regions', a list 'regions' (one disc each) and the volume of their union; when all regions are the same disc (as in V2T140's
    In and In_int) it also keeps that disc's centre, radius and thickness."""
    g = find(os.path.join(path, '*.nibr.clp'))
    if not g: return None
    kv = {}; src = os.path.basename(g[0])
    with open_text(g[0]) as fh: lines = list(fh)
    for line in lines:
        line = line.strip().rstrip(';')
        if '=' in line: k, v = line.split('=', 1); kv[k.strip()] = v.strip()
    regs = [r for r in re.split(r'[\s,]+', kv.get('regions', '')) if r]
    if not regs: return dict(shape='unknown', source=src, note='no regions listed; volume not computed')
    if len(regs) == 1: return _disc(kv, regs[0], src)
    discs = [_disc(kv, r, src) for r in regs]
    out = dict(name=' '.join(regs), shape='regions', regions=discs, source=src)
    if all(d['shape'] in ('disc', 'hexagon') for d in discs):
        out['volume_um3'] = union_volume(discs); out['note'] = 'volume of the union of %d regions' % len(discs)
        if len({key(d) for d in discs}) == 1:
            out.update(center=discs[0]['center'], radius=discs[0]['radius'], thickness=discs[0]['thickness'], note='%d identical regions' % len(discs))
    else: out['note'] = 'not every region is a disc or hexagon; volume not computed'
    return out

def load(path):
    nfile = _one(path, 'neurons'); assert nfile, 'no *_net.txt.neurons in %s' % path
    labels, types, soma, srad, regions = [], [], [], [], []
    with open_text(nfile) as fh: lines = list(fh)
    for l in lines:
        if l[0] == '#' or not l.strip(): continue
        p = l.strip().split(','); labels.append(p[1]); types.append(p[2]); regions.append(p[3] if len(p) > 3 else ''); soma.append([float(x) for x in p[4:7]]); srad.append(float(p[7]) if len(p) > 7 else 0.0)
    idx = {lab: i for i, lab in enumerate(labels)}
    pos, par, kind, cell, piece = {}, {}, {}, {}, {}
    for ext in ('rootnodes', 'continuationnodes', 'bifurcationnodes', 'growthcones'):
        f = _one(path, ext)
        if f is None: continue
        with open_text(f) as fh:
          for l in fh:
            if l[0] == '#': continue
            p = l.split(','); i = int(p[0]); pos[i] = (float(p[3]), float(p[4]), float(p[5])); kind[i] = p[2]; cell[i] = p[6]; piece[p[1]] = i
            if ext != 'rootnodes': par[i] = int(p[7])
    ids = [i for i, j in par.items() if j in pos]
    km = {'axon': AXON, 'dendrite': DEND}
    p1 = np.array([pos[i] for i in ids], float).reshape(-1, 3); p0 = np.array([pos[par[i]] for i in ids], float).reshape(-1, 3)
    seg_cell = np.array([idx[cell[i]] for i in ids], int); seg_kind = np.array([km.get(kind[i], UNCL) for i in ids], int)
    # synapses
    pre, post, xyz, sign, ppiece = [], [], [], [], []
    f = _one(path, 'synapses'); n_lines = dict(AMPAR=0, NMDAR=0, GABAR=0, other=0)
    if f:
        with open_text(f) as fh:
          for l in fh:
            if l[0] == '#': continue
            p = l.split(','); rt = p[1]; n_lines[rt if rt in n_lines else 'other'] += 1
            if rt not in ('AMPAR', 'GABAR'): continue
            if p[10] not in idx or p[11] not in idx: continue
            pre.append(idx[p[10]]); post.append(idx[p[11]]); xyz.append([float(x) for x in p[5:8]]); sign.append(1 if rt == 'AMPAR' else -1); ppiece.append(p[9])
    meta = dict(input_format='netmorph', path=os.path.abspath(path), files=sorted(os.path.basename(x) for x in glob.glob(os.path.join(path, '*_net.txt.*'))),
                compressed=sorted(os.path.basename(x) for x in glob.glob(os.path.join(path, '*.zst')) + glob.glob(os.path.join(path, '*.gz')) if os.path.basename(strip(x)) not in os.listdir(path)),
                synapse_lines=n_lines, contact_rule='one contact per AMPAR or GABAR line (NMDAR lines duplicate AMPAR contacts)',
                radii='fibre diameters in the Netmorph node files are not read by this tester: volume fraction not computed (length density only)', cell_labels=labels, cell_regions=regions,
                axon_dendrite_labels='from NetMorph node files (exact)')
    M = Model(types, soma, srad, seg_cell, seg_kind, p0, p1, None, pre, post, np.array(xyz).reshape(-1, 3), sign, read_region(path), meta)
    M.syn_post_path, M.meta['syn_path_note'] = _post_path(pos, par, piece, ppiece, M.syn_xyz)
    M.tips = _tips(pos, par, kind, cell, idx, M.soma)
    return M

def _tips(pos, par, kind, cell, idx, soma):
    """(added 2026-12-11) one row per neurite tip (a node that is no other node's parent): owning cell, kind, path length from the
    neurite's root node along the tree, and straight-line distance from the soma centre. Tortuosity = path / straight line."""
    children = set(par.values()); path = {}
    for i in pos:
        if i in path: continue
        chain = []; j = i
        while j not in path and j in par and par[j] in pos: chain.append(j); j = par[j]
        if j not in path: path[j] = 0.0
        for k in reversed(chain):
            a, b = pos[k], pos[par[k]]; path[k] = path[par[k]] + ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5
    km = {'axon': AXON, 'dendrite': DEND}
    t = [i for i in pos if i in par and i not in children]
    c = np.array([idx[cell[i]] for i in t], int); xyz = np.array([pos[i] for i in t], float).reshape(-1, 3)
    return dict(cell=c, kind=np.array([km.get(kind[i], UNCL) for i in t], int), path=np.array([path[i] for i in t], float),
                euclid=np.linalg.norm(xyz - soma[c], axis=1) if len(t) else np.zeros(0))

def _post_path(pos, par, piece, ppiece, xyz):
    """(added 2026-12-07) path distance along the postsynaptic neurite from its root node (where the neurite leaves the soma) to each contact, um.
    The synapse line names the postsynaptic fiber piece; a node's fiber piece label is the piece ending at that node, so the contact lies on the
    segment parent(node) -> node: distance = path(parent) + |contact - parent|, capped at path(node). NaN where the piece is not found."""
    path = {}
    for i in pos:
        if i in path: continue
        chain = []; j = i
        while j not in path and j in par and par[j] in pos: chain.append(j); j = par[j]
        if j not in path: path[j] = 0.0
        for k in reversed(chain):
            a, b = pos[k], pos[par[k]]; path[k] = path[par[k]] + ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5
    out = np.full(len(ppiece), np.nan); miss = 0
    for n, f in enumerate(ppiece):
        i = piece.get(f)
        if i is None: miss += 1; continue
        if i in par and par[i] in pos:
            b = pos[par[i]]; x = xyz[n]; d = float(np.sqrt(((x - np.array(b)) ** 2).sum()))
            out[n] = min(path[par[i]] + d, path[i])
        else: out[n] = 0.0
    return out, 'path distance from the neurite root node (soma stub not counted); %d of %d contacts had no matching fiber piece' % (miss, len(ppiece))
