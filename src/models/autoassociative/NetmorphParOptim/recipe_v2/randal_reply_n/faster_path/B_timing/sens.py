"""Objective x knob sensitivity (PREREGISTRATION_B.md section 4): central differences, +-10% of each knob's range, objective values scaled by
targets.json scales. Block-diagonal share = |S| mass where the knob's block == the objective's primary block (tune.OBJ_BLOCK).
usage: sens.py KEY LABEL [X_JSON]  (default point = stored recipe defaults). Writes sens_<KEY>_<LABEL>.json."""
import sys, os, json, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tune
OBJ = ['complete', 'silent', 'lat_pyr', 'lat_int', 'dur', 'spk', 'burst', 'isi', 'recovery']
def ev(args):
    key, x = args; return tune.objectives(tune.simulate(key, np.array(x)))
def main():
    key, label = sys.argv[1], sys.argv[2]
    x0 = np.array([json.load(open(sys.argv[3]))[n] for n in tune.NAMES]) if len(sys.argv) > 3 else tune.DEFX.copy()
    pts = []
    for i in range(len(x0)):
        h = 0.1 * (tune.HI[i] - tune.LO[i])
        for s in (+1, -1):
            x = x0.copy(); x[i] = np.clip(x[i] + s * h, tune.LO[i], tune.HI[i]); pts.append((key, x.tolist()))
    with Pool(9) as p: res = p.map(ev, pts)
    S = np.zeros((len(x0), len(OBJ)))
    for i in range(len(x0)):
        up, dn = res[2 * i], res[2 * i + 1]; du = pts[2 * i][1][i] - pts[2 * i + 1][1][i]
        for j, o in enumerate(OBJ):
            sc = tune.TG['objectives'][o].get('scale', None) or ((tune.TG['objectives'][o]['range'][1] or 1) - (tune.TG['objectives'][o]['range'][0] or 0))
            a, b = up[o], dn[o]
            S[i, j] = 0.0 if (a != a or b != b or du == 0) else abs(a - b) / sc / (du / (tune.HI[i] - tune.LO[i]))   # per unit of normalised knob
    blk = np.array([[1.0 if tune.KNOBS[i][4] == tune.OBJ_BLOCK[o] else 0.0 for o in OBJ] for i in range(len(x0))])
    share = float((S * blk).sum() / S.sum()) if S.sum() > 0 else float('nan')
    out = dict(key=key, label=label, x0=dict(zip(tune.NAMES, map(float, x0))), objectives=OBJ, knobs=tune.NAMES, S=S.round(4).tolist(), block_diag_share=share,
               per_objective_top_knob={o: tune.NAMES[int(np.argmax(S[:, j]))] if S[:, j].sum() > 0 else None for j, o in enumerate(OBJ)})
    json.dump(out, open(os.path.join(HERE, 'sens_%s_%s.json' % (key, label)), 'w'), indent=1)
    print(label, key, 'block-diagonal share', round(share, 3)); print('top knob per objective', out['per_objective_top_knob'])
    print('      ' + ' '.join('%8s' % o[:8] for o in OBJ))
    for i, n in enumerate(tune.NAMES): print('%-10s' % n + ' '.join('%8.2f' % v for v in S[i]))
if __name__ == '__main__': main()
