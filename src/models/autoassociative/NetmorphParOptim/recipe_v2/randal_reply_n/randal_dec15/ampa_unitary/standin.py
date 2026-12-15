"""Point-neuron stand-in of NES LIFC (principal defaults) for one presynaptic spike: AMPA 0.5/3 ms + NMDA 2/100 ms (Mg block B_NMDA),
kernels peak-normalised, per-pair merge (g_peak_sum = n_syn * g_syn), delay 1.1 ms. Usage: standin.py -> prints EPSP table."""
import numpy as np, json, sys
def B(V, Mg=1.0): return 1/(1+0.33*Mg*np.exp(-0.062*V))
def kern(t, tr, td):
    tp = tr*td/(td-tr)*np.log(td/tr); n = np.exp(-tp/td)-np.exp(-tp/tr)
    return np.where(t > 0, (np.exp(-t/td)-np.exp(-t/tr))/n, 0.0)
def epsp(gA, gN, w, R=100., C=100., Vr=-70., dt=0.01, T=200., d=1.1):
    t = np.arange(0, T, dt); V = np.full(t.size, Vr); v = Vr
    kA, kN = kern(t-d, .5, 3.), kern(t-d, 2., 100.)
    for i in range(1, t.size):
        g_a = min(gA, w*gA*kA[i]); g_n = min(gN, B(v)*w*gN*kN[i]); gtot = 1/R*1e3 + g_a + g_n   # nS
        Vinf = (Vr*1e3/R + g_a*0 + g_n*0)/gtot; tau = C/gtot
        v = Vinf + (v-Vinf)*np.exp(-dt/tau); V[i] = v
    dV = V-Vr; k = dV.argmax(); A = dV[k]
    i10 = np.argmax(dV >= .1*A); i90 = np.argmax(dV >= .9*A)
    tail = np.where(dV[k:] <= A/np.e)[0]
    return dict(amp_mV=round(float(A), 4), t_peak_ms=round(float(t[k]-d), 3), rise10_90_ms=round(float(t[i90]-t[i10]), 3),
                decay_1e_ms=round(float(t[k+tail[0]]-t[k]), 2) if tail.size else None)
if __name__ == '__main__':
    out = {}
    for n in (1, 2):
        for w in (0.2, 1.0):
            out['n%d_w%.1f' % (n, w)] = epsp(0.98*n, 0.55*n, w)
            out['n%d_w%.1f_AMPAonly' % (n, w)] = epsp(0.98*n, 0., w)
    print(json.dumps(out, indent=1))
