"""R2 shared helpers (PREREG_R2.md, frozen 21c9cda9). Offline structure from the saved R1 weight-1 models; fatigue replay (DYN-04)."""
import os, sys, json, struct, zlib, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); AP = os.path.dirname(H); RN = os.path.dirname(AP)
sys.path.insert(0, '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/tools'); import model_file as MF; sys.path.insert(0, MF.RTDIR)  # stack a4 (default from 2026-12-30; a3 before): rt.io_nes of rt_dir (BEC main 0a70345c); was wt/bec-autoassoc
from rt import io_nes
from realism_tester import cell_types_from
REC = io_nes.REC; FIELDS = ['SG', 'Sph', 'Cyl', 'Box', 'Comp', 'Rec', 'Neu', 'Reg', 'Circ']
R1RUN = os.path.join(AP, 'R1A4/r1/runs/r1a4_r1_20261229-222644.json')  # R2A4 (PREREG_R1A4 s6): stack a4 r1 networks R1A4r1-Hp{1,2,3}_w1-20261229-222644
FAT_THR, FAT_REC_MS = 300.0, 1000.0
rs_of = lambda s: np.random.RandomState(zlib.crc32(s.encode()) & 0x7fffffff)

def nets():
    R = json.load(open(R1RUN)); return {X['name']: dict(seed=int(s), model_w1=X['model_w1'], model_name=os.path.basename(X['model_w1']), netmorph_dir=X['netmorph_dir']) for s, X in R['seeds'].items()}

def structure(path, netmorph_dir):
    """neuron types and per-pair weight-1 conductances (g_peak sums) from the saved model; neuron index = NES neuron index (R1 mapping check)."""
    h, off, _ = MF.layout(path)   # model file version 0 or 1
    r = np.array(np.memmap(path, dtype=REC, mode='r', offset=off, shape=(h['Rec'],)))
    fl = MF.neurons(path, h, off); c2n = {}
    for i, n in enumerate(fl):
        for k in ('soma', 'dend', 'axon'):
            for cid in n[k]: c2n[int(cid)] = i
    m = io_nes.load(path); ct = list(cell_types_from(netmorph_dir, m.meta['cell_labels']))
    pyr = [i for i, t in enumerate(ct) if t == 'pyramidal']; ints = [i for i, t in enumerate(ct) if t == 'interneuron']
    S = {0: {}, 1: {}, 2: {}}
    for s, d, nt, g in zip(r['Src'], r['Dst'], r['NT'], r['G']):
        k = (c2n[int(s)], c2n[int(d)]); S[int(nt)][k] = S[int(nt)].get(k, 0.0) + float(g)
    return dict(types=ct, pyr=pyr, ints=ints, ampa=S[0], gaba=S[1], nmda=S[2], n=len(ct))

def cue_lin(t, cells):
    cells = sorted(cells); m = len(cells)
    return [(t + (1.5 * i / (m - 1) if m > 1 else 0.0), int(c)) for i, c in enumerate(cells)]

def fatigue_replay(spikes_by_cell):
    """DYN-04: counter +1 per spike (forced included), falls 1 per 1000 ms linearly, floor 0. Returns max over cells of the counter at any spike, and the cell."""
    best, who = 0.0, None
    for c, ts in spikes_by_cell.items():
        f, tl = 0.0, None
        for t in sorted(ts):
            if tl is not None: f = max(0.0, f - (t - tl) / FAT_REC_MS)
            f += 1.0; tl = t
            if f > best: best, who = f, int(c)
    return best, who

def merge_forced(rec, forced, tol=0.5):
    """recorded spikes plus forced cue times not already recorded (within tol ms)."""
    out = {int(c): sorted(v) for c, v in rec.items()}
    for t, c in forced:
        v = out.setdefault(int(c), [])
        if not any(abs(x - t) <= tol for x in v): v.append(float(t))
    return {c: sorted(v) for c, v in out.items()}

def s_max_of(spikes_by_cell, onsets, win_ms):
    """max over cells and trials of spikes in [onset, onset + win)."""
    best = 0
    for ts in spikes_by_cell.values():
        a = np.asarray(ts)
        for t0 in onsets: best = max(best, int(((a >= t0) & (a < t0 + win_ms)).sum()))
    return best
