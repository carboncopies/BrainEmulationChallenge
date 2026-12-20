"""NES saved-model helpers for our runners: file version 0 (NES before 2026-12-16, stack a2) and version 1 (NES 8d24c16a3+, stack a3).
Layout: NES Docs/SaveModel.md. Version 1 = 24-byte header starting 'NESM' (header size at byte 8) instead of the 4-byte neuron class;
every later section is unchanged, and three sections are appended after the neuron/circuit records (so the old "flats end at EOF"
search, io_nes._neuron_flats, no longer finds them). Added 2026-12-20 (stack a3).

  h, off, ver = layout(path)        # counts, byte offset of the LIFCReceptorBase array (REC, 72 B each), file version
  fl = neurons(path, h, off)        # [dict(name, soma, dend, axon)] per neuron, NES neuron order
  c2n = comp_to_neuron(fl)          # compartment ID -> neuron index
Uncompressed model files only (the runners memmap them)."""
import os, sys, struct, numpy as np
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n')
from rt_dir import RTDIR
sys.path.insert(0, RTDIR)
from rt import io_nes

KEYS = ['SG', 'Sph', 'Cyl', 'Box', 'Comp', 'Rec', 'Neu', 'Reg', 'Circ']
REC = io_nes.REC
assert REC.itemsize == 72
REG_SIZE = 72      # RegionBase: int32 ID, int32 circuit, char[64] label


def layout(path):
    with open(path, 'rb') as f: b = f.read(24)
    if b[:4] == b'NESM':
        ver, hsize = struct.unpack('<II', b[4:12])
    else:
        ver, hsize = 0, 4
    with open(path, 'rb') as f: f.seek(hsize); h = dict(zip(KEYS, struct.unpack('<9Q', f.read(72))))
    off = hsize + 72 + 16 * h['SG'] + 40 * h['Sph'] + 64 * h['Cyl'] + 56 * h['Box'] + 32 * h['Comp']
    return h, off, ver


def neurons(path, h, off):
    mm = np.memmap(path, dtype='u1', mode='r'); rec_end = off + REC.itemsize * h['Rec']
    if hasattr(io_nes, '_records'):                      # tester with version-1 support (BEC main fc5800cb+)
        got = io_nes._records(mm, rec_end + REG_SIZE * h['Reg'], h)
        if got is not None: return got[0]
    return io_nes._neuron_flats(mm, rec_end, h)          # version 0 files whose region records have another size


def comp_to_neuron(fl):
    c2n = {}
    for i, n in enumerate(fl):
        for k in ('soma', 'dend', 'axon'):
            for cid in n[k]: c2n[int(cid)] = i
    return c2n


if __name__ == '__main__':      # self-check: model_file.py <model> -> version, counts, receptors, neurons
    h, off, ver = layout(sys.argv[1]); fl = neurons(sys.argv[1], h, off)
    r = np.memmap(sys.argv[1], dtype=REC, mode='r', offset=off, shape=(h['Rec'],))
    assert (np.asarray(r['ID']) == np.arange(h['Rec'])).all(), 'receptor IDs not 0..N-1: layout mismatch'
    print(dict(version=ver, h=h, rec_offset=off, n_neurons=len(fl), delay_min=float(r['Delay'].min()), delay_max=float(r['Delay'].max())))
