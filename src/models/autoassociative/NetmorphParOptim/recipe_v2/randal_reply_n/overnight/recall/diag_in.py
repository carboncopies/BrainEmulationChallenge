import sys, json
RN = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
sys.path.insert(0, RN + 'nmda_gaba_exp'); sys.path.insert(0, RN + 'gaba_vm'); sys.path.insert(0, RN + 'std_nes'); sys.path.insert(0, RN + 'overnight/recall')
import run_exp as X
import std_run as SR; SR.add_route(); import rc_lib as R
spec = json.load(open(sys.argv[1])); X.PORT = int(sys.argv[2]); NES = X.NES
client = X.connect(); cf = NES.Simulation.Configuration(); cf.Name = 'diag'; cf.Seed = 0; sim = client.CreateSimulation(cf)
try:
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.ModelLoad(spec['model']); c0 = X.read_conn(sim)
    P = set(spec['pyr']); I = spec['ints']; M = spec['members']
    for j in I:
        a = sum(R.asbuilt(c0, 1, p, q) for (p, q) in c0[1] if q == j); n = sum(1 for (p, q) in c0[1] if q == j)
        if a > 40: print('int', j, 'AMPA in as built', round(a, 1), 'n', n)
    for j in M:
        a = sum(R.asbuilt(c0, 1, p, q) for (p, q) in c0[1] if q == j); nm = sum(R.asbuilt(c0, 3, p, q) for (p, q) in c0[3] if q == j)
        print('mem', j, 'AMPA as built', round(a, 1), 'NMDA as built', round(nm, 1))
finally: sim.DeleteResidentByID()
