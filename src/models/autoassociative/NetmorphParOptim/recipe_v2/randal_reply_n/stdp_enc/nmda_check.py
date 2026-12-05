import sys, json, numpy as np
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; sys.path[:0]=[RN+'overnight/recall',RN+'nmda_gaba_exp',RN+'gaba_vm',RN+'std_nes']
import run_exp as X, std_run as SR; SR.add_route(); import rc_lib as R
net,port=sys.argv[1],int(sys.argv[2]); X.PORT=port; NES=X.NES; spec=json.load(open(RN+'overnight/recall/spec_%s.json'%net))
client=X.connect(); cf=NES.Simulation.Configuration(); cf.Name='nchk'; cf.Seed=0; sim=client.CreateSimulation(cf)
try: sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.ModelLoad(spec['model']); c0=X.read_conn(sim)
finally: sim.DeleteResidentByID()
n={}; 
for (p,q) in c0[3]: n[q]=n.get(q,0)+R.asbuilt(c0,3,p,q)
M=set(spec['members']); P=spec['pyr']
v=np.array([n.get(q,0) for q in P]); print(net,'pyr NMDA as-built total: median %.1f max %.1f n>49.5: %d; members max %.1f n>24.75 %d; members n>49.5 %d'%(np.median(v),v.max(),(v>49.5).sum(),max(n.get(m,0) for m in M),sum(1 for m in M if n.get(m,0)>24.75),sum(1 for m in M if n.get(m,0)>49.5)))
print('top',sorted([(round(n.get(q,0),1),q,q in M) for q in P],reverse=True)[:5])
