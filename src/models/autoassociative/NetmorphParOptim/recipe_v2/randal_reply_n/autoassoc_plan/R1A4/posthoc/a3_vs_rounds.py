import sys,os,json
H='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/R1A4'
sys.argv=['x','none']
src=open(os.path.join(H,'r1a4_compare.py')).read().split("if sys.argv[1] == 'det':")[0]
g={'__file__':os.path.join(H,'r1a4_compare.py')}; exec(src,g)
A3=g['run_of']('a3'); out={}
for rnd in ['s1','r1','r2']:
    B=g['run_of'](rnd)
    for s in sorted(A3['seeds']):
        c=g['seedcmp'](A3['seeds'][s],B['seeds'][s]); nm=A3['seeds'][s]['name']
        nmi={k:v.get('identical') for k,v in c['netmorph'].items()}
        out['%s|%s'%(rnd,nm)]=c
        print(rnd,nm,'pairs',c['pair_table']['pairs'],'only1',c['pair_table']['only_one'],'skd',c['pair_table']['same_key_diff'],'pt_ident',c['pair_table']['identical'],'cyl',c['radius']['n_cyl'],'samepos',c['radius']['same_cylinder_positions'],'ratio',c['radius'].get('per_cyl_ratio_R1'),c['radius'].get('per_cyl_ratio_R0'),'nm_diff',[k for k,v in nmi.items() if not v])
json.dump(out,open(os.path.join(H,'posthoc_a3_vs_rounds.json'),'w'),indent=1,default=str)
