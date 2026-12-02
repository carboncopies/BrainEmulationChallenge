import sys, json
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm'); sys.path.insert(0, RN + 'std_nes'); sys.path.insert(0, RN + 'overnight/recall')
import run_exp as X
import std_run as SR; SR.add_route(); import rc_lib as R
spec = json.load(open(sys.argv[1])); X.PORT = int(sys.argv[2]); NES = X.NES; D = json.load(open(sys.argv[3]))[sys.argv[4]]
client = X.connect(); cf = NES.Simulation.Configuration(); cf.Name = 'diag'; cf.Seed = 0; sim = client.CreateSimulation(cf)
try:
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.ModelLoad(spec['model']); c0 = X.read_conn(sim)
    pyr, ints, M = spec['pyr'], spec['ints'], spec['members']
    pl, nm, mrep = R.member_block(c0, pyr, M, D['T']); ai, nm2, gb, rep = R.eq2_tables(c0, pyr, ints, M, D['M'], D['b'], D['gaba'])
    wa = {(p, q): v for p, q, v, g in pl + ai}; wn = {(p, q): v for p, q, v in nm + nm2}; tot = {}
    for (p, q), (w, g) in c0[1].items(): tot.setdefault(q, [0, 0])[0] += wa.get((p, q), R.asbuilt(c0, 1, p, q))
    for (p, q), (w, g) in c0[3].items(): tot.setdefault(q, [0, 0])[1] += wn.get((p, q), R.asbuilt(c0, 3, p, q))
    for q, (a, n) in sorted(tot.items()):
        if a + n > 49.5 + 1e-2: print('over', q, 'member' if q in M else ('int' if q in ints else 'nonmember'), round(a, 1), round(n, 1), mrep.get(str(q)))
finally: sim.DeleteResidentByID()
