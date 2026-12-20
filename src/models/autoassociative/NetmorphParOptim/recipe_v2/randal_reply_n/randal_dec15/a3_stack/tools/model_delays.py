"""Print the OnsetDelay_ms distribution of an NES saved LIFC model. Usage: model_delays.py <model file> [json_out]
Stack a3 copy: reads model file versions 0 and 1 (model_file.layout). Layout from NES Simulation.cpp Saver::Save (see realism_tester rt/io_nes.py); LIFCReceptorBase is 72 B, OnsetDelay_ms at byte 36."""
import os, sys, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import model_file as MF
REC = np.dtype([('ID','<i4'),('Shape','<i4'),('Src','<i4'),('Dst','<i4'),('Erev','<f4'),('Rise','<f4'),('Decay','<f4'),('G','<f4'),('W','<f4'),('Delay','<f4'),
                ('vg','u1'),('pad','u1',3),('STDP','<i4'),('Ap','<f4'),('An','<f4'),('Tp','<f4'),('Tn','<f4'),('Sh','<f4'),('NT','<i4')])
assert REC.itemsize == 72
def main():
    p = sys.argv[1]
    h, off, ver = MF.layout(p)                       # file version 0 or 1 (a3_stack/tools/model_file.py)
    r = np.memmap(p, dtype=REC, mode='r', offset=off, shape=(h['Rec'],))
    ids = np.asarray(r['ID']); assert (ids == np.arange(len(ids))).all(), 'receptor IDs not 0..N-1: layout mismatch'
    d = np.asarray(r['Delay'], dtype=np.float64)
    u, c = np.unique(np.round(d, 6), return_counts=True)
    out = dict(model=p, file_version=ver, header=h, n_receptors=int(len(d)), delay_min=float(d.min()), delay_median=float(np.median(d)), delay_max=float(d.max()),
               delay_values={str(k): int(v) for k, v in zip(u[:20], c[:20])}, nt_counts={str(k): int(v) for k, v in zip(*np.unique(np.asarray(r['NT']), return_counts=True))})
    print(json.dumps(out, indent=1))
    if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()