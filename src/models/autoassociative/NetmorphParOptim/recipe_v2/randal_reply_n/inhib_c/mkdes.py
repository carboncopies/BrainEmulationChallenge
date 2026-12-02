import sys; sys.path.insert(0,'/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/inhib_c')
import numpy as np, ic_model as IM, rnt_c as RC, json
D={}
rk={}
for seed in (77777,66666):
    S,Z,Xbg=IM.design(seed); b0=RC.build_c('s%d'%seed,Z,stress=1.15); r=np.argsort(-b0['CA'][:17,17:].sum(0)); rk[seed]=[int(x) for x in r]
    print(seed,'rank (interneuron index 0..19 = id-96) by member drive',rk[seed],'sumG',np.round(np.sort(-b0['CA'][:17,17:].sum(0))*-1,1).tolist())
def sel(seed,i0,k): return sorted(rk[seed][i0:i0+k])
D['I77']=dict(a=0.3,b=0.75,T4=11.0,c=2.6,gaba=True,ints={'s77777':sel(77777,3,8)})
D['I77x']=dict(D['I77'],gaba=False)
D['I66']=dict(a=0.8,b=0.75,T4=11.0,c=2.6,gaba=True,ints={'s66666':sel(66666,0,10)})
D['I66x']=dict(D['I66'],gaba=False)
json.dump(D,open('designs.json','w'),indent=1); print(json.dumps(D))
json.dump(rk,open('rank.json','w'))
