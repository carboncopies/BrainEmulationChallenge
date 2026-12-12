import numpy as np, sys
sys.argv = ['x', 'none']; exec(open('scan2.py').read())
GE = 28.0
for dI_ in (2.0, 3.0, 4.0, 5.0):
    out = []
    for dd, band in ((dI_, (-10, -7)), (dI_ + 4, (-14, -11))):
        r, rate = run(40, -75, dI=dd)
        b = (dts >= band[0]) & (dts <= band[1]); pref = r[dts >= 2].max()
        vs = dts[(dts < 0) & (r <= 0.1 * pref)]
        out.append('dI %.0f band rate max %.2f rel max %.2f r(-8)/pref %.2f vetoset [%s..%s]' % (dd, rate[b].max(), r[b].max() / pref, r[dts == -8][0] / pref, vs.min() if len(vs) else '', vs.max() if len(vs) else ''))
    print(' || '.join(out), flush=True)
