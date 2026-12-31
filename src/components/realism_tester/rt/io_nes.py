"""Adapter: NES saved model file (the converted model, e.g. .../Admonishing/Models/<name>). Read-only (numpy memmap, mode 'r').
A compressed model file (<name>.zst or <name>.gz) is decompressed into memory instead (about the file's unpacked size in RAM).

Layout: NES Docs/SaveModel.md (byte tables; NES Structs/ModelFormat.test.cpp pins the struct sizes). Both file versions are read:
  version 0: int32 neuron class | sections below.
  version 1: ModelFileHeader (24 B: 'NESM', uint32 version, uint32 header size, int32 neuron class, uint32 flags, uint32 reserved) | sections below
             | NeuronInfoRecord[Neu] (24 B) | int32 parent compartment[Comp] | uint64 string table size + strings.
  sections: SaverInfo (9 x uint64: SG, Sph, Cyl, Box, Comp, Rec, Neu, Reg, Circ) | SaverGeometry[SG] (16 B) | SphereBase[Sph] (40 B)
  | CylinderBase[Cyl] (64 B) | BoxBase[Box] (56 B) | compartments[Comp] (LIFC 32 B, SC 28 B) | receptors[Rec] (LIFC 72 B, SC 40 B)
  | RegionBase[Reg] (72 B) | uint32 neuron record sizes[Neu] | uint32 circuit record sizes[Circ] | neuron records | circuit records.
Struct sizes are those of the x86-64 build (vtable pointer + fields); they are checked against the file (see _check_layout).
Neuron record header: 9 x uint32 (FlatBufSize, NameSize, NameOffset, SomaN, SomaOff, DendN, DendOff, AxonN, AxonOff), offsets from the record start.

Version 1 files (NES from 2026-12-16) store, per neuron, the Netmorph label, the Netmorph neuron type and the region, the same columns as
Netmorph's .neurons file. This adapter then uses the Netmorph label as cell label (so --cell-types <netmorph dir> works), the Netmorph type
as cell type and the region name as cell region, as io_netmorph does. The NES neuron names (<region>-<k>) are in meta['nes_names'].
They also store the parent of each segment, which gives the neurite trees: the path measures (syn_post_path, tips) are then computed with the
same definitions as in io_netmorph. Neurons that Netmorph did not build have no stored parents, so their paths stay unknown.

Files from NES before 2026-12-16 (version 0) have two known problems, handled here:
  * every neurite cylinder is stored twice: the 'dendrite' and the 'axon' compartment lists of a neuron have equal length and identical geometry,
    and each list holds the neuron's dendrite AND axon segments; receptors reference the second ('axon') copy for both source and target.
  * so the axon/dendrite labels are lost. This adapter de-duplicates (keeps the receptor-referenced copy) and re-labels each neurite tree
    (cylinders joined end-to-start) as axon if it carries presynaptic sites of this cell, dendrite if it carries postsynaptic sites,
    'unclassified' otherwise. Labels are therefore inferred, not read; validate against Netmorph output where available.
  Version 0 stores no cell type: a cell is 'inhibitory' if any of its outgoing receptors is GABA, 'excitatory' if it has outgoing AMPA/NMDA,
  'unknown' otherwise, unless types are supplied (--cell-types). Regions are read from the region and circuit records in both versions."""
import os, struct, collections, numpy as np
from .model import Model, AXON, DEND, UNCL
from . import textio

