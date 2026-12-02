import json,glob,os,numpy as np
J='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/e2e/farm/e2e/jobs/'
rows={}
for f in sorted(glob.glob(J+'*/viz/sample_0000.json')):
    k=f.split('/')[-3]; d=json.load(open(f))
    nn=d['neurons']; ty=np.array([n['soma_type'] for n in nn]); P=np.where(ty==1)[0]; n=len(P)
    xyz=np.array([[m['x'],m['y'],m['z']] for m in nn])
    idx={int(i):j for j,i in enumerate(P)}
    pairs={}
    for c in d['connections']:
        if c['type']==1 and c['pre'] in idx and c['post'] in idx:
            pairs[(idx[c['pre']],idx[c['post']])]=(pairs.get((idx[c['pre']],idx[c['post']]),(0,0))[0]+c['g_peak_sum'],pairs.get((idx[c['pre']],idx[c['post']]),(0,0))[1]+c['num_receptors'])
    a=np.array([[i,j,g,r] for (i,j),(g,r) in pairs.items()])
    dist=np.linalg.norm(xyz[P][:,None]-xyz[P][None],axis=2)
    rows[k]=dict(n=n,p=len(pairs)/(n*(n-1)),npairs=len(pairs),g=a[:,2].tolist(),r=a[:,3].tolist(),i=a[:,0].astype(int).tolist(),j=a[:,1].astype(int).tolist(),pos=xyz[P].tolist())
    print(k,n,round(rows[k]['p'],4),'g mean',a[:,2].mean().round(3),'rec mean',a[:,3].mean().round(2),'recip',sum((j,i) in pairs for (i,j) in pairs)/len(pairs))
json.dump(rows,open('pairs_all.json','w'))
