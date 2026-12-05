#!/usr/bin/env python3
"""stdp_enc read-only dry check (not a counted sim): load model, dump connectome, compute member saturated input; sim deleted. usage: dry_check.py NET PORT"""
import sys, json, numpy as np
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; sys.path[:0]=[RN+'overnight/recall',RN+'nmda_gaba_exp',RN+'gaba_vm',RN+'std_nes']
import run_exp as X, std_run as SR; SR.add_route(); import rc_lib as R
net,port=sys.argv[1],int(sys.argv[2]); X.PORT=port; NES=X.NES
spec=json.load(open(RN+'overnight/recall/spec_%s.json'%net)); mem=spec['members']; M=set(mem); P=set(spec['pyr'])
client=X.connect(); cf=NES.Simulation.Configuration(); cf.Name='dry-'+net; cf.Seed=0; sim=client.CreateSimulation(cf); sid=sim.ID
try:
    sim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True); sim.ModelLoad(spec['model']); c0=X.read_conn(sim)
finally: print('deleted',sid,sim.DeleteResidentByID())
pairs=[(p,q) for (p,q) in c0[1] if p in M and q in M]
G={k:c0[1][k][1] for k in pairs}; Nm={k:R.asbuilt(c0,3,*k) if k in c0[3] else 0.0 for k in pairs}
cap={k:max(min(G[k],R.CAP-Nm[k]),0) for k in pairs}
d={m:sum(1 for (p,q) in pairs if q==m) for m in mem}; S={m:sum(cap[(p,q)] for (p,q) in pairs if q==m) for m in mem}
Sv=np.array(list(S.values())); dv=np.array(list(d.values()))
allpp=[k for k in c0[1] if k[0] in P and k[1] in P]
out=dict(net=net,n_members=len(mem),n_member_pairs=len(pairs),mean_d=float(dv.mean()),min_d=int(dv.min()),n_d_lt6=int((dv<6).sum()),
  G_pair_mean=float(np.mean(list(G.values()))),G_pair_median=float(np.median(list(G.values()))),n_G_over_6p86=int(sum(1 for v in G.values() if v>R.CAP)),
  nmda_mean=float(np.mean(list(Nm.values()))),S_min=float(Sv.min()),S_median=float(np.median(Sv)),S_max=float(Sv.max()),S_p10=float(np.percentile(Sv,10)),
  n_pyr_pyr_ampa=len(allpp),n_ampa_total=len(c0[1]),n_nmda=len(c0[3]),n_gaba=len(c0[2]),asbuilt_pair_combined_over_cap=int(sum(1 for k in c0[1] if k in c0[3] and R.asbuilt(c0,1,*k)+R.asbuilt(c0,3,*k)>R.CAP+1e-6)),
  w_ampa_values=sorted(set(round(c0[1][k][0],4) for k in pairs))[:5], S_per_member={str(m):round(S[m],2) for m in mem},d_per_member={str(m):d[m] for m in mem})
json.dump(out,open('dry_%s.json'%net,'w'),indent=1); print({k:v for k,v in out.items() if 'per_member' not in k})