SG = np.dtype([('Type', '<i4'), ('pad', '<i4'), ('Idx', '<u8')])
SPH = np.dtype([('vp', '<u8'), ('ID', '<i4'), ('Shape', '<i4'), ('C', '<f4', 3), ('R', '<f4'), ('Parent', '<u8')])
CYL = np.dtype([('vp', '<u8'), ('ID', '<i4'), ('Shape', '<i4'), ('C', '<f4', 3), ('R0', '<f4'), ('P0', '<f4', 3), ('R1', '<f4'), ('P1', '<f4', 3), ('pad', '<u4')])
BOX = np.dtype([('vp', '<u8'), ('ID', '<i4'), ('Shape', '<i4'), ('C', '<f4', 3), ('D', '<f4', 3), ('Rot', '<f4', 3), ('pad', '<u4')])
COMP = np.dtype([('ID', '<i4'), ('Shape', '<i4'), ('rest', '<i4', 6)])
REC = np.dtype([('ID', '<i4'), ('Shape', '<i4'), ('Src', '<i4'), ('Dst', '<i4'), ('Erev', '<f4'), ('Rise', '<f4'), ('Decay', '<f4'), ('G', '<f4'), ('W', '<f4'), ('Delay', '<f4'),
                ('vg', 'u1'), ('pad', 'u1', 3), ('STDP', '<i4'), ('Ap', '<f4'), ('An', '<f4'), ('Tp', '<f4'), ('Tn', '<f4'), ('Sh', '<f4'), ('NT', '<i4')])
COMP_SC = np.dtype([('ID', '<i4'), ('Shape', '<i4'), ('rest', '<f4', 5)])
REC_SC = np.dtype([('ID', '<i4'), ('Shape', '<i4'), ('Src', '<i4'), ('Dst', '<i4'), ('G', '<f4'), ('Rise', '<f4'), ('Decay', '<f4'), ('NTtext', 'S12')])
REG = np.dtype([('ID', '<i4'), ('Circuit', '<i4'), ('Label', 'S64')])
INFO = np.dtype([('NetmorphIndex', '<i4'), ('Region', '<i4'), ('LabelOff', '<u4'), ('LabelN', '<u4'), ('TypeOff', '<u4'), ('TypeN', '<u4')])
NT_NAMES = {0: 'AMPA', 1: 'GABA', 2: 'NMDA'}
assert (SPH.itemsize, CYL.itemsize, BOX.itemsize, COMP.itemsize, REC.itemsize) == (40, 64, 56, 32, 72)
assert (COMP_SC.itemsize, REC_SC.itemsize, REG.itemsize, INFO.itemsize) == (28, 40, 72, 24)
KEYS = ['SG', 'Sph', 'Cyl', 'Box', 'Comp', 'Rec', 'Neu', 'Reg', 'Circ']
MAGIC = b'NESM'; VERSION = 1   # newest file version this adapter reads
SC, LIFC = 1, 2                 # neuron class codes

def file_start(path):
    """dict(version, cls, flags, info_offset, h) from the start of the file, or None."""
    b = textio.read_head(path, 24)
    if len(b) < 4: return None
    if b[:4] == MAGIC:
        if len(b) < 24: return None
        _, ver, hsize, cls, flags, _ = struct.unpack('<4sIIiII', b[:24])
        if hsize < 24: return None
    else: ver, hsize, cls, flags = 0, 4, struct.unpack('<i', b[:4])[0], 0
    b = textio.read_head(path, hsize + 72)
    if len(b) < hsize + 72: return None
    return dict(version=ver, cls=cls, flags=flags, info_offset=hsize, h=dict(zip(KEYS, struct.unpack('<9Q', b[hsize:hsize + 72]))))

def header(path):
    s = file_start(path)
    return None if s is None else (s['cls'], s['h'])

def _sizes(cls):
    return (28, 40) if cls == SC else (32, 72)

def is_nes_model(path):
    if not os.path.isfile(path): return False
    try:
        s = file_start(path); h = s['h']; cs, rs = _sizes(s['cls'])
        need = s['info_offset'] + 72 + 16 * h['SG'] + 40 * h['Sph'] + 64 * h['Cyl'] + 56 * h['Box'] + cs * h['Comp'] + rs * h['Rec']
        size_ok = textio.is_compressed(path) or need <= os.path.getsize(path)   # compressed: size is checked when loading
        return s['cls'] in (SC, LIFC) and h['SG'] == h['Sph'] + h['Cyl'] + h['Box'] and 0 < need and size_ok
    except Exception: return False

