import numpy as np, sys
sys.argv = ['x', 'none']; exec(open('scan2.py').read())
for GE_ in (27.0, 28.0, 30.0):
    GE = GE_
    for GI in (15, 20, 25, 40):
        r, rate = run(GI, -75)
        print('GE %.0f GI %d pref %.2f rA~%.2f | r -14..-6: %s | rate -10..-7: %s' % (GE, GI, r[dts >= 2].max(), r[dts == 20][0],
              ' '.join('%.2f' % x for x in r[(dts >= -14) & (dts <= -6)]), ' '.join('%.2f' % x for x in rate[(dts >= -10) & (dts <= -7)])), flush=True)
