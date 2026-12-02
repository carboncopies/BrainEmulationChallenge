"""Template library + placement. A template = one grown cell: soma-centred segment lists (axon, dendrite) with labels; type; soma radius."""
import numpy as np, json
AL = ['s11111','s16180','s22222','s27182','s31415','s33333','s44444','s55555','s66666','s77777']
REG = dict(center=np.array([0., 0., -300.]), R=120., T=30.)
_L = {}
def library(alias):
    if alias in _L: return _L[alias]
    d = np.load('lib/%s.npz' % alias); sc = d['seg_cell']; order = np.argsort(sc, kind='stable'); sc = sc[order]; k = d['seg_kind'][order]; p0 = d['p0'][order].astype(float); p1 = d['p1'][order].astype(float)
    cuts = np.searchsorted(sc, np.arange(len(d['types']) + 1)); cells = []
    for i in range(len(d['types'])):
        a, b = cuts[i], cuts[i + 1]; s = d['soma'][i]; kk = k[a:b]
        cells.append(dict(type=str(d['types'][i]), soma_r=float(d['soma_r'][i]), soma=s.copy(), ax=(p0[a:b][kk == 0] - s, p1[a:b][kk == 0] - s), de=(p0[a:b][kk == 1] - s, p1[a:b][kk == 1] - s), src=alias, idx=i))
    _L[alias] = (cells, d); return _L[alias]
def rotz(th): c, s = np.cos(th), np.sin(th); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def assemble(cells, pos, yaw, sa=None, sd=None):
    """cells: list of templates; pos (N,3) soma centres; yaw (N,); optional per-cell axon/dendrite scale. returns seg_cell, seg_kind, p0, p1, ctype, soma, soma_r"""
    N = len(cells); sa = np.ones(N) if sa is None else sa; sd = np.ones(N) if sd is None else sd; P0, P1, C, K = [], [], [], []
    for i, c in enumerate(cells):
        Rm = rotz(yaw[i]).T
        for kind, key, sc in ((0, 'ax', sa[i]), (1, 'de', sd[i])):
            a, b = c[key]
            if len(a): P0.append((a * sc) @ Rm + pos[i]); P1.append((b * sc) @ Rm + pos[i]); C.append(np.full(len(a), i)); K.append(np.full(len(a), kind))
    return np.concatenate(C), np.concatenate(K), np.vstack(P0), np.vstack(P1), np.array([c['type'] for c in cells]), np.asarray(pos), np.array([c['soma_r'] for c in cells])
def random_soma_positions(rs, radii, tries=20000):
    """uniform in the disc (soma z within +-T/2), non-overlapping somata (centre distance >= r_i + r_j), largest first"""
    order = np.argsort(-np.asarray(radii)); pos = np.zeros((len(radii), 3)); done = []
    for i in order:
        for _ in range(tries):
            th = rs.rand() * 2 * np.pi; rr = REG['R'] * np.sqrt(rs.rand()); p = np.array([rr * np.cos(th), rr * np.sin(th), REG['center'][2] + (rs.rand() - .5) * REG['T']])
            if all(np.linalg.norm(p - pos[j]) >= radii[i] + radii[j] for j in done): pos[i] = p; done.append(i); break
        else: raise RuntimeError('placement failed')
    return pos