def _sc_receptors(r):
    """SC receptor records in the LIFC record form used below: weight 1, neurotransmitter code from its name (AMPAR, GABAR, NMDAR)."""
    out = np.zeros(len(r), REC)
    for f in ('ID', 'Shape', 'Src', 'Dst', 'G', 'Rise', 'Decay'): out[f] = r[f]
    out['W'] = 1
    names = np.char.upper(r['NTtext'].astype('U12'))
    out['NT'] = np.where(np.char.startswith(names, 'AMPA'), 0, np.where(np.char.startswith(names, 'GABA'), 1, np.where(np.char.startswith(names, 'NMDA'), 2, -1)))
    return out

def _nmda_other_delay(rec):
    """How many NMDA receptors have another onset delay than an AMPA receptor at the same synapse (same compartments and same shape)."""
    at = lambda r: zip(r['Src'].tolist(), r['Dst'].tolist(), r['Shape'].tolist())
    ampa = dict(zip(at(rec[rec['NT'] == 0]), rec['Delay'][rec['NT'] == 0].tolist())); q = rec[rec['NT'] == 2]
    return sum(1 for k, d in zip(at(q), q['Delay'].tolist()) if k in ampa and abs(ampa[k] - d) > 1e-3)

def _arr(mm, off, dt, n):
    return np.frombuffer(mm[off:off + dt.itemsize * n], dtype=dt), off + dt.itemsize * n

def _check_layout(sg, sph, cyl, box, comp, rec, h):
    assert np.array_equal(np.bincount(sg['Type'], minlength=4)[1:4], [h['Sph'], h['Cyl'], h['Box']]), 'geometry map does not match the counts'
    assert (sph['Shape'] == 1).all() and (cyl['Shape'] == 2).all() and (box['Shape'] == 3).all(), 'shape enums wrong: struct sizes differ in this NES build'
    assert np.array_equal(comp['ID'], np.arange(len(comp))), 'compartment IDs not sequential: BSBaseData size differs in this NES build'
    assert np.isin(rec['NT'], [0, 1, 2]).all() and (rec['Src'] >= 0).all() and (rec['Src'] < len(comp)).all(), 'receptor records invalid'

def _neuron_record(mm, o, size):
    hd = np.frombuffer(mm[o:o + 36], '<u4')
    if len(hd) < 9 or int(hd[0]) != size or size < 36: return None
    ids = lambda cnt, off: np.frombuffer(mm[o + off:o + off + 4 * cnt], '<i4').astype(np.int64)
    return dict(name=bytes(mm[o + hd[2]:o + hd[2] + hd[1]]).split(b'\0')[0].decode('latin-1'), soma=ids(hd[3], hd[4]), dend=ids(hd[5], hd[6]), axon=ids(hd[7], hd[8]))

def _records(mm, o, h):
    """Neuron and circuit records after the region records at offset o. Returns (neurons, circuits, end offset), or None if they do not fit."""
    n, c = h['Neu'], h['Circ']; L = len(mm)
    if o + 4 * (n + c) > L: return None
    sz = np.frombuffer(mm[o:o + 4 * (n + c)], '<u4').astype(np.int64); o += 4 * (n + c)
    if o + int(sz.sum()) > L: return None
    neurons = []
    for k in range(n):
        r = _neuron_record(mm, o, int(sz[k]))
        if r is None: return None
        neurons.append(r); o += int(sz[k])
    circuits = []
    for k in range(c):
        size, nn, off, cid, rid = struct.unpack('<IIIii', bytes(mm[o:o + 20]))
        if size != int(sz[n + k]): return None
        circuits.append(dict(ID=cid, Region=rid, neurons=np.frombuffer(mm[o + off:o + off + 4 * nn], '<i4').astype(np.int64))); o += size
    return neurons, circuits, o

def _version1(mm, o, h):
    """Version 1 sections: per-neuron Netmorph index, region ID, label and type; parent compartment IDs."""
    n, c = h['Neu'], h['Comp']; L = len(mm)
    assert o + 24 * n + 4 * c + 8 <= L, 'NES model file (version 1) ends early'
    info = np.frombuffer(mm[o:o + 24 * n], INFO); o += 24 * n
    parents = np.frombuffer(mm[o:o + 4 * c], '<i4').astype(np.int64); o += 4 * c
    S = struct.unpack('<Q', bytes(mm[o:o + 8]))[0]; o += 8
    assert o + S <= L, 'NES model file (version 1) ends early'
    strings = bytes(mm[o:o + S])
    text = lambda off, cnt: strings[off:off + cnt].decode('utf-8', 'replace')
    return dict(netmorph_index=[int(x) for x in info['NetmorphIndex']], region_id=[int(x) for x in info['Region']],
                label=[text(a, b) for a, b in zip(info['LabelOff'], info['LabelN'])], type=[text(a, b) for a, b in zip(info['TypeOff'], info['TypeN'])],
                parents=parents)

