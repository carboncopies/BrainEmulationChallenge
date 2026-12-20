"""R1R model-file helpers for NES model files of version 0 (NES ba758ff6a) and version 1 (NES 8d24c16a3), using the new tester's io_nes (read only)."""
import os, sys, hashlib, numpy as np
RT = os.environ.get('REALISM_TESTER_DIR', '/home/johnjose/BrainGenix/wt/bec-rt-main-r1r/src/components/realism_tester')
sys.path.insert(0, RT)
from rt import io_nes
FILE_NT = {0: 'AMPA', 1: 'GABA', 2: 'NMDA'}

def recs(path):
    """(receptor records, receptor byte offset, neuron index of each receptor's src and dst compartment, n neurons, file_start dict)."""
    fs = io_nes.file_start(path); h = fs['h']; cs, rs = io_nes._sizes(fs['cls']); assert rs == 72, 'LIFC file expected'
    off = fs['info_offset'] + 72 + 16 * h['SG'] + 40 * h['Sph'] + 64 * h['Cyl'] + 56 * h['Box'] + cs * h['Comp']
    mm = np.memmap(path, dtype='u1', mode='r'); r = np.frombuffer(mm[off:off + 72 * h['Rec']], io_nes.REC).copy(); rec_end = off + 72 * h['Rec']
    got = io_nes._records(mm, rec_end + 72 * h['Reg'], h)
    if got is None or (fs['version'] == 0 and got[2] != len(mm)): nl = io_nes._neuron_flats(mm, rec_end, h)
    else: nl = got[0]
    c2n = np.full(h['Comp'], -1, np.int64)
    for k, n in enumerate(nl):
        for a in ('soma', 'dend', 'axon'): c2n[np.asarray(n[a], np.int64)] = k
    return r, off, c2n[r['Src']], c2n[r['Dst']], len(nl), fs

def pair_table(path):
    """{(pre neuron, post neuron, NT): (n receptors, sum G, sorted distinct delays, sorted distinct W)} plus file facts."""
    r, off, pre, post, n, fs = recs(path); T = {}
    for a, b, t, g, d, w in zip(pre, post, r['NT'], r['G'], r['Delay'], r['W']):
        k = (int(a), int(b), FILE_NT[int(t)]); x = T.setdefault(k, [0, 0.0, set(), set()]); x[0] += 1; x[1] += float(g); x[2].add(round(float(d), 4)); x[3].add(round(float(w), 4))
    T = {k: (v[0], round(v[1], 3), tuple(sorted(v[2])), tuple(sorted(v[3]))) for k, v in T.items()}
    facts = dict(version=fs['version'], flags=fs['flags'], counts=fs['h'], n_neurons=n, unmapped=int((pre < 0).sum() + (post < 0).sum()))
    return T, facts

def receptor_digest(path):
    """sha256 of the receptor columns (Src, Dst, NT, G, W, Delay) in file order: equal only if the receptor tables are identical."""
    r = recs(path)[0]; h = hashlib.sha256()
    for f in ('Src', 'Dst', 'NT', 'G', 'W', 'Delay'): h.update(np.ascontiguousarray(r[f]).tobytes())
    return h.hexdigest()

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