def _neuron_flats(mm, rec_end, h):
    """Fallback for version 0 files whose region records do not have the documented size: find the flat-size table by search
    (Neu uint32 sizes + Circ sizes followed by flats that end at EOF)."""
    n, c = h['Neu'], h['Circ']; L = len(mm)
    for q in range(rec_end, min(rec_end + 65536, L - 4 * (n + c)), 4):
        sz = np.frombuffer(mm[q:q + 4 * (n + c)], dtype='<u4')
        f0 = q + 4 * (n + c)
        if f0 + 4 > L or int(sz[:n].sum()) + int(sz[n:].sum()) != L - f0: continue
        if int(np.frombuffer(mm[f0:f0 + 4], '<u4')[0]) != int(sz[0]): continue
        out = []; o = f0
        for k in range(n):
            hd = np.frombuffer(mm[o:o + 36], '<u4')
            if int(hd[0]) != int(sz[k]): break
            ids = lambda cnt, off: np.frombuffer(mm[o + off:o + off + 4 * cnt], '<i4').astype(np.int64)
            out.append(dict(name=bytes(mm[o + hd[2]:o + hd[2] + hd[1]]).split(b'\0')[0].decode('latin-1'), soma=ids(hd[3], hd[4]), dend=ids(hd[5], hd[6]), axon=ids(hd[7], hd[8])))
            o += int(hd[0])
        if len(out) == n: return out
    raise AssertionError('neuron flat table not found')

def _trees(P0, P1):
    """Union segments whose start point equals another segment's end point (exact float32 bytes). Returns tree id per segment."""
    n = len(P0); parent = np.arange(n)
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    end = {P1[i].tobytes(): i for i in range(n)}
    for i in range(n):
        j = end.get(P0[i].tobytes())
        if j is not None and j != i:
            a, b = find(i), find(j)
            if a != b: parent[a] = b
    return np.array([find(i) for i in range(n)])

def tree_paths(parent, known_root, length):
    """Path length from the neurite's root node (where it leaves the soma) to the end point of each segment, um.
    parent: index of the segment it grows from, -1 for the first segment of a tree; known_root: True for a first segment that is attached
    to a soma. NaN for every segment of a tree whose first segment is not (parents not stored)."""
    path = np.asarray(length, float).copy(); path[(parent < 0) & ~known_root] = np.nan
    up = parent.copy()   # path covers the segments from this one up to, not including, 'up'; each round doubles the stretch covered
    for _ in range(64):
        m = up >= 0
        if not m.any(): return path
        path[m], up[m] = path[m] + path[up[m]], up[up[m]]
    raise ValueError('NES model file: the stored parents of the neurite segments form a loop')

def _add_paths(M, dst, soma_cid, seg_cid, parents, n_comp, src=None):
    """syn_post_path and tips (as io_netmorph gives them) from the parent compartments stored in a version 1 file; with src also syn_pre_path.
    dst, src: postsynaptic and presynaptic compartment of each contact. The file keeps the middle of each synapse (halfway between axon and dendrite), Netmorph's
    output the point on the dendrite: the nearest point of the postsynaptic segment to the middle gives that point back."""
    pos_of = np.full(n_comp, -1, np.int64); pos_of[seg_cid] = np.arange(len(seg_cid))
    is_soma = np.zeros(n_comp, bool); is_soma[soma_cid] = True
    par = parents[seg_cid]; has = par >= 0; par0 = np.clip(par, 0, None)
    M.seg_parent = np.where(has, pos_of[par0], -1)   # index into the segment arrays, -1 = soma (or not known)
    L = M.seg_len(); path = tree_paths(M.seg_parent, has & is_soma[par0], L); known = np.isfinite(path)
    n_unknown = int((~known).sum())
    if not known.any():
        M.meta['syn_path_note'] = 'path distances not computed: the file stores no parents for the neurite segments (neurons not built by Netmorph)'; return
    def to_contact(cid):   # path from the root node to the point of the compartment nearest to the contact
        s = pos_of[cid]; on = s >= 0; out = np.where(is_soma[cid], 0.0, np.nan); s = s[on]
        a = M.p0[s]; v = M.p1[s] - a; t = ((M.syn_xyz[on] - a) * v).sum(1) / np.maximum(L[s] ** 2, 1e-12)
        out[on] = path[s] - L[s] * (1 - np.clip(t, 0, 1)); return out
    M.syn_post_path = out = to_contact(dst)
    if src is not None: M.syn_pre_path = to_contact(src)   # (added 2026-12-31) along the axon, for the onset delays
    M.meta['syn_path_note'] = 'path distance from the neurite root node (soma stub not counted), from the segment parents stored in the NES model file; unknown for %d of %d contacts' % (int(np.isnan(out).sum()), len(out))
    if n_unknown: M.meta['syn_path_note'] += '; %d of %d neurite segments have no stored tree and are left out' % (n_unknown, len(path))
    tip = known.copy(); tip[M.seg_parent[M.seg_parent >= 0]] = False; c = M.seg_cell[tip]
    M.tips = dict(cell=c, kind=M.seg_kind[tip], path=path[tip], euclid=np.linalg.norm(M.p1[tip] - M.soma[c], axis=1))

def load(path, cell_types=None, one_axon_per_cell=True):
    fs = file_start(path); assert fs is not None, 'not an NES model file: %s' % path
    cls, h, o, ver = fs['cls'], fs['h'], fs['info_offset'] + 72, fs['version']
    if ver > VERSION: raise ValueError('NES model file version %d is newer than this reader knows (%d): update io_nes.py (NES Docs/SaveModel.md)' % (ver, VERSION))
    if cls not in (SC, LIFC): raise ValueError('NES model file of neuron class %d: only SC (1) and LIFC (2) files can be read' % cls)
    mm = np.frombuffer(textio.read_bytes(path), dtype='u1') if textio.is_compressed(path) else np.memmap(path, dtype='u1', mode='r')
    sg, o = _arr(mm, o, SG, h['SG']); sph, o = _arr(mm, o, SPH, h['Sph']); cyl, o = _arr(mm, o, CYL, h['Cyl']); box, o = _arr(mm, o, BOX, h['Box'])
    if cls == SC: comp, o = _arr(mm, o, COMP_SC, h['Comp']); rec, o = _arr(mm, o, REC_SC, h['Rec']); rec = _sc_receptors(rec)
    else: comp, o = _arr(mm, o, COMP, h['Comp']); rec, o = _arr(mm, o, REC, h['Rec'])
    _check_layout(sg, sph, cyl, box, comp, rec, h)
    rec_end = o; reg, o = _arr(mm, o, REG, h['Reg'])
    got = _records(mm, o, h); v1 = None
    if got is not None:
        nl, circuits, o = got
        if ver >= 1: v1 = _version1(mm, o, h)
        elif o != len(mm): got = None
    if got is None:
        assert ver == 0, 'NES model file (version %d): records do not match Docs/SaveModel.md' % ver
        nl = _neuron_flats(mm, rec_end, h); circuits = []; reg = reg[:0]   # region records of another size: regions unknown
    N = len(nl)
    # regions: label of each region; region of each cell = first region whose circuit lists it (as NES writes RegionID in version 1)
    reg_label = {int(r['ID']): r['Label'].split(b'\0')[0].decode('latin-1') for r in reg}
    circ = {c['ID']: c for c in circuits}
    if v1 is not None: cell_region_id = v1['region_id']
    else:
        cell_region_id = [-1] * N
        for r in reg:
            for k in (circ[int(r['Circuit'])]['neurons'] if int(r['Circuit']) in circ else []):
                if 0 <= k < N and cell_region_id[k] < 0: cell_region_id[k] = int(r['ID'])
    from_netmorph = v1 is not None and all(i >= 0 for i in v1['netmorph_index'])
    cell_regions = [reg_label.get(i, 'universal' if from_netmorph else '') for i in cell_region_id]
    nes_names = [nr['name'] for nr in nl]
    cell_labels = v1['label'] if from_netmorph and all(v1['label']) else nes_names
    c2n = np.full(h['Comp'], -1, np.int64)
    for k, nr in enumerate(nl):
        for a in ('soma', 'dend', 'axon'): c2n[nr[a]] = k
    def geo(cids, kind):
        g = sg[comp['Shape'][cids]]; assert (g['Type'] == kind).all(); return g['Idx'].astype(np.int64)
    soma = np.array([sph['C'][geo(nr['soma'][:1], 1)][0] for nr in nl], float); soma_r = np.array([sph['R'][geo(nr['soma'][:1], 1)][0] for nr in nl], float)
    # duplicated-geometry detection per neuron
    dup = [len(nr['dend']) == len(nr['axon']) and len(nr['dend']) > 0 and np.allclose(cyl['P1'][geo(nr['dend'], 2)], cyl['P1'][geo(nr['axon'], 2)]) for nr in nl]
    mode = 'duplicated' if all(dup) else ('labelled' if not any(dup) else 'mixed')
    seg_cid = []; seg_cell = []; seg_kind = []
    for k, nr in enumerate(nl):
        if dup[k]: cids = nr['axon']; seg_cid.append(cids); seg_cell.append(np.full(len(cids), k)); seg_kind.append(np.full(len(cids), UNCL))
        else:
            for lst, kd in (('dend', DEND), ('axon', AXON)): seg_cid.append(nr[lst]); seg_cell.append(np.full(len(nr[lst]), k)); seg_kind.append(np.full(len(nr[lst]), kd))
    seg_cid = np.concatenate(seg_cid); seg_cell = np.concatenate(seg_cell); seg_kind = np.concatenate(seg_kind)
    ci = geo(seg_cid, 2); P0 = cyl['P0'][ci]; P1 = cyl['P1'][ci]; R = (cyl['R0'][ci] + cyl['R1'][ci]) / 2
    # synaptic contacts: AMPA (0) or GABA (1) receptors; NMDA (2) duplicates an AMPA contact at the same site
    keep = rec['NT'] != 2
    pre = c2n[rec['Src'][keep]]; post = c2n[rec['Dst'][keep]]; nt = rec['NT'][keep]
    sxyz = box['C'][sg['Idx'][rec['Shape'][keep]].astype(np.int64)] if h['Box'] else np.zeros((keep.sum(), 3))
    assert (pre >= 0).all() and (post >= 0).all()
    sign = np.where(nt == 1, -1, 1)
    # (added 2026-12-11) conductance x weight per contact. SC files store the conductance of GABA as a negative number, LIFC files as a
    # positive one: taken as positive here, as the network viewer does. syn_sign tells excitatory from inhibitory.
    syn_g = (np.abs(rec['G'][keep]) * rec['W'][keep]).astype(float)
    # re-label trees in duplicated mode
    relabel = None
    if mode != 'labelled':
        pos_of = {int(c): i for i, c in enumerate(seg_cid)}
        votes = collections.defaultdict(lambda: [0, 0])
        tree = np.arange(len(seg_cid), dtype=np.int64)
        for k in range(N):
            m = np.where(seg_cell == k)[0]
            if not len(m) or seg_kind[m[0]] != UNCL: continue
            t = _trees(P0[m], P1[m]); tree[m] = m[t]
        for s, d in zip(rec['Src'][keep], rec['Dst'][keep]):
            i = pos_of.get(int(s)); j = pos_of.get(int(d))
            if i is not None and seg_kind[i] == UNCL: votes[tree[i]][0] += 1
            if j is not None and seg_kind[j] == UNCL: votes[tree[j]][1] += 1
        conflict = 0
        for k in range(N):
            m = np.where((seg_cell == k) & (seg_kind == UNCL))[0]
            for t in np.unique(tree[m]):
                a, d = votes.get(t, [0, 0]); conflict += int(a > 0 and d > 0)
                lab = AXON if a > d else (DEND if d > a else UNCL)
                seg_kind[m[tree[m] == t]] = lab
        n_assumed = 0
        if one_axon_per_cell:   # NetMorph grows one axon per cell: once a cell's axon tree is known, its synapse-free trees are dendrites
            for k in range(N):
                m = np.where(seg_cell == k)[0]
                if (seg_kind[m] == AXON).any():
                    u = m[seg_kind[m] == UNCL]; n_assumed += len(np.unique(tree[u])); seg_kind[u] = DEND
        L = np.linalg.norm(P1 - P0, axis=1)
        relabel = dict(one_axon_per_cell_rule=one_axon_per_cell, trees_set_to_dendrite_by_rule=n_assumed, n_trees=int(sum(len(np.unique(tree[seg_cell == k])) for k in range(N) if dup[k])), trees_with_both_pre_and_post_sites=conflict,
                       unclassified_length_frac=float(L[seg_kind == UNCL].sum() / max(L.sum(), 1e-9)))
    if cell_types is not None:
        types = list(cell_types); assert len(types) == N, 'cell types: %d given, %d cells' % (len(types), N); tsrc = 'supplied (--cell-types)'
    elif from_netmorph and all(v1['type']):
        types = list(v1['type']); tsrc = 'Netmorph neuron type stored in the NES model file (version 1)'
    else:
        types = []; pren_all = c2n[rec['Src']]
        for k in range(N):
            out = rec['NT'][pren_all == k]
            types.append('inhibitory' if (out == 1).any() else ('excitatory' if len(out) else 'unknown'))
        tsrc = 'inferred from outgoing receptor type (GABA -> inhibitory, AMPA/NMDA -> excitatory)'
    meta = dict(input_format='nes_model', path=os.path.abspath(path), counts={k: int(v) for k, v in h.items()}, neuron_class=int(cls),
                file_version=int(ver), receptors_grouped_when_saved=bool(fs['flags'] & 1) if ver >= 1 else None,
                regions=[dict(id=int(r['ID']), label=reg_label[int(r['ID'])], n_cells=int(sum(1 for i in cell_region_id if i == int(r['ID'])))) for r in reg],
                cell_regions=cell_regions, nes_names=nes_names,
                netmorph_index=v1['netmorph_index'] if v1 is not None else None,
                compartment_parents='stored (version 1)' if v1 is not None else 'not stored (version 0)',
                geometry_mode=mode, n_neurite_cylinders_in_file=int(h['Cyl']), n_neurite_segments_used=int(len(seg_cid)),
                duplicated_neurite_geometry=bool(mode != 'labelled'), relabel=relabel, cell_type_source=tsrc, cell_labels=cell_labels,
                receptors=dict({NT_NAMES[t]: int((rec['NT'] == t).sum()) for t in (0, 1, 2)}), contact_rule='one contact per AMPA or GABA receptor record (NMDA records duplicate AMPA contacts)',
                radii='cylinder radii from the NES file (mean of the two end radii)',
                axon_dendrite_labels='read from compartment lists' if mode == 'labelled' else 'inferred per neurite tree from synapse roles (file stores neurites twice without axon/dendrite labels)' + ('; synapse-free trees of a cell with a known axon set to dendrite (one axon per cell)' if one_axon_per_cell else ''))
    M = Model(types, soma, soma_r, seg_cell, seg_kind, P0, P1, R, pre, post, sxyz, sign, None, meta)
    M.syn_g = syn_g
    if cls == LIFC:   # (added 2026-12-31) onset delay of each contact, ms; SC files have none
        M.syn_delay = rec['Delay'][keep].astype(float); M.meta['nmda_other_delay'] = _nmda_other_delay(rec)
    if v1 is not None: _add_paths(M, rec['Dst'][keep], np.concatenate([nr['soma'] for nr in nl]), seg_cid, v1['parents'], h['Comp'], src=rec['Src'][keep])
    return M
